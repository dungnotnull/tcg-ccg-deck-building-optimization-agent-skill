"""Unit tests for the deck builder."""
from __future__ import annotations

import conftest
run = conftest.run

from tcg_deck_optimizer.deck_builder import BuildConstraints, build
from tcg_deck_optimizer.pool_examples import example_field, red_aggro_pool


def test_build_produces_legal_deck():
    pool = red_aggro_pool()
    field = example_field()
    res = build(pool, constraints=BuildConstraints(archetype="aggro", land_budget=22),
                field=field, max_iters=10)
    assert res.deck.size >= 60
    assert not res.deck.validate()
    assert res.deck.land_count == 22


def test_build_respects_max_copies():
    pool = red_aggro_pool()
    res = build(pool, constraints=BuildConstraints(archetype="aggro", land_budget=22),
                field=None, max_iters=10)
    counts = res.deck.card_counts()
    name_to_card = {c.name: c for c in res.deck.cards}
    for name, n in counts.items():
        card = name_to_card.get(name)
        if card is not None and "basic" in {t.lower() for t in card.tags}:
            continue
        assert n <= 4, (name, n)


def test_build_banned_excluded():
    pool = red_aggro_pool()
    banned = ("Lightning Bolt",)
    res = build(pool, constraints=BuildConstraints(archetype="aggro",
                land_budget=22, banned=banned), field=None, max_iters=10)
    assert "Lightning Bolt" not in res.deck.card_counts()


def test_build_must_include_present():
    pool = red_aggro_pool()
    res = build(pool, constraints=BuildConstraints(archetype="aggro",
                land_budget=22, must_include=("Ragavan",)), field=None, max_iters=10)
    assert res.deck.copies_of("Ragavan") >= 1


def test_build_empty_pool_raises():
    try:
        build([], constraints=BuildConstraints(archetype="aggro"))
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_build_components_keys():
    pool = red_aggro_pool()
    res = build(pool, constraints=BuildConstraints(archetype="aggro", land_budget=22),
                max_iters=5)
    keys = set(res.components)
    assert {"curve_fit", "consistency", "avg_card_score",
            "matchup_winrate", "constraint_penalty", "total"} <= keys


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            run(n, f)
    print("test_deck_builder: all passed")