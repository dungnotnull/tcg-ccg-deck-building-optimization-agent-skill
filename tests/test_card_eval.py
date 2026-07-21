"""Unit tests for card evaluation (vanilla / synergy / meta)."""
from __future__ import annotations

import conftest
run = conftest.run

from tcg_deck_optimizer import card_eval
from tcg_deck_optimizer.models import Card, Deck, MetaDeck, MetaField


def _c(name, cmc, p=0, t=0, tags=(), types=("creature",)):
    return Card(name=name, cmc=cmc, power=p, toughness=t, tags=tags, types=types)


def test_vanilla_baseline_on_curve():
    # 2/2 for 2 is roughly the baseline for cmc 2 (baseline 3.0); ratio ~ 4/3
    card = _c("Bear", 2, 2, 2)
    s = card_eval.vanilla_score(card)
    assert 0.0 <= s <= 100.0
    assert s >= 60.0  # on-curve baseline should be >= 60


def test_vanilla_underpowered_lower():
    bad = _c("Weak", 4, 1, 1)
    good = _c("Great", 4, 5, 5)
    assert card_eval.vanilla_score(good) > card_eval.vanilla_score(bad)


def test_synergy_rises_with_cluster():
    goblin = _c("G", 1, 1, 1, tags=("goblin",))
    deck = Deck(name="d", cards=[goblin] * 8, archetype="aggro")
    goblin2 = _c("G2", 1, 1, 1, tags=("goblin",))
    s = card_eval.synergy_with_deck(goblin2, deck)
    assert s > 0.0


def test_meta_value_neutral_without_field():
    card = _c("R", 2, 0, 0, tags=("removal",), types=("instant",))
    assert card_eval.meta_value(card, None) == 50.0


def test_meta_value_removal_vs_aggro_field():
    removal = _c("R", 2, 0, 0, tags=("removal",), types=("instant",))
    field = MetaField(decks=(MetaDeck(name="R", archetype="aggro", share=1.0),))
    v = card_eval.meta_value(removal, field)
    assert v > 50.0


def test_score_card_components():
    card = _c("X", 2, 2, 2, tags=("removal",))
    deck = Deck(name="d", cards=[card], archetype="aggro")
    s = card_eval.score_card(card, deck)
    assert s.total <= 100.0 and s.total >= 0.0
    assert {"vanilla", "synergy", "meta", "total"} <= set(vars(s))


def test_weights_validation():
    card = _c("X", 2, 2, 2)
    deck = Deck(name="d", cards=[card], archetype="aggro")
    try:
        card_eval.score_card(card, deck, weights=(0.5, 0.5, 0.5))
        assert False, "should have raised"
    except ValueError:
        pass


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            run(n, f)
    print("test_card_eval: all passed")