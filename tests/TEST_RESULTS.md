# TEST_RESULTS.md - Skill 196: tcg-ccg-deck-building-optimization

## Validation Summary

| Suite | Checks | Passed | Result |
|-------|--------|--------|--------|
| 8-File Contract + engine (`tools/validate_project.py`) | 103 structural + import + math + CLI checks | 103 | PASS |
| Knowledge updater unit tests (`tools/test_knowledge_updater.py`) | hash, score, format, dry-run | 4 | PASS |
| Engine unit tests (`tests/test_*.py`) | hypergeometric, mana_curve, card_eval, matchup, mulligan, deck_builder, knowledge_base, crawler | all | PASS |
| End-to-end scenario orchestrator (`tools/run_test_scenarios.py`) | 7 scenarios + structural | 7/7 | PASS |
| E2E scenario tests (`tests/test_scenarios_e2e.py`) | 7 scenarios | 7 | PASS |

**Overall: PRODUCTION READY v1.1.0 - all validators pass.**

All tests run fully offline (no network, no model download, no training).

## How to reproduce

```bash
python tools/validate_project.py        # 8-File Contract + engine
python tools/test_knowledge_updater.py  # crawl-pipeline unit tests
python tests/test_hypergeometric.py     # ...each unit test file
python tests/test_scenarios_e2e.py      # end-to-end scenarios
python tools/run_test_scenarios.py      # full orchestrator
pytest -q                              # or run everything under pytest
```

## Test scenario coverage

`tests/test-scenarios.md` defines 7 end-to-end scenarios covering:
- a standard/object analysis case,
- a minimal-input / default case (degradation flagged),
- a comparison case (aggro vs control),
- a risk/feasibility / conflict case (control vs hostile aggro field),
- a degraded-mode case (missing field/evidence) with a LIMITATION notice,
- a gate-coverage case (G1-G4 + U1-U6 exercised),
- a verdict-coverage case (>=2 distinct verdicts).

All universal gates U1-U6 and all domain gates (G1, G2, G3, G4) are exercised
across the scenarios. All verdict categories (Strong Deck, Conditional
(meta-call), Inconsistent Build, Inconclusive) are covered.