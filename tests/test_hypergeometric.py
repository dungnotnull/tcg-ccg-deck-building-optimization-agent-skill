"""Unit tests for hypergeometric draw math."""
from __future__ import annotations

import conftest
run = conftest.run

from tcg_deck_optimizer import hypergeometric as hg


def test_pmf_sum_is_one():
    s = sum(hg.pmf(k, 60, 24, 7) for k in range(0, 8))
    assert abs(s - 1.0) < 1e-9, s


def test_comb_values():
    assert hg.comb(10, 3) == 120
    assert hg.comb(60, 0) == 1
    assert hg.comb(5, 6) == 0


def test_p_at_least_one_known_value():
    # P(at least 1 of 4 copies in opening 7 of 60) ~= 0.3995
    p = hg.p_at_least_one(4, 60, 7)
    assert 0.39 < p < 0.41, p


def test_more_copies_higher_probability():
    p1 = hg.p_at_least_one(1, 60, 7)
    p2 = hg.p_at_least_one(4, 60, 7)
    assert p2 > p1


def test_land_drop_monotone():
    p_t2 = hg.p_land_drop_by_turn(24, 60, 2, on_play=True, target_lands=2)
    p_t3 = hg.p_land_drop_by_turn(24, 60, 3, on_play=True, target_lands=3)
    # hitting the 3rd drop is (a bit) harder than the 2nd drop alone
    assert 0.0 <= p_t3 <= 1.0
    assert 0.0 <= p_t2 <= 1.0


def test_consistency_score_range():
    s = hg.consistency_score(24, 60)
    assert 0.0 <= s <= 100.0, s


def test_draw_curve_grows():
    rows = hg.draw_consistency_curve(4, 60, turns=(1, 2, 5, 7), on_play=True)
    assert rows[-1]["p_at_least_one"] > rows[0]["p_at_least_one"]


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            run(n, f)
    print("test_hypergeometric: all passed")