# test-scenarios.md - Skill 196: tcg-ccg-deck-building-optimization

Seven concrete end-to-end scenarios. Each lists inputs, expected steps, and
applicable quality gates. Runnable counterparts live in
`tests/test_scenarios_e2e.py` and `tools/run_test_scenarios.py`; both exercise
the real `tcg_deck_optimizer` engine offline (no network, no model download).

---

## Scenario 1: Standard analysis (object in scope)
- **Input:** a typical Trading-Card Game Deck Building & Metagame Analysis case with complete inputs (card pool + field).
- **Expected:** sub-gather-requirements -> sub-evidence-collector -> sub-core-analysis -> sub-knowledge-updater -> sub-advisor -> quality gate.
- **Engine:** `deck_builder.build` (archetype=aggro) then `analyzer.analyze_deck` vs the sample field.
- **Gates:** U1-U6 + G1, G2, G3, G4.
- **Verdict target:** Strong Deck or Conditional (meta-call).

## Scenario 2: Minimal-input analysis (defaults)
- **Input:** terse request with no field, no archetype hint.
- **Expected:** defaults applied with explicit assumption statement; degradation flagged (no metagame field -> Level >= 1); never fabricate missing values.
- **Engine:** `build(field=None)` + `analyze_deck(field=None)`.
- **Gates:** U2, G1-G4, degradation levels.

## Scenario 3: Comparison scenario
- **Input:** compare two decks/cases (aggro vs control) within the domain.
- **Expected:** side-by-side scorecard (curve_fit + consistency) + evidence-based winner; sub-core-analysis applied to both; distinct archetypes preserved.
- **Engine:** `build` both pools, `analyze_deck` both, compare composite scores.
- **Gates:** U3 (evidence hierarchy), U6, G1, G2, G3.

## Scenario 4: Risk / feasibility or conflict scenario
- **Input:** assess risk of a control deck against a hostile aggro-dominant field.
- **Expected:** multi-scenario (best/base/worst) risk output; bad matchups surfaced; disclosure present.
- **Engine:** `analyze_deck(control, hostile_field)`.
- **Gates:** U2 (disclosure), G1, G2, G3, G4.

## Scenario 5: Degraded-mode scenario
- **Input:** primary sources unreachable OR a required input variable missing (empty field + no evidence).
- **Expected:** fallback chain + LIMITATION notice (degradation Level >= 1); no fabricated values; verdict from the closed set.
- **Engine:** `analyze_deck(field=MetaField(decks=()), evidence=None)`.
- **Gates:** U2, graceful-degradation levels, G1-G4.

## Scenario 6: Gate coverage (G1-G4 + U1-U6 exercised)
- **Input:** a built aggro deck vs the sample field.
- **Expected:** all four domain gates produce output (curve+consistency, matchups, card eval, sideboard tech) and all universal template sections appear in the report.
- **Gates:** U1-U6, G1, G2, G3, G4.

## Scenario 7: Verdict coverage
- **Input:** multiple deck/field combinations spanning strong, conditional, and broken cases.
- **Expected:** >=2 distinct verdicts from the closed set `{Strong Deck, Conditional (meta-call), Inconsistent Build, Inconclusive}`.
- **Engine:** aggro vs favourable field (Strong), aggro vs balanced field (Conditional), deliberately weak deck (Inconsistent/Inconclusive).

### Gate coverage matrix

| Gate | S1 | S2 | S3 | S4 | S5 | S6 | S7 |
|------|----|----|----|----|----|----|----|
| G1 | ok | ok | ok | ok | ok | ok | ok |
| G2 | ok | -  | ok | ok | -  | ok | ok |
| G3 | ok | ok | ok | ok | ok | ok | ok |
| G4 | ok | -  | ok | ok | -  | ok | -  |
| U1-U6 | ok | ok | ok | ok | ok | ok | ok |

### Verdict coverage
Strong Deck, Conditional (meta-call), Inconsistent Build, Inconclusive.