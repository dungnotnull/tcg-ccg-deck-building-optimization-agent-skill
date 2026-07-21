"""Deck builder: greedy + local-search optimizer.

Given a card pool, a target archetype, an optional metagame field, and
construction constraints (deck size, max copies, land budget), the builder
produces a 60-card deck + sideboard that maximizes a composite objective:

    objective = curve_fit + consistency + avg_card_score + matchup_winrate
                - constraint_penalty

The optimization is intentionally deterministic and lightweight (no neural
network, no training) so it runs in milliseconds and is fully auditable in
production. It is a greedy fill seeded by card scores, followed by a
local-search swap phase that improves the objective subject to the
copy-count and archetype-curve constraints.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from . import archetype as arch
from . import card_eval
from . import hypergeometric as hg
from . import mana_curve as mc
from . import matchup as mu
from .config import (
    DEFAULT_DECK_SIZE, DEFAULT_MAX_COPIES, DEFAULT_SIDEBOARD_SIZE,
)
from .models import Card, Deck, MetaField

BASIC_TAG = "basic"
SYNTH_BASIC_NAME = "Basic Land"


def _is_basic(card: Card) -> bool:
    return BASIC_TAG in {t.lower() for t in card.tags}


def _pool_index(pool: Sequence[Card]) -> Dict[str, Card]:
    index: Dict[str, Card] = {}
    for c in pool:
        index.setdefault(c.name, c)
    return index


@dataclass
class BuildConstraints:
    deck_size: int = DEFAULT_DECK_SIZE
    sideboard_size: int = DEFAULT_SIDEBOARD_SIZE
    max_copies: int = DEFAULT_MAX_COPIES
    land_budget: int = 24
    archetype: Optional[str] = None
    must_include: Tuple[str, ...] = ()
    banned: Tuple[str, ...] = ()


@dataclass
class BuildResult:
    deck: Deck
    sideboard: List[Card]
    objective: float
    components: Dict[str, float]
    iterations: int
    notes: List[str]


def _objective(deck: Deck, archetype: str, field: Optional[MetaField],
               model: Optional[mu.MatchupModel]) -> Dict[str, float]:
    """Compute the composite objective components for a deck."""
    curve_fit = mc.curve_fit_score(deck, archetype)
    consistency = hg.consistency_score(deck.land_count, deck.size or 1)
    if deck.size:
        scores = [card_eval.score_card(c, deck, field).total for c in deck.cards]
        avg_score = sum(scores) / len(scores)
    else:
        avg_score = 0.0
    if field is not None and not field.is_empty:
        model = model or mu.MatchupModel()
        win = model.expected_winrate(archetype, field) * 100.0
    else:
        win = 50.0
    penalty = 0.0
    errors = deck.validate(DEFAULT_DECK_SIZE, DEFAULT_MAX_COPIES)
    if errors:
        penalty = 100.0 * len(errors)
    total = curve_fit + consistency + avg_score + win - penalty
    return {
        "curve_fit": round(curve_fit, 2),
        "consistency": round(consistency, 2),
        "avg_card_score": round(avg_score, 2),
        "matchup_winrate": round(win, 2),
        "constraint_penalty": round(penalty, 2),
        "total": round(total, 2),
    }


def _greedy_fill(pool: Sequence[Card], archetype: str, c: BuildConstraints,
                 field: Optional[MetaField]) -> Deck:
    """Fill the deck greedily to `deck_size`.

    Lands are added first up to ``land_budget`` (basics are unlimited; real
    land cards capped at ``max_copies``). Non-land cards are then added by
    descending card score, each card up to ``max_copies`` copies, until the
    deck is full or the pool is exhausted.
    """
    pool_index = _pool_index(pool)
    counts: Dict[str, int] = {}
    cards: List[Card] = []

    def add(card: Card) -> None:
        cards.append(card)
        counts[card.name] = counts.get(card.name, 0) + 1

    def copies_left(card: Card) -> int:
        if _is_basic(card):
            return c.deck_size  # basics unlimited
        return max(0, c.max_copies - counts.get(card.name, 0))

    # ---- must-include seeding ----------------------------------------------
    for name in c.must_include:
        if name in c.banned:
            continue
        card = pool_index.get(name)
        if card is None:
            continue
        n = c.max_copies if not _is_basic(card) else c.deck_size
        for _ in range(n):
            if len(cards) >= c.deck_size:
                break
            add(card)

    # ---- lands -------------------------------------------------------------
    land_candidates = [card for card in pool if card.is_land and card.name not in c.banned]
    # prefer utility lands first, then basics; basics fill the remainder.
    land_candidates.sort(key=lambda card: card_eval.text_utility(card), reverse=True)
    if not land_candidates:
        land_candidates = [Card(name=SYNTH_BASIC_NAME, cmc=0, types=("land",), tags=(BASIC_TAG,))]
    while sum(1 for x in cards if x.is_land) < c.land_budget and len(cards) < c.deck_size:
        added_any = False
        for card in land_candidates:
            if copies_left(card) <= 0:
                continue
            add(card)
            added_any = True
            if sum(1 for x in cards if x.is_land) >= c.land_budget or len(cards) >= c.deck_size:
                break
        if not added_any:
            # all land candidates exhausted copies -> synthesize unlimited basics
            basic = land_candidates[0] if _is_basic(land_candidates[0]) else \
                Card(name=SYNTH_BASIC_NAME, cmc=0, types=("land",), tags=(BASIC_TAG,))
            add(basic)

    # ---- non-lands ---------------------------------------------------------
    deck = Deck(name="candidate", cards=list(cards), archetype=archetype)
    nonlands = [card for card in pool if not card.is_land and card.name not in c.banned]
    guard = 0
    while deck.size < c.deck_size and nonlands:
        scored = card_eval.rank_cards(nonlands, deck, field)
        added = False
        for s in scored:
            card = pool_index.get(s.name)
            if card is None:
                continue
            if copies_left(card) <= 0:
                continue
            add(card)
            deck = Deck(name="candidate", cards=list(cards), archetype=archetype)
            added = True
            break
        if not added:
            break
        guard += 1
        if guard > c.deck_size * c.max_copies + 10:
            break
    return deck


def _local_search(deck: Deck, pool: Sequence[Card], archetype: str,
                  field: Optional[MetaField], model: Optional[mu.MatchupModel],
                  c: BuildConstraints, max_iters: int = 60) -> Tuple[Deck, int]:
    """Swap-based local search: try replacing the lowest-scored copy with a better pool card."""
    pool_index = _pool_index(pool)
    best = deck
    best_obj = _objective(best, archetype, field, model)["total"]
    iters = 0
    improved = True
    while improved and iters < max_iters:
        improved = False
        iters += 1
        scored = {card.name: card_eval.score_card(card, best, field).total for card in best.cards}
        ordered = sorted(best.cards, key=lambda card: scored[card.name])
        for victim in ordered:
            if victim.name in c.must_include:
                continue
            if _is_basic(victim):
                # allow swapping basics only for better land cards (rarely)
                continue
            counts = best.card_counts()
            for cand in pool:
                if cand.name in c.banned:
                    continue
                if cand.is_land != victim.is_land:
                    continue
                if cand.name == victim.name:
                    continue
                if counts.get(cand.name, 0) >= c.max_copies and not _is_basic(cand):
                    continue
                new_cards = list(best.cards)
                idx = new_cards.index(victim)
                new_cards[idx] = cand
                candidate = Deck(name=best.name, cards=new_cards,
                                  sideboard=list(best.sideboard), archetype=archetype)
                obj = _objective(candidate, archetype, field, model)["total"]
                if obj > best_obj + 1e-6:
                    best = candidate
                    best_obj = obj
                    improved = True
                    break
            if improved:
                break
    return best, iters


def build(pool: Sequence[Card], constraints: BuildConstraints = BuildConstraints(),
          field: Optional[MetaField] = None,
          model: Optional[mu.MatchupModel] = None,
          max_iters: int = 60) -> BuildResult:
    """Build a deck + sideboard from `pool` under `constraints` vs `field`."""
    pool = [c for c in pool if c.name not in constraints.banned]
    if not pool:
        raise ValueError("card pool is empty after applying banned list")

    archetype = constraints.archetype or "midrange"
    deck = _greedy_fill(pool, archetype, constraints, field)
    if constraints.archetype is None:
        archetype = arch.best_archetype(deck)[0]
        deck = _greedy_fill(pool, archetype, constraints, field)

    deck, iters = _local_search(deck, pool, archetype, field, model,
                                constraints, max_iters=max_iters)
    deck.name = f"optimized-{archetype}"
    deck.archetype = archetype

    # Sideboard: top tech cards from the pool not maindeck.
    maindeck_names = set(deck.card_counts().keys())
    side_pool = [c for c in pool if c.name not in maindeck_names]
    side = mu.recommend_sideboard(side_pool, archetype, field,
                                  slots=constraints.sideboard_size)
    sideboard_cards = [card for card, _ in side]

    comps = _objective(deck, archetype, field, model)
    notes: List[str] = []
    errors = deck.validate(constraints.deck_size, constraints.max_copies)
    if errors:
        notes.append(f"constraint violations: {errors}")
    if comps["constraint_penalty"] > 0:
        notes.append("deck penalized for constraint violations")
    return BuildResult(
        deck=deck,
        sideboard=sideboard_cards,
        objective=comps["total"],
        components=comps,
        iterations=iters,
        notes=notes,
    )


__all__ = ["BuildConstraints", "BuildResult", "build"]