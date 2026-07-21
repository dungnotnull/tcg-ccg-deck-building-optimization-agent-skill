"""Unit tests for mana-curve analysis."""
from __future__ import annotations

import conftest
run = conftest.run

from tcg_deck_optimizer import mana_curve as mc
from tcg_deck_optimizer.models import Card, Deck


def _card(name, cmc, types=("creature",)):
    return Card(name=name, cmc=cmc, power=cmc, toughness=cmc, types=types)


def _deck_land_then(spell_counts):
    cards = [Card(name="Mountain", cmc=0, types=("land",), tags=("basic",))]
    cards = cards * 24
    for name, cmc, n in spell_counts:
        for _ in range(n):
            cards.append(_card(name, cmc))
    return Deck(name="t", cards=cards, archetype="aggro")


def test_curve_fractions_sum_to_one():
    deck = _deck_land_then([("a", 1, 12), ("b", 2, 12), ("c", 3, 12)])
    f = mc.curve_fractions(deck)
    assert abs(sum(f.values()) - 1.0) < 1e-9, f


def test_curve_fit_perfect_for_reference():
    # aggro reference is dominated by 1-2 drops; build a curve that matches
    deck = _deck_land_then([("a", 1, 14), ("b", 2, 12), ("c", 3, 8), ("d", 4, 2)])
    fit = mc.curve_fit_score(deck, "aggro")
    assert fit > 60.0, fit


def test_curve_distance_range():
    deck = _deck_land_then([("a", 1, 20), ("b", 6, 12)])
    d = mc.curve_distance(deck, "aggro")
    assert 0.0 <= d <= 1.0


def test_analyze_curve_returns_notes():
    deck = _deck_land_then([("a", 1, 18), ("b", 2, 18)])
    rep = mc.analyze_curve(deck, "aggro")
    assert 0.0 <= rep.fit_score <= 100.0
    assert isinstance(rep.curve_counts, dict)
    assert sum(rep.curve_counts.values()) == deck.nonland_size


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            run(n, f)
    print("test_mana_curve: all passed")