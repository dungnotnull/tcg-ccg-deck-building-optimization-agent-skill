"""Mulligan decision solver.

The solver evaluates keep-vs-mulligan using a first-order expected-value
model: each opening hand is scored by its land-count placement against the
deck's target keep window, weighted by the cost of taking an additional
mulligan. When the expected value of a mulligan exceeds the keep value we
recommend shipping the hand. Uses the hypergeometric distribution to estimate
the distribution of land counts in a fresh hand.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from . import hypergeometric as hg
from .config import OPENING_HAND_SIZE
from .models import Deck, MulliganConfig


@dataclass
class MulliganDecision:
    keep: bool
    hand_lands: int
    keep_value: float
    mulligan_value: float
    reason: str


def hand_keep_value(hand_lands: int, deck: Deck, cfg: MulliganConfig) -> float:
    """Score a kept opening hand (0..1). Peak at the keep window, penalize screw/flood."""
    if hand_lands < cfg.min_keep_lands:
        return 0.5 * (hand_lands / max(cfg.min_keep_lands, 1))
    if hand_lands > cfg.max_keep_lands:
        over = hand_lands - cfg.max_keep_lands
        span = cfg.opening_hand_size - cfg.max_keep_lands
        return max(0.0, 0.85 - 0.4 * (over / max(span, 1)))
    return 0.95


def expected_keep_value(deck: Deck, cfg: Optional[MulliganConfig] = None,
                        hand_size: int = OPENING_HAND_SIZE) -> float:
    """Expected value of a freshly drawn ``hand_size``-card hand."""
    cfg = cfg or MulliganConfig()
    if deck.size <= 0:
        return 0.0
    lands = deck.land_count
    ev = 0.0
    for k in range(0, hand_size + 1):
        p = hg.p_exact(lands, deck.size, hand_size, k)
        if p <= 0.0:
            continue
        ev += p * hand_keep_value(k, deck, cfg)
    return ev


def mulligan_value(deck: Deck, cfg: Optional[MulliganConfig] = None,
                    mulligans_taken: int = 0) -> float:
    """Expected value of taking an additional mulligan now.

    Penalized by :attr:`MulliganConfig.cost_per_mulligan` and (optionally)
    improved by a scry-one after the mulligan (modelled as a small bonus).
    """
    cfg = cfg or MulliganConfig()
    if mulligans_taken >= cfg.opening_hand_size - 1:
        return 0.0
    next_hand_size = cfg.opening_hand_size - mulligans_taken - 1
    ev_next = expected_keep_value(deck, cfg, hand_size=next_hand_size)
    scry_bonus = 0.04 if cfg.allow_scry_after_mulligan else 0.0
    return max(0.0, ev_next + scry_bonus - cfg.cost_per_mulligan)


def decide(hand_lands: int, deck: Deck, cfg: MulliganConfig = MulliganConfig(),
           mulligans_taken: int = 0) -> MulliganDecision:
    """Return a keep/mulligan recommendation for the given hand."""
    keep_v = hand_keep_value(hand_lands, deck, cfg)
    mull_v = mulligan_value(deck, cfg, mulligans_taken)
    if keep_v >= mull_v:
        reason = (
            "within keep window" if cfg.min_keep_lands <= hand_lands <= cfg.max_keep_lands
            else "marginal hand; mulligan not better than keeping"
        )
        return MulliganDecision(
            keep=True, hand_lands=hand_lands, keep_value=round(keep_v, 4),
            mulligan_value=round(mull_v, 4), reason=reason,
        )
    return MulliganDecision(
        keep=False, hand_lands=hand_lands, keep_value=round(keep_v, 4),
        mulligan_value=round(mull_v, 4), reason="mulligan EV exceeds keep EV",
    )


def opening_hand_distribution(deck: Deck,
                               hand_size: int = OPENING_HAND_SIZE) -> List[dict]:
    """Return the full land-count distribution for a fresh opening hand."""
    out: List[dict] = []
    for k in range(0, hand_size + 1):
        out.append({
            "lands": k,
            "probability": round(hg.p_exact(deck.land_count, deck.size, hand_size, k), 4),
        })
    return out


__all__ = [
    "MulliganDecision", "hand_keep_value", "expected_keep_value",
    "mulligan_value", "decide", "opening_hand_distribution",
]