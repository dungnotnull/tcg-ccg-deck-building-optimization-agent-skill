"""Card evaluation: vanilla test, synergy value, and meta value.

The card score is a weighted blend of three orthogonal signals documented in
SECOND-KNOWLEDGE-BRAIN.md Section 1.3:

    score = w_v * vanilla + w_s * synergy + w_m * meta   (each component 0..100)

The vanilla test compares a card's stat budget to the published baseline for
its cost. Synergy value rewards tag overlap with the rest of the deck. Meta
value rewards cards whose tags are good against the dominant field.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Set

from .config import VANILLA_BASELINE
from .models import Card, Deck, MetaField


def vanilla_score(card: Card) -> float:
    """Return a 0..100 vanilla-test score for a creature.

    Non-creature cards score purely on text-utility (see :func:`text_utility`),
    since the vanilla test only applies to stat-bearing cards. The baseline is
    the expected power+toughness for an on-curve vanilla creature at that cost;
    cards with relevant text get a small bonus.
    """
    baseline = VANILLA_BASELINE.get(card.cmc, VANILLA_BASELINE[8])
    if not card.is_creature:
        return text_utility(card)
    if baseline <= 0:
        # 0-drop baseline = 1; anything above is excellent.
        return min(100.0, 50.0 + 50.0 * card.stats_total)
    ratio = card.stats_total / baseline
    base = max(0.0, min(100.0, 60.0 * ratio))
    # Text-utility bonus (evasion, draw, removal etc.) - capped.
    text_bonus = 0.0
    lower_tags = {t.lower() for t in card.tags}
    for kw in ("evasion", "draw", "removal", "haste", "lifelink", "ward", "reach"):
        if kw in lower_tags:
            text_bonus += 6.0
    return round(min(100.0, base + text_bonus), 2)


def text_utility(card: Card) -> float:
    """Heuristic 0..100 utility for non-creature spells / utility lands."""
    lower_tags = {t.lower() for t in card.tags}
    lower_text = card.text.lower()
    score = 30.0  # baseline for a playable spell at parity
    for kw, bonus in (
        ("draw", 12.0), ("removal", 14.0), ("sweeper", 12.0),
        ("ramp", 10.0), ("counter", 10.0), ("discard", 8.0),
        ("tutor", 14.0), ("resilient", 8.0), ("recursive", 8.0),
        ("flexible", 6.0), ("instant", 6.0),
    ):
        if kw in lower_tags or kw in lower_text:
            score += bonus
    # Cost efficiency: low-cmc interaction is more valuable.
    if card.cmc <= 2:
        score += 6.0
    elif card.cmc >= 6:
        score -= 6.0
    return round(min(100.0, max(0.0, score)), 2)


def synergy_with_deck(card: Card, deck: Deck) -> float:
    """Return 0..100 synergy value for `card` within `deck`.

    Synergy = tag-overlap density. A card shares a synergy cluster with the deck
    if any of its tags appear at least 2 times among the deck's other cards.
    """
    if deck.size == 0:
        return 0.0
    deck_tags = deck.tag_counts()
    # exclude the card itself if it is already in the deck (per-copy basis)
    own_contribution = {t: 1 for t in card.tag_set()}
    overlap = 0
    cluster_hits = 0
    for tag in card.tag_set():
        present = deck_tags.get(tag, 0) - own_contribution.get(tag, 0)
        if present >= 2:
            overlap += present
            cluster_hits += 1
    # More clusters and denser overlap => higher synergy, diminishing returns.
    density = overlap / max(deck.nonland_size, 1)
    cluster_score = min(60.0, cluster_hits * 20.0)
    density_score = min(40.0, density * 200.0)
    return round(cluster_score + density_score, 2)


def meta_value(card: Card, field: Optional[MetaField]) -> float:
    """Return 0..100 metagame value of `card` against the field.

    Cards whose tags answer the dominant archetypes score higher. With no field
    supplied we return a neutral 50.0.
    """
    if field is None or field.is_empty:
        return 50.0
    shares = field.archetype_shares()
    lower_tags = {t.lower() for t in card.tags}
    lower_text = card.text.lower()
    value = 0.0
    for archetype, share in shares.items():
        weight = share
        if archetype == "aggro":
            if any(t in lower_tags or t in lower_text for t in
                   ("removal", "sweeper", "lifelink", "ward", "blocker")):
                value += 80.0 * weight
        elif archetype == "control":
            if any(t in lower_tags or t in lower_text for t in
                   ("discard", "unrefutable", "resilient", "recursive", "recursive")):
                value += 70.0 * weight
        elif archetype == "combo":
            if any(t in lower_tags or t in lower_text for t in
                   ("counter", "discard", "removal", "hate")):
                value += 78.0 * weight
        elif archetype == "ramp":
            if any(t in lower_tags or t in lower_text for t in
                   ("land_hate", "removal", "pressure", "haste")):
                value += 72.0 * weight
        elif archetype == "midrange":
            if any(t in lower_tags or t in lower_text for t in
                   ("removal", "draw", "efficient", "flexible")):
                value += 68.0 * weight
        else:
            value += 50.0 * weight
    return round(min(100.0, value), 2)


@dataclass
class CardScore:
    name: str
    vanilla: float
    synergy: float
    meta: float
    total: float
    cmc: int
    notes: List[str]


def score_card(card: Card, deck: Deck, field: Optional[MetaField] = None,
                weights: Sequence[float] = (0.45, 0.35, 0.20)) -> CardScore:
    """Score a single card in the context of a deck + field."""
    if len(weights) != 3 or abs(sum(weights) - 1.0) > 1e-6:
        raise ValueError("weights must be 3 values summing to 1.0")
    w_v, w_s, w_m = weights
    vanilla = vanilla_score(card)
    synergy = synergy_with_deck(card, deck)
    meta = meta_value(card, field)
    total = round(vanilla * w_v + synergy * w_s + meta * w_m, 2)
    notes: List[str] = []
    if vanilla < 35.0:
        notes.append("below vanilla baseline")
    if synergy >= 70.0:
        notes.append("strong synergy cluster")
    if meta >= 70.0:
        notes.append("strong meta answer")
    return CardScore(
        name=card.name, vanilla=vanilla, synergy=synergy, meta=meta,
        total=total, cmc=card.cmc, notes=notes,
    )


def rank_cards(pool: Iterable[Card], deck: Deck,
               field: Optional[MetaField] = None,
               weights: Sequence[float] = (0.45, 0.35, 0.20)) -> List[CardScore]:
    """Return all pool cards ranked by total score (descending)."""
    scored = [score_card(c, deck, field, weights) for c in pool]
    scored.sort(key=lambda s: s.total, reverse=True)
    return scored


__all__ = [
    "vanilla_score", "text_utility", "synergy_with_deck", "meta_value",
    "score_card", "rank_cards", "CardScore",
]