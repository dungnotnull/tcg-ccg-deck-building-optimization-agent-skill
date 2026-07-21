"""End-to-end scenario tests mirroring tests/test-scenarios.md.

These are the runnable counterparts of the documented scenarios; they exercise
the full build + analyze + report pipeline and assert the declared gates +
verdict behaviour. Also runnable via tools/run_test_scenarios.py.
"""
from __future__ import annotations

import conftest
run = conftest.run

from tcg_deck_optimizer.analyzer import analyze_deck
from tcg_deck_optimizer.deck_builder import BuildConstraints, build
from tcg_deck_optimizer.models import MetaDeck, MetaField
from tcg_deck_optimizer.pool_examples import blue_control_pool, example_field, red_aggro_pool
from tcg_deck_optimizer.report import VERDICTS


def _aggro_deck():
    return build(red_aggro_pool(),
                 constraints=BuildConstraints(archetype="aggro", land_budget=22),
                 field=example_field(), max_iters=8).deck


def _control_deck():
    return build(blue_control_pool(),
                 constraints=BuildConstraints(archetype="control", land_budget=26),
                 field=example_field(), max_iters=8).deck


def test_s1_standard_analysis():
    deck = _aggro_deck()
    report, md, verdict = analyze_deck(deck, field=example_field(), hand_lands=3)
    assert deck.size >= 60 and not deck.validate()
    assert verdict in VERDICTS
    assert report.curve.fit_score >= 0
    assert report.matchups is not None
    assert "Disclosure / Limitations" in md


def test_s2_minimal_input():
    deck = build(red_aggro_pool(),
                 constraints=BuildConstraints(), field=None, max_iters=8).deck
    report, _, verdict = analyze_deck(deck, field=None, hand_lands=2)
    assert verdict in VERDICTS
    assert report.degradation_level >= 1
    assert any("metagame" in lim for lim in report.limitations)


def test_s3_comparison():
    a = _aggro_deck()
    b = _control_deck()
    ra, _, va = analyze_deck(a, field=example_field(), hand_lands=3)
    rb, _, vb = analyze_deck(b, field=example_field(), hand_lands=3)
    sa = ra.curve.fit_score + ra.consistency
    sb = rb.curve.fit_score + rb.consistency
    assert ra.archetype != rb.archetype
    assert va in VERDICTS and vb in VERDICTS


def test_s4_risk_conflict():
    deck = _control_deck()
    hostile = MetaField(decks=(
        MetaDeck(name="Red", archetype="aggro", share=0.65),
        MetaDeck(name="Combo", archetype="combo", share=0.20),
        MetaDeck(name="Mirror", archetype="control", share=0.15),
    ))
    report, md, verdict = analyze_deck(deck, field=hostile, hand_lands=4)
    assert verdict in VERDICTS
    assert report.matchups.bad_matchups
    assert "Best" in md and "Base" in md and "Worst" in md


def test_s5_degraded_mode():
    deck = _aggro_deck()
    report, md, verdict = analyze_deck(deck, field=MetaField(decks=()),
                                         evidence=None, hand_lands=1)
    assert report.degradation_level >= 1
    assert report.limitations
    assert verdict in VERDICTS


def test_gates_exercised():
    deck = _aggro_deck()
    report, md, verdict = analyze_deck(deck, field=example_field(), hand_lands=3)
    assert report.curve.fit_score >= 0 and report.consistency >= 0
    assert report.matchups and report.matchups.field_shares
    assert report.card_scores
    assert report.matchups.recommended_tech_tags
    for sec in ("Executive Summary", "Inputs & Scope", "Evidence Collected",
                "Analysis / Scorecard", "Disclosure / Limitations",
                "Recommendation / Conclusion", "Post-Execution Gate Checklist"):
        assert sec in md, sec


def _weak_deck():
    """A deliberately poor deck: too few lands, all heavy curve -> low score."""
    from tcg_deck_optimizer.models import Card, Deck
    cards = [Card(name="Mountain", cmc=0, types=("land",), tags=("basic",))] * 14
    cards += [Card(name=f"B{j}", cmc=6, power=6, toughness=6) for j in range(46)]
    return Deck(name="weak", cards=cards, archetype="control")


def test_verdict_coverage():
    verdicts = set()
    # Strong Deck: aggro vs a ramp+control field where aggro is favoured.
    deck = _aggro_deck()
    fav = MetaField(decks=(MetaDeck(name="Ramp", archetype="ramp", share=0.5),
                            MetaDeck(name="Control", archetype="control", share=0.5)))
    _, _, v1 = analyze_deck(deck, field=fav, hand_lands=3)
    verdicts.add(v1)
    # Conditional: aggro vs a balanced midrange-heavy field.
    bal = MetaField(decks=(MetaDeck(name="M", archetype="midrange", share=0.6),
                            MetaDeck(name="A", archetype="aggro", share=0.4)))
    _, _, v2 = analyze_deck(deck, field=bal, hand_lands=3)
    verdicts.add(v2)
    # Inconsistent Build / Inconclusive: a deliberately weak deck.
    weak = _weak_deck()
    _, _, v3 = analyze_deck(weak, field=example_field(), hand_lands=1)
    verdicts.add(v3)
    assert len(verdicts) >= 2, verdicts
    assert all(v in VERDICTS for v in verdicts)


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            run(n, f)
    print("test_scenarios_e2e: all passed")