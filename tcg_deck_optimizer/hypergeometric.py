"""Hypergeometric draw-probability math for deck consistency analysis.

The hypergeometric distribution is the canonical model for sampling without
replacement (exactly the situation of drawing cards from a shuffled deck).

    P(X = k) = C(K, k) * C(N - K, n - k) / C(N, n)

where:
    N = population size           (deck size)
    K = success states in pop     (copies of a target card / lands)
    n = draws                     (cards seen so far)
    k = desired successes

All functions are pure, deterministic and overflow-safe via :func:`log_comb`
which works in log-space for large arguments. No third-party imports.
"""
from __future__ import annotations

import math
from typing import Iterable, List, Sequence


def log_factorial(n: int) -> float:
    """Natural log of n! (Stirling-free; exact integer math for n>=0)."""
    if n < 0:
        raise ValueError(f"log_factorial undefined for n={n}")
    return sum(math.log(i) for i in range(1, n + 1)) if n > 0 else 0.0


def log_comb(n: int, k: int) -> float:
    """Natural log of C(n, k), log-space for numerical stability."""
    if k < 0 or k > n:
        return -math.inf
    k = min(k, n - k)
    return log_factorial(n) - log_factorial(k) - log_factorial(n - k)


def comb(n: int, k: int) -> int:
    """Integer binomial coefficient C(n, k)."""
    if k < 0 or k > n:
        return 0
    if k == 0 or k == n:
        return 1
    k = min(k, n - k)
    num = 1
    den = 1
    for i in range(1, k + 1):
        num = num * (n - k + i)
        den = den * i
    return num // den


def pmf(k: int, N: int, K: int, n: int) -> float:
    """Hypergeometric probability mass: P(X = k | N, K, n)."""
    if n <= 0 or N <= 0 or K < 0 or K > N:
        return 0.0
    if k < 0 or k > n or k > K or (n - k) > (N - K):
        return 0.0
    return math.exp(log_comb(K, k) + log_comb(N - K, n - k) - log_comb(N, n))


def cdf_le(k: int, N: int, K: int, n: int) -> float:
    """P(X <= k)."""
    return sum(pmf(i, N, K, n) for i in range(0, k + 1))


def cdf_ge(k: int, N: int, K: int, n: int) -> float:
    """P(X >= k) = 1 - P(X <= k - 1)."""
    if k <= 0:
        return 1.0
    return max(0.0, 1.0 - cdf_le(k - 1, N, K, n))


def p_exact(copies: int, deck_size: int, seen: int, k: int) -> float:
    """P(exactly k copies seen in `seen` cards) from a `deck_size` deck."""
    return pmf(k, deck_size, copies, seen)


def p_at_least(copies: int, deck_size: int, seen: int, k: int = 1) -> float:
    """P(at least k copies seen) - the workhorse for consistency metrics."""
    return cdf_ge(k, deck_size, copies, seen)


def p_at_least_one(copies: int, deck_size: int, seen: int) -> float:
    """P(at least one copy of a card seen in `seen` cards)."""
    return p_at_least(copies, deck_size, seen, 1)


def seen_cards(turn: int, opening_hand: int = 7,
               on_play: bool = True, mulligans: int = 0) -> int:
    """Number of cards seen by the start of a given turn.

    On the play you draw on your draw step starting turn 2; on the draw you
    draw on turn 1. Each mulligan reduces the opening hand by 1.
    """
    hand = opening_hand - mulligans
    if hand < 0:
        hand = 0
    draws = max(0, turn - 1) if on_play else turn
    return hand + draws


def p_land_drop_by_turn(land_count: int, deck_size: int, turn: int,
                        on_play: bool = True, mulligans: int = 0,
                        target_lands: int = 1) -> float:
    """P(having at least `target_lands` among the cards seen by `turn`).

    This is a first-order approximation: it does not model cantrips, fetch
    thinning, or lands already played. It is the standard published first-order
    hypergeometric estimator used by deck-builders (see SECOND-KNOWLEDGE-BRAIN.md
    Section 1.2).
    """
    seen = seen_cards(turn, mulligans=mulligans, on_play=on_play)
    return p_at_least(land_count, deck_size, seen, target_lands)


def expected_lands_by_turn(land_count: int, deck_size: int, turn: int,
                           on_play: bool = True, mulligans: int = 0) -> float:
    """Expected number of lands among the cards seen by `turn`."""
    seen = seen_cards(turn, mulligans=mulligans, on_play=on_play)
    if seen <= 0:
        return 0.0
    return seen * (land_count / deck_size)


def consistency_score(land_count: int, deck_size: int,
                      target_turns: Iterable[int] = (2, 3, 4, 5),
                      on_play: bool = True) -> float:
    """A 0..100 composite land-drop consistency score.

    Penalizes both missing early land drops and flooding. Scored as the
    mean probability of hitting the first ``target_turns`` land drops, capped
    for the flood tail. A higher score is better.
    """
    turns = list(target_turns)
    if not turns:
        return 0.0
    hits = []
    for t in turns:
        p_hit = p_land_drop_by_turn(land_count, deck_size, t, on_play=on_play,
                                    target_lands=t)
        # Flood penalty: penalize drawing materially more lands than the drop.
        p_flood = cdf_ge(t + 2, deck_size, land_count,
                         seen_cards(t, on_play=on_play))
        hits.append(max(0.0, p_hit - 0.5 * p_flood))
    return round(100.0 * sum(hits) / len(hits), 2)


def draw_consistency_curve(copies: int, deck_size: int,
                            turns: Sequence[int] = (1, 2, 3, 4, 5, 6, 7),
                            on_play: bool = True) -> List[dict]:
    """Return a per-turn list of P(at least one copy) for a key card."""
    out: List[dict] = []
    for t in turns:
        seen = seen_cards(t, on_play=on_play)
        out.append({
            "turn": t,
            "seen": seen,
            "p_at_least_one": round(p_at_least_one(copies, deck_size, seen), 4),
            "p_at_least_two": round(p_at_least(copies, deck_size, seen, 2), 4),
        })
    return out


__all__ = [
    "log_factorial", "log_comb", "comb",
    "pmf", "cdf_le", "cdf_ge",
    "p_exact", "p_at_least", "p_at_least_one",
    "seen_cards", "p_land_drop_by_turn", "expected_lands_by_turn",
    "consistency_score", "draw_consistency_curve",
]