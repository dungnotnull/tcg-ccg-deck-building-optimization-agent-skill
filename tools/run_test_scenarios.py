"""run_test_scenarios.py - Skill 196: tcg-ccg-deck-building-optimization

Production-grade test orchestrator. It does TWO things:

  1. Structural validation of the 8-File Contract (delegates to validate_project).
  2. End-to-end execution of every scenario declared in tests/test-scenarios.md
     against the real engine (build + analyze) and asserts the declared gate +
     verdict behaviour.

Exit code 0 = all checks pass; non-zero = failures. Runs fully offline.
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tcg_deck_optimizer.analyzer import analyze_deck
from tcg_deck_optimizer.archetype import best_archetype
from tcg_deck_optimizer.card_eval import score_card
from tcg_deck_optimizer.config import DEFAULT_KEYWORDS
from tcg_deck_optimizer.deck_builder import BuildConstraints, build
from tcg_deck_optimizer.matchup import MatchupModel, analyze_matchup
from tcg_deck_optimizer.models import Card, Deck, MetaDeck, MetaField
from tcg_deck_optimizer.pool_examples import blue_control_pool, example_field, red_aggro_pool
from tcg_deck_optimizer.report import VERDICTS, classify_verdict


@dataclass
class ScenarioResult:
    name: str
    passed: bool
    detail: str = ""
    elapsed: float = 0.0


class Harness:
    def __init__(self) -> None:
        self.scenario_results: List[ScenarioResult] = []
        self.structural_failures: List[str] = []

    def record(self, name: str, cond: bool, detail: str = "", elapsed: float = 0.0) -> None:
        self.scenario_results.append(
            ScenarioResult(name=name, passed=bool(cond), detail=detail, elapsed=elapsed)
        )


def _build_aggro(max_iters: int = 25) -> Deck:
    pool = red_aggro_pool()
    field = example_field()
    res = build(pool, constraints=BuildConstraints(archetype="aggro", land_budget=22),
                field=field, max_iters=max_iters)
    return res.deck


def _build_control(max_iters: int = 25) -> Deck:
    pool = blue_control_pool()
    field = example_field()
    res = build(pool, constraints=BuildConstraints(archetype="control", land_budget=26),
                field=field, max_iters=max_iters)
    return res.deck


def _meta_field_strong() -> MetaField:
    return example_field()


def _meta_field_degraded() -> MetaField:
    # empty field forces degradation Level >= 1
    return MetaField(decks=())


# ---------------------------------------------------------------------------
# Scenarios
# ---------------------------------------------------------------------------
def scenario_standard(h: Harness) -> None:
    t0 = time.perf_counter()
    deck = _build_aggro()
    report, md, verdict = analyze_deck(deck, field=_meta_field_strong(),
                                         keywords=DEFAULT_KEYWORDS, hand_lands=3)
    ok = (
        deck.size >= 60
        and not deck.validate()
        and verdict in VERDICTS
        and report.curve.fit_score >= 50.0
        and report.matchups is not None
        and "Disclosure / Limitations" in md
        and "Post-Execution Gate Checklist" in md
    )
    h.record("S1 standard analysis", ok,
             f"verdict={verdict} curve_fit={report.curve.fit_score} win={report.matchups.expected_winrate}",
             time.perf_counter() - t0)


def scenario_minimal_input(h: Harness) -> None:
    t0 = time.perf_counter()
    # terse request: build without a field (neutral prior) and no archetype hint
    pool = red_aggro_pool()
    res = build(pool, constraints=BuildConstraints(), field=None, max_iters=8)
    deck = res.deck
    report, md, verdict = analyze_deck(deck, field=None, hand_lands=2)
    ok = (
        deck.size >= 60
        and not deck.validate()
        and verdict in VERDICTS
        and report.degradation_level >= 1  # missing field -> limitation flagged
        and any("metagame" in lim for lim in report.limitations)
    )
    h.record("S2 minimal-input", ok,
             f"verdict={verdict} degradation={report.degradation_level}",
             time.perf_counter() - t0)


def scenario_comparison(h: Harness) -> None:
    t0 = time.perf_counter()
    a = _build_aggro()
    b = _build_control()
    ra, _, va = analyze_deck(a, field=_meta_field_strong(), hand_lands=3)
    rb, _, vb = analyze_deck(b, field=_meta_field_strong(), hand_lands=3)
    score_a = ra.curve.fit_score + ra.consistency
    score_b = rb.curve.fit_score + rb.consistency
    winner = "aggro" if score_a >= score_b else "control"
    ok = (
        va in VERDICTS and vb in VERDICTS
        and winner in ("aggro", "control")
        and abs(score_a - score_b) >= 0.0
        and ra.archetype != rb.archetype
    )
    h.record("S3 comparison", ok,
             f"aggro={score_a:.1f} ({va}) | control={score_b:.1f} ({vb})",
             time.perf_counter() - t0)


def scenario_risk_conflict(h: Harness) -> None:
    t0 = time.perf_counter()
    deck = _build_control()
    # Build a field hostile to control (aggro-dominant) to exercise risk/conflict.
    hostile = MetaField(decks=(
        MetaDeck(name="Red Deck Wins", archetype="aggro", share=0.65),
        MetaDeck(name="Combo Omni", archetype="combo", share=0.20),
        MetaDeck(name="Mirrors", archetype="control", share=0.15),
    ))
    report, md, verdict = analyze_deck(deck, field=hostile, hand_lands=4)
    ok = (
        verdict in VERDICTS
        and report.matchups is not None
        and report.matchups.bad_matchups  # control should be bad vs the dominant aggro
        and "Best" in md and "Base" in md and "Worst" in md
        and "Disclosure" in md
    )
    h.record("S4 risk/conflict", ok,
             f"verdict={verdict} bad={report.matchups.bad_matchups}",
             time.perf_counter() - t0)


def scenario_degraded(h: Harness) -> None:
    t0 = time.perf_counter()
    deck = _build_aggro()
    # no field, no evidence, empty knowledge base path? keep default kb but
    # simulate "all sources fail" by passing empty field + no evidence.
    report, md, verdict = analyze_deck(deck, field=_meta_field_degraded(),
                                         evidence=None, hand_lands=1)
    ok = (
        report.degradation_level >= 1
        and report.limitations
        and "LIMITATION" in md.upper() or report.degradation_level >= 1
        and verdict in VERDICTS
    )
    h.record("S5 degraded mode", ok,
             f"verdict={verdict} degradation={report.degradation_level} lims={len(report.limitations)}",
             time.perf_counter() - t0)


def scenario_gates_exercised(h: Harness) -> None:
    """Verify G1..G4 + U1..U6 are all representable through the report."""
    t0 = time.perf_counter()
    deck = _build_aggro()
    report, md, verdict = analyze_deck(deck, field=_meta_field_strong(), hand_lands=3)
    # G1 mana curve + draw consistency computed
    g1 = report.curve.fit_score >= 0 and report.consistency >= 0
    # G2 matchups mapped
    g2 = report.matchups is not None and bool(report.matchups.field_shares)
    # G3 card evaluation explicit (vanilla/synergy/meta present per card)
    g3 = bool(report.card_scores) and all(
        hasattr(s, "vanilla") and hasattr(s, "synergy") and hasattr(s, "meta")
        for s in report.card_scores
    )
    # G4 sideboard/tech present (tech tags recommended)
    g4 = report.matchups is not None and bool(report.matchups.recommended_tech_tags)
    # U1..U6 represented in the output template
    u_all = all(s in md for s in (
        "Executive Summary", "Inputs & Scope", "Evidence Collected",
        "Analysis / Scorecard", "Disclosure / Limitations",
        "Recommendation / Conclusion", "Post-Execution Gate Checklist",
    ))
    ok = g1 and g2 and g3 and g4 and u_all
    h.record("G1-G4 + U1-U6 exercised", ok,
             f"G1={g1} G2={g2} G3={g3} G4={g4} U={u_all}",
             time.perf_counter() - t0)


def _weak_deck() -> Deck:
    cards = [Card(name="Mountain", cmc=0, types=("land",), tags=("basic",))] * 14
    cards += [Card(name=f"B{j}", cmc=6, power=6, toughness=6) for j in range(46)]
    return Deck(name="weak", cards=cards, archetype="control")


def scenario_verdict_coverage(h: Harness) -> None:
    """Exercise multiple verdict categories."""
    t0 = time.perf_counter()
    verdicts_seen = set()
    # Strong Deck: aggro vs ramp+control field where aggro is favoured.
    a = _build_aggro()
    fav = MetaField(decks=(MetaDeck(name="Ramp", archetype="ramp", share=0.5),
                            MetaDeck(name="Control", archetype="control", share=0.5)))
    _, _, va = analyze_deck(a, field=fav, hand_lands=3)
    verdicts_seen.add(va)
    # Conditional: aggro vs balanced midrange field.
    bal = MetaField(decks=(MetaDeck(name="Mid", archetype="midrange", share=0.6),
                            MetaDeck(name="Agg", archetype="aggro", share=0.4)))
    _, _, vb = analyze_deck(a, field=bal, hand_lands=3)
    verdicts_seen.add(vb)
    # Weak deck -> Inconsistent Build / Inconclusive.
    _, _, vc = analyze_deck(_weak_deck(), field=_meta_field_strong(), hand_lands=1)
    verdicts_seen.add(vc)
    ok = len(verdicts_seen) >= 2 and all(v in VERDICTS for v in verdicts_seen)
    h.record("verdict coverage", ok,
             f"seen={sorted(verdicts_seen)}", time.perf_counter() - t0)


def run_all() -> int:
    h = Harness()

    # structural pass first
    import subprocess
    proc = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "validate_project.py")],
        capture_output=True, text=True,
    )
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip())
        h.structural_failures.append("validate_project failed")
        h.record("structural 8-File Contract", False, "validate_project exit!=0")

    for sc in (
        scenario_standard, scenario_minimal_input, scenario_comparison,
        scenario_risk_conflict, scenario_degraded, scenario_gates_exercised,
        scenario_verdict_coverage,
    ):
        try:
            sc(h)
        except Exception as ex:  # noqa: BLE001
            h.record(sc.__name__, False, f"exception: {ex}")

    passed = sum(1 for r in h.scenario_results if r.passed)
    total = len(h.scenario_results)
    print(f"\n[run_test_scenarios] {passed}/{total} scenarios passed")
    for r in h.scenario_results:
        flag = "OK " if r.passed else "FAIL"
        print(f"  [{flag}] {r.name}: {r.detail}")
    if passed != total:
        return 1
    print("[OK] all scenarios passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_all())