"""Archetype classification and archetype-aware heuristics.

An archetype (aggro/midrange/control/combo/ramp) is identified from a deck's
aggregate signals: average CMC, land ratio, density of interaction, and tag
profile. The classifier returns a ranked candidate list plus a confidence
score so downstream code can fall back gracefully when the deck is hybrid.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from .config import REFERENCE_CURVES
from .models import Card, Deck


ARCHETYPES = ("aggro", "midrange", "control", "combo", "ramp")


@dataclass
class ArchetypeProfile:
    avg_cmc: float
    land_ratio: float
    interaction_density: float
    wincon_density: float
    ramp_density: float
    tag_profile: Dict[str, int]


def profile_deck(deck: Deck) -> ArchetypeProfile:
    """Compute the aggregate archetype signals for a deck."""
    nonlands = [c for c in deck.cards if not c.is_land]
    n = len(nonlands) or 1
    total_cmc = sum(c.cmc for c in nonlands)
    avg_cmc = total_cmc / n if n else 0.0
    land_ratio = deck.land_count / (deck.size or 1)
    interaction_tags = {"removal", "sweeper", "counter", "discard", "pump", "combat_trick"}
    interaction = sum(1 for c in nonlands if c.tag_set() & interaction_tags) / n
    wincon_tags = {"wincon", "combo", "burn", "threat"}
    wincon = sum(1 for c in nonlands if c.tag_set() & wincon_tags) / n
    ramp_tags = {"ramp", "ritual", "fetch"}
    ramp = sum(1 for c in nonlands if c.tag_set() & ramp_tags) / n
    tag_profile: Dict[str, int] = {}
    for c in deck.cards:
        for t in c.tag_set():
            tag_profile[t] = tag_profile.get(t, 0) + 1
    return ArchetypeProfile(
        avg_cmc=round(avg_cmc, 3),
        land_ratio=round(land_ratio, 4),
        interaction_density=round(interaction, 4),
        wincon_density=round(wincon, 4),
        ramp_density=round(ramp, 4),
        tag_profile=tag_profile,
    )


def archetype_scores(deck: Deck) -> Dict[str, float]:
    """Return a 0..100 score per archetype for `deck` (higher == more likely)."""
    p = profile_deck(deck)
    scores: Dict[str, float] = {}

    scores["aggro"] = _aggro_score(p)
    scores["midrange"] = _midrange_score(p)
    scores["control"] = _control_score(p)
    scores["combo"] = _combo_score(p)
    scores["ramp"] = _ramp_score(p)
    return scores


def _aggro_score(p: ArchetypeProfile) -> float:
    s = 0.0
    s += max(0.0, 40.0 - 30.0 * p.avg_cmc)             # low avg cmc
    s += max(0.0, 30.0 - 100.0 * max(0.0, p.land_ratio - 0.38))  # lower land ratio
    s += 20.0 if p.wincon_density >= 0.05 else 10.0 * p.wincon_density / 0.05
    s += min(10.0, p.interaction_density * 100.0)
    return round(min(100.0, max(0.0, s)), 2)


def _midrange_score(p: ArchetypeProfile) -> float:
    s = 0.0
    if 2.2 <= p.avg_cmc <= 3.4:
        s += 40.0
    else:
        s += max(0.0, 40.0 - 25.0 * abs(p.avg_cmc - 2.8))
    s += 30.0 if 0.38 <= p.land_ratio <= 0.44 else max(0.0, 30.0 - 120.0 * abs(p.land_ratio - 0.41))
    s += min(20.0, p.interaction_density * 100.0)
    s += min(10.0, p.wincon_density * 100.0)
    return round(min(100.0, max(0.0, s)), 2)


def _control_score(p: ArchetypeProfile) -> float:
    s = 0.0
    s += min(40.0, max(0.0, p.avg_cmc - 2.5) * 40.0)
    s += 30.0 if p.land_ratio >= 0.43 else max(0.0, 30.0 * (p.land_ratio / 0.43))
    s += min(30.0, p.interaction_density * 100.0)
    return round(min(100.0, max(0.0, s)), 2)


def _combo_score(p: ArchetypeProfile) -> float:
    s = 0.0
    combo_tags = p.tag_profile
    combo_pieces = sum(v for k, v in combo_tags.items() if k in ("combo", "combo_piece", "tutor"))
    s += min(40.0, combo_pieces * 8.0)
    s += min(25.0, p.wincon_density * 200.0)
    s += 20.0 if 0.34 <= p.land_ratio <= 0.40 else max(0.0, 20.0 - 120.0 * abs(p.land_ratio - 0.37))
    s += min(15.0, p.interaction_density * 80.0)
    return round(min(100.0, max(0.0, s)), 2)


def _ramp_score(p: ArchetypeProfile) -> float:
    s = 0.0
    s += min(40.0, p.ramp_density * 400.0)
    s += 30.0 if p.avg_cmc >= 3.6 else max(0.0, 30.0 * (p.avg_cmc / 3.6))
    s += 20.0 if p.land_ratio >= 0.42 else max(0.0, 20.0 * (p.land_ratio / 0.42))
    s += min(10.0, p.wincon_density * 100.0)
    return round(min(100.0, max(0.0, s)), 2)


def classify(deck: Deck, top_k: int = 3) -> List[Tuple[str, float]]:
    """Return the top-k archetype candidates with their scores (desc)."""
    scores = archetype_scores(deck)
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    return ranked[:top_k]


def best_archetype(deck: Deck) -> Tuple[str, float]:
    """Return the single most likely archetype for `deck`."""
    ranked = classify(deck, top_k=1)
    if not ranked:
        return ("midrange", 0.0)
    return ranked[0]


def reference_curve_for(archetype: str) -> Dict[int, float]:
    """Return the reference mana curve for an archetype (falls back to midrange)."""
    return REFERENCE_CURVES.get(archetype, REFERENCE_CURVES["midrange"])


__all__ = [
    "ARCHETYPES", "ArchetypeProfile", "profile_deck",
    "archetype_scores", "classify", "best_archetype", "reference_curve_for",
]