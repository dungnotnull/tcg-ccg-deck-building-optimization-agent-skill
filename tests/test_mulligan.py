"""Unit tests for the mulligan solver."""
from __future__ import annotations

import conftest
run = conftest.run

from tcg_deck_optimizer import mulligan as mul
from tcg_deck_optimizer.models import Card, Deck, MulliganConfig


def _deck(lands=24, size=60):
    cards = [Card(name="Land", cmc=0, types=("land",), tags=("basic",))] * lands
    cards += [Card(name=f"S{i}", cmc=2, power=2, toughness=2) for i in range(size - lands)]
    return Deck(name="t", cards=cards, archetype="midrange")


def test_keep_value_window():
    cfg = MulliganConfig()
    assert mul.hand_keep_value(3, _deck(), cfg) >= mul.hand_keep_value(0, _deck(), cfg)
    assert mul.hand_keep_value(7, _deck(), cfg) < mul.hand_keep_value(3, _deck(), cfg)


def test_decide_keeps_reasonable_hand():
    deck = _deck()
    d = mul.decide(3, deck)
    assert d.keep is True


def test_decide_mulls_land_starved_hand():
    deck = _deck(lands=20)
    d = mul.decide(0, deck)
    assert d.keep is False


def test_expected_keep_value_range():
    ev = mul.expected_keep_value(_deck())
    assert 0.0 <= ev <= 1.0


def test_opening_hand_distribution_sums_to_one():
    dist = mul.opening_hand_distribution(_deck())
    assert abs(sum(row['probability'] for row in dist) - 1.0) < 1e-3


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            run(n, f)
    print("test_mulligan: all passed")