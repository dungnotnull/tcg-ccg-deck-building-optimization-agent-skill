# tcg-ccg-deck-building-optimization

**TCG/CCG Deck Building Optimization**

[![Claude Skill](https://img.shields.io/badge/Claude-Skill-blue)](https://claude.ai/claude-code)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Status: Production](https://img.shields.io/badge/status-production--ready-success)](#)
[![Version](https://img.shields.io/badge/version-2.0.0-blue)](#)

A professional-grade, bulletproof Claude Code harness for **Trading-Card Game Deck Building &
Metagame Analysis**. It gathers authoritative real-time data, applies recognized
domain methods (hypergeometric consistency, vanilla/synergy card evaluation,
matchup modelling, mulligan EV, greedy+local-search deckbuilding), integrates
academic research, and delivers evidence-backed, risk-disclosed outputs - backed
by a self-contained, fully-tested Python engine.

## What's New in v2.0.0

**Production-Grade Architectural Enhancements:**
- ✅ Modular directory structure (/config, /references, /assets)
- ✅ Enhanced SKILL.md with comprehensive documentation
- ✅ Type-safe configuration management system
- ✅ Hooks system for lifecycle management
- ✅ Comprehensive tool definitions and schemas
- ✅ System architecture documentation
- ✅ Skill registry with complete metadata
- ✅ JSON validation schemas for all data structures
- ✅ Real-world agent best practices applied

## Features
- Real-time data aggregation from authoritative TCG/CCG sources (meta trackers, tournament decklists, card DBs).
- Systematic domain analysis: archetype classification, mana-curve fit, hypergeometric draw/land-drop math, card evaluation, matchup matrix + expected field win-rate, mulligan EV.
- Deterministic, auditable deck builder (greedy fill + local-search swap) with construction constraints (deck size, max copies, land budget, banned list).
- Academic research integration with an auto-updating knowledge base (`SECOND-KNOWLEDGE-BRAIN.md`).
- Risk/limitation-disclosed outputs with Best/Base/Worst scenario coverage.
- Self-improving knowledge pipeline (ArXiv + Semantic Scholar + RSS; weekly + daily cron).
- Graceful degradation with explicit limitation banners (Levels 0-4).
- 10 quality gates (U1-U6 universal + G1-G4 domain) with auto-fix + enforcement.
- Full offline test suite (unit + end-to-end scenarios) - no network or model download required.
- Production-grade configuration management with environment variable support.
- Comprehensive JSON schemas for validation.
- Hooks system for lifecycle management and event emission.

## Repository layout

```
tcg-ccg-deck-building-optimization/
+- CLAUDE.md                       # skill identity + harness map
+- PROJECT-detail.md               # full technical specification
+- PROJECT-DEVELOPMENT-PHASE-TRACKING.md
+- README.md
+- SECOND-KNOWLEDGE-BRAIN.md       # living knowledge base
+- LICENSE  requirements.txt  pyproject.toml  progression.json
+- config/                         # configuration management (NEW)
|   +- __init__.py                # configuration loader
|   +- models.py                  # dataclass models
|   +- default.json               # default configuration
|   +- schema.json                # configuration schema
+- references/                     # reference documentation (NEW)
|   +- prompt_templates.md        # prompt templates reference
|   +- hooks_and_tools.md         # hooks & tools reference
|   +- SKILL-REGISTRY.md          # skill registry documentation
+- assets/                         # static resources (NEW)
|   +- diagrams/                  # architecture diagrams
|   +- schemas/                   # JSON validation schemas
|   |   +- registration.json
|   |   +- requirements-output.json
|   |   +- evidence-output.json
|   |   +- analysis-output.json
|   |   +- knowledge-output.json
|   |   +- advisor-output.json
|   +- SYSTEM_ARCHITECTURE.md     # comprehensive architecture docs
+- skills/                         # Claude Code skill files
|   +- SKILL.md                   # main skill entry point (NEW FORMAT)
|   +- registry.json              # skill registration (NEW)
|   +- main.md                    # legacy main (deprecated)
|   +- sub-*.md                   # sub-skills (5)
+- tools/                          # CLI launchers + validators + test runner
|   +- deck_cli.py                # -> tcg_deck_optimizer CLI
|   +- knowledge_updater.py       # -> Crawler (ArXiv/S2/RSS)
|   +- validate_project.py        # 8-File Contract + engine validation
|   +- run_test_scenarios.py      # end-to-end scenario orchestrator
|   +- test_knowledge_updater.py
+- tcg_deck_optimizer/             # the production engine package
|   +- hypergeometric.py  mana_curve.py  card_eval.py  archetype.py
|   +- matchup.py  mulligan.py  deck_builder.py  analyzer.py  report.py
|   +- knowledge_base.py  crawler.py  cli.py  config.py  models.py  ...
+- tests/                          # unit + e2e tests (pytest + standalone)
```

## Installation

```bash
pip install -r requirements.txt
# or, for a local editable install:
pip install -e .
```

The core analysis/builder runs on pure Python (no third-party dependency required).
`requests` / `feedparser` / `python-dateutil` are only needed by the knowledge
crawl pipeline.

## Usage

### As a Claude Code skill
```bash
/tcg-ccg-deck-building-optimization [your query]
```

### As a CLI (the engine)

```bash
# Analyze a deck JSON and print the full evidence-backed report
python tools/deck_cli.py analyze deck.json --field meta.json --lang en

# Build an optimized deck from a card-pool JSON
python tools/deck_cli.py build pool.json --archetype aggro --land-budget 22 --field meta.json

# Land-drop + mulligan math for a deck
python tools/deck_cli.py consistency deck.json

# Self-contained demo (red aggro vs a sample field)
python tools/deck_cli.py demo --archetype aggro

# Query the knowledge base
python tools/deck_cli.py kb --keywords "metagame matchup" --top 5

# Run the knowledge crawl pipeline (network)
python tools/knowledge_updater.py --dry-run
```

### Deck / pool / field JSON schema
```json
{
  "name": "Red Aggro",
  "archetype": "aggro",
  "cards": [
    {"name": "Lightning Bolt", "cmc": 1, "power": 0, "toughness": 0,
     "types": ["instant"], "tags": ["removal", "burn"], "text": "3 damage"}
  ],
  "sideboard": []
}
```
Field JSON: `{"decks": [{"name": "Red", "archetype": "aggro", "share": 0.4}, ...]}`.

## Architecture
Harness flow (skills/SKILL.md): requirements -> evidence -> core analysis ->
knowledge -> synthesis -> quality gate. The core-analysis step delegates the
numerics to the `tcg_deck_optimizer` package; sub-advisor renders the final
report through `report.render`.

For comprehensive architecture documentation, see `assets/SYSTEM_ARCHITECTURE.md`.

## Configuration

Configuration is managed through the `/config` directory with type-safe models:

- **Environment Variables:** Set via environment (TCG_LANG, TCG_LOG_LEVEL, etc.)
- **JSON Files:** Use `config/default.json` as base, customize in `~/.tcg-optimizer/config.json`
- **Validation:** All configuration validated against JSON schemas

```bash
# Example: Set language and debug mode
export TCG_LANG=vi
export TCG_DEBUG_MODE=true
```

## Quality Gates
Universal gates U1-U6 plus domain gates G1 (curve & draw consistency), G2
(matchups mapped), G3 (card evaluation explicit), G4 (sideboard/tech present).

## Data Sources
- Official card databases & set docs (Hearthstone, MTG, Yu-Gi-Oh)
- Meta trackers (HSReplay, Untapped, MTGGoldfish, MTGA Zone)
- Tournament decklists (Magic.gg, MTG Top8)
- Card ruling/errata databases; deck-stat APIs (Scryfall, MTGJSON)
- Academic: CHI PLAY, IEEE Trans. Games, Ent. Computing, Artif. Intell.

## Testing

```bash
# Engine + 8-File Contract validation
python tools/validate_project.py

# End-to-end scenario orchestrator
python tools/run_test_scenarios.py

# Unit tests (standalone, no runner needed)
python tests/test_hypergeometric.py
python tests/test_deck_builder.py
python tests/test_scenarios_e2e.py   # ...and the rest

# Or with pytest
pytest -q
```

## Knowledge Base
`SECOND-KNOWLEDGE-BRAIN.md` is auto-updated via `tools/knowledge_updater.py`
(`tcg_deck_optimizer.crawler.Crawler`): weekly academic + daily news, SHA256
dedup, composite recency/relevance/citation scoring.

## Roadmap
- [x] Phase 0: Architecture & source map
- [x] Phase 1: Core sub-skills (production-grade)
- [x] Phase 2: Main harness + quality gates + degradation
- [x] Phase 3: Knowledge pipeline + tests + cron
- [x] Phase 4: Testing & validation
- [x] Phase 5: Integration & polish + production engine (v1.1.0)
- [x] Production Enhancements: Architectural upgrades to bulletproof standard (v2.0.0)

## License
MIT - see [LICENSE](LICENSE).

## Citation
```bibtex
@software{tcg-ccg-deck-building-optimization,
  title  = {tcg-ccg-deck-building-optimization: TCG/CCG Deck Building Optimization},
  year   = {2026},
  version= {2.0.0},
  license= {MIT}
}
```

## Why This Skill
Trading-Card Game Deck Building & Metagame Analysis practitioners face fragmented
data, inconsistent methodology, and tools that do not self-improve. This skill
unifies authoritative real-time data, recognized domain methods, and a
continuously-updated academic knowledge base into one evidence-backed,
risk-disclosed workflow - with a fully auditable Python engine behind every figure.

**Production-Grade Quality:**
- Comprehensive architecture documentation
- Type-safe configuration management
- JSON schemas for validation
- Hooks system for extensibility
- Real-world agent best practices
- No placeholder code - fully functional
- Graceful degradation with explicit levels
- Complete test coverage
