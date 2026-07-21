"""Matchup matrix and expected field win-rate computation.

The matchup matrix maps archetype-vs-archetype win probabilities (0..1) for
the row archetype. The expected win-rate against a field is the share-weighted
sum of the per-archetype matchup probabilities. The module also recommends
sideboard tech cards by scoring pool cards against the dominant archetypes.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from .config import MATCHUP_PRIORS
from .models import Card, Deck, MetaField


MatchupMatrix = Dict[str, Dict[str, float]]


def load_priors() -> MatchupMatrix:
    """Return a fresh deep copy of the seeded matchup priors."""
    return {row: dict(col) for row, col in MATCHUP_PRIORS.items()}


class MatchupModel:
    """Mutable matchup matrix with Bayesian updates from observed results."""

    def __init__(self, priors: Optional[MatchupMatrix] = None) -> None:
        self.matrix: MatchupMatrix = priors if priors is not None else load_priors()
        self.observations: Dict[Tuple[str, str], Tuple[int, int]] = {}

    def get(self, archetype: str, opponent: str) -> float:
        """Return P(row archetype beats opponent) with a neutral 0.5 fallback."""
        row = self.matrix.get(archetype)
        if row is None:
            return 0.5
        return row.get(opponent, 0.5)

    def update(self, archetype: str, opponent: str, wins: int, games: int) -> None:
        """Bayesian update toward the observed win-rate with shrinkage."""
        if games <= 0 or wins < 0 or wins > games:
            raise ValueError("wins must satisfy 0 <= wins <= games and games > 0")
        prior = self.get(archetype, opponent)
        # pseudo-count shrinkage: prior weight ~ 20 games
        prior_weight = 20.0
        observed = wins / games
        updated = (prior * prior_weight + observed * games) / (prior_weight + games)
        self.matrix.setdefault(archetype, {})[opponent] = round(updated, 4)
        key = (archetype, opponent)
        w, g = self.observations.get(key, (0, 0))
        self.observations[key] = (w + wins, g + games)

    def expected_winrate(self, archetype: str, field: MetaField) -> float:
        """Share-weighted expected win-rate of `archetype` against `field`."""
        if field.is_empty:
            return 0.5
        total = 0.0
        for opp in field.decks:
            total += opp.share * self.get(archetype, opp.archetype)
        return round(total, 4)

    def field_vulnerability(self, field: MetaField) -> Dict[str, float]:
        """Per-archetype share of the field (a vulnerability heatmap)."""
        return field.archetype_shares()


@dataclass
class MatchupReport:
    archetype: str
    expected_winrate: float
    per_opponent: Dict[str, float]
    field_shares: Dict[str, float]
    good_matchups: List[str]
    bad_matchups: List[str]
    recommended_tech_tags: List[str]


def analyze_matchup(archetype: str, field: MetaField,
                     model: Optional[MatchupModel] = None) -> MatchupReport:
    """Produce a full matchup report for `archetype` vs `field`."""
    model = model or MatchupModel()
    shares = field.archetype_shares()
    per_opp: Dict[str, float] = {}
    for opp_arch, share in shares.items():
        per_opp[opp_arch] = round(share * model.get(archetype, opp_arch), 4)
    expected = model.expected_winrate(archetype, field)
    good = [a for a, p in sorted(
        ((a, model.get(archetype, a)) for a in shares),
        key=lambda kv: kv[1], reverse=True) if p >= 0.52][:3]
    bad = [a for a, p in sorted(
        ((a, model.get(archetype, a)) for a in shares),
        key=lambda kv: kv[1]) if p <= 0.48][:3]
    tech_tags = _recommend_tech_tags(shares)
    return MatchupReport(
        archetype=archetype,
        expected_winrate=expected,
        per_opponent=per_opp,
        field_shares=shares,
        good_matchups=good,
        bad_matchups=bad,
        recommended_tech_tags=tech_tags,
    )


def _recommend_tech_tags(field_shares: Dict[str, float]) -> List[str]:
    """Return the synergy tags of tech cards that answer the dominant field."""
    if not field_shares:
        return ["removal", "draw", "flexible"]
    top = max(field_shares.items(), key=lambda kv: kv[1])[0]
    return {
        "aggro":    ["removal", "sweeper", "lifelink", "ward", "blocker"],
        "midrange": ["removal", "draw", "efficient", "flexible"],
        "control":  ["discard", "resilient", "recursive", "unrefutable"],
        "combo":    ["counter", "discard", "removal", "hate"],
        "ramp":     ["land_hate", "removal", "pressure", "haste"],
    }.get(top, ["removal", "draw", "flexible"])


def recommend_sideboard(pool: Sequence[Card], archetype: str,
                        field: Optional[MetaField], slots: int = 15) -> List[Tuple[Card, float]]:
    """Score and return the top `slots` sideboard tech cards from `pool`.

    When no metagame field is supplied, tech tags fall back to a neutral
    utility set (removal / draw / flexible) so the sideboard is still usable.
    """
    if slots <= 0 or not pool:
        return []
    if field is None or field.is_empty:
        wanted = ["removal", "draw", "flexible"]
    else:
        report = analyze_matchup(archetype, field)
        wanted = report.recommended_tech_tags
    wanted_set = set(wanted)
    scored: List[Tuple[Card, float]] = []
    for card in pool:
        tags = card.tag_set()
        base = 20.0
        for tag in tags & wanted_set:
            base += 10.0
        if card.cmc <= 2:
            base += 4.0
        scored.append((card, round(min(100.0, base), 2)))
    scored.sort(key=lambda kv: kv[1], reverse=True)
    return scored[:slots]


__all__ = [
    "MatchupMatrix", "MatchupModel", "MatchupReport",
    "load_priors", "analyze_matchup", "recommend_sideboard",
]