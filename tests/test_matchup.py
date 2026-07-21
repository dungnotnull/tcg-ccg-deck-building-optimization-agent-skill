"""Unit tests for the matchup model."""
from __future__ import annotations

import conftest
run = conftest.run

from tcg_deck_optimizer.matchup import MatchupModel, analyze_matchup, recommend_sideboard
from tcg_deck_optimizer.models import Card, MetaDeck, MetaField


def test_expected_winrate_neutral_empty_field():
    m = MatchupModel()
    assert m.expected_winrate("aggro", MetaField(decks=())) == 0.5


def test_expected_winrate_weighted():
    field = MetaField(decks=(
        MetaDeck(name="A", archetype="aggro", share=0.5),
        MetaDeck(name="C", archetype="control", share=0.5),
    ))
    m = MatchupModel()
    wr = m.expected_winrate("aggro", field)
    # aggro vs aggro 0.5, aggro vs control 0.58 -> 0.54
    assert abs(wr - 0.54) < 1e-3, wr


def test_bayesian_update_moves_prior():
    m = MatchupModel()
    before = m.get("aggro", "control")
    m.update("aggro", "control", wins=18, games=20)
    after = m.get("aggro", "control")
    assert after > before, (before, after)


def test_analyze_matchup_report():
    field = MetaField(decks=(MetaDeck(name="A", archetype="aggro", share=0.6),
                              MetaDeck(name="M", archetype="midrange", share=0.4)))
    rep = analyze_matchup("control", field)
    assert 0.0 <= rep.expected_winrate <= 1.0
    assert rep.field_shares
    assert isinstance(rep.recommended_tech_tags, list)


def test_recommend_sideboard_returns_cards():
    field = MetaField(decks=(MetaDeck(name="A", archetype="aggro", share=1.0),))
    pool = [Card(name="Sweeper", cmc=4, types=("sorcery",), tags=("sweeper", "removal")),
            Card(name="Draw", cmc=2, types=("instant",), tags=("draw",))]
    sb = recommend_sideboard(pool, "control", field, slots=2)
    assert len(sb) == 2
    assert sb[0][0].name == "Sweeper"


def test_update_validation():
    m = MatchupModel()
    try:
        m.update("aggro", "control", wins=5, games=3)
        assert False
    except ValueError:
        pass


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            run(n, f)
    print("test_matchup: all passed")