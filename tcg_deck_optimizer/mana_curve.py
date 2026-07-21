"""Mana-curve analysis and optimization.

A mana curve describes the distribution of converted mana costs among the
non-land cards. This module scores a deck's curve against an archetype's
reference curve, computes the expected mana available per turn, and flags
dead draws (cards whose cost the deck cannot reliably pay).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Iterable, List

from . import hypergeometric as hg
from .config import REFERENCE_CURVES, VANILLA_BASELINE
from .models import Card, Deck


def curve_fractions(deck: Deck) -> Dict[int, float]:
    """Return ``{cmc_bucket: fraction_of_nonland_cards}`` (buckets 1..6)."""
    curve = deck.mana_curve()
    total = sum(curve.values())
    if total == 0:
        return {b: 0.0 for b in curve}
    return {b: curve[b] / total for b in curve}


def curve_distance(deck: Deck, archetype: str) -> float:
    """Total-variation distance (0..1) to the archetype reference curve.

    0.0 == perfect fit; 1.0 == maximally divergent.
    """
    ref = REFERENCE_CURVES.get(archetype)
    if ref is None:
        # fall back to midrange reference if an unknown archetype is supplied
        ref = REFERENCE_CURVES["midrange"]
    got = curve_fractions(deck)
    return 0.5 * sum(abs(got[b] - ref.get(b, 0.0)) for b in got)


def curve_fit_score(deck: Deck, archetype: str) -> float:
    """0..100 curve-fit score (higher == better)."""
    dist = curve_distance(deck, archetype)
    return round(max(0.0, 100.0 * (1.0 - dist)), 2)


def expected_mana_available(land_count: int, deck_size: int, turn: int,
                             on_play: bool = True) -> float:
    """Expected mana sources available on `turn` (first-order hypergeometric)."""
    return hg.expected_lands_by_turn(land_count, deck_size, turn, on_play=on_play)


@dataclass
class CurveReport:
    archetype: str
    curve_counts: Dict[int, int]
    curve_fractions: Dict[int, float]
    reference_curve: Dict[int, float]
    fit_score: float
    distance: float
    dead_draw_risk: Dict[int, float]
    consistency_score: float
    land_count: int
    notes: List[str]


def analyze_curve(deck: Deck, archetype: str, on_play: bool = True) -> CurveReport:
    """Produce a full mana-curve report for a deck."""
    counts = deck.mana_curve()
    fracs = curve_fractions(deck)
    ref = REFERENCE_CURVES.get(archetype, REFERENCE_CURVES["midrange"])
    fit = curve_fit_score(deck, archetype)
    dist = curve_distance(deck, archetype)

    notes: List[str] = []
    land_count = deck.land_count
    deck_size = deck.size or 1

    # Dead-draw risk: probability of having a card of cost c but not enough lands.
    dead_risk: Dict[int, float] = {}
    for bucket, n in counts.items():
        if n == 0:
            dead_risk[bucket] = 0.0
            continue
        # P(lands seen <= bucket - 1) by the turn we'd want to cast this
        target_turn = max(bucket, 2)
        seen = hg.seen_cards(target_turn, on_play=on_play)
        p_short = hg.cdf_le(bucket - 1, deck_size, land_count, seen)
        dead_risk[bucket] = round(p_short, 4)

    # Heuristic notes
    if land_count and land_count / deck_size < 0.33:
        notes.append("Low land ratio: risk of colour/curve screw")
    if land_count and land_count / deck_size > 0.46:
        notes.append("High land ratio: risk of flooding in long games")
    if fracs.get(1, 0.0) > 0.30 and archetype not in ("aggro", "combo"):
        notes.append("Heavy one-drop density atypical for this archetype")
    if fracs.get(6, 0.0) > 0.12 and archetype not in ("control", "ramp"):
        notes.append("Heavy high-cmc density atypical for this archetype")
    if dist > 0.25:
        notes.append(f"Curve diverges {dist:.0%} from {archetype} reference")

    consistency = hg.consistency_score(land_count, deck_size, on_play=on_play)

    return CurveReport(
        archetype=archetype,
        curve_counts=counts,
        curve_fractions=fracs,
        reference_curve=ref,
        fit_score=fit,
        distance=round(dist, 4),
        dead_draw_risk=dead_risk,
        consistency_score=consistency,
        land_count=land_count,
        notes=notes,
    )


__all__ = [
    "curve_fractions", "curve_distance", "curve_fit_score",
    "expected_mana_available", "analyze_curve", "CurveReport",
]