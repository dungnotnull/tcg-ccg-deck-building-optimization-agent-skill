# CLAUDE.md - Skill 196: tcg-ccg-deck-building-optimization

## Skill Identity
- **Skill Name:** `tcg-ccg-deck-building-optimization`
- **Tagline:** TCG/CCG Deck Building Optimization - Trading-Card Game Deck Building & Metagame Analysis analysis & decision-support harness.
- **Current Phase:** Phase 5 - Integration & Polish (PRODUCTION READY v1.1.0)
- **Folder:** `D:\972026\196-tcg-ccg-deck-building-optimization\`

---

## Problem This Skill Solves

This skill provides a structured, evidence-backed analytical workflow for
**Trading-Card Game Deck Building & Metagame Analysis**. It gathers authoritative
real-time and reference data, applies recognized domain methods (hypergeometric
consistency, vanilla/synergy card evaluation, matchup modelling, mulligan EV,
greedy+local-search deckbuilding), cross-references academic research, and
delivers actionable outputs that are fully evidenced, risk/limitation-disclosed,
and traceable to authoritative sources - continuously self-improving through an
automated knowledge crawl pipeline. The numerics are delegated to a fully
auditable, pure-Python engine (`tcg_deck_optimizer/`).

---

## Harness Flow Summary

```
/tcg-ccg-deck-building-optimization invoked
|
+- Step 1: sub-gather-requirements   -> clarify object/scope/timeframe/inputs/audience/language.
+- Step 2: sub-evidence-collector     -> fetch current pool/format/ban list, meta trackers, decklists, recent news.
+- Step 3: sub-core-analysis         -> archetype, curve, consistency, card eval, matchups, sideboard, mulligan (tcg_deck_optimizer).
+- Step 4: sub-knowledge-updater     -> query SECOND-KNOWLEDGE-BRAIN.md; tier labels; flag crawl gaps.
+- Step 5: sub-advisor               -> synthesize risk-disclosed conclusion + evidence chain + remediation.
`-- Step 6: main (quality gate)       -> verify U1-U6 + G1-G4; auto-fix; deliver report.
```

---

## Sub-Skills

| `skills/sub-gather-requirements.md` | Clarify the object of analysis, constraints, timeframe, available inputs, target audience, and language. |
| `skills/sub-evidence-collector.md` | Fetch authoritative real-time and reference data: card pool, format/ban docs, meta trackers, tournament decklists, recent developments. |
| `skills/sub-core-analysis.md` | Analyze and propose optimal decks: archetype, mana curve, consistency (hypergeometric), card eval, matchups, sideboard tech, mulligan. |
| `skills/sub-knowledge-updater.md` | Query SECOND-KNOWLEDGE-BRAIN.md for academic/professional evidence; surface citations with tier labels; flag gaps. |
| `skills/sub-advisor.md` | Synthesize all prior analysis into a risk-disclosed conclusion with a full evidence chain and recommended actions. |

---

## Tools Required

- **WebSearch** / **WebFetch** - live domain news, decklists, standards updates.
- **Read / Write** - read SECOND-KNOWLEDGE-BRAIN.md; append knowledge entries.
- **Bash** - run the engine and the crawl pipeline:
  - `python tools/deck_cli.py <command>` (or `python -m tcg_deck_optimizer <command>`)
  - `python tools/knowledge_updater.py [--dry-run] [--news-only]`
  - `python tools/validate_project.py`
  - `python tools/run_test_scenarios.py`
- **Skill** - invoke sub-skills sequentially through the harness.

---

## Knowledge Sources

### Domain Authoritative Sources
- Official card databases & set docs (Hearthstone, MTG, Yu-Gi-Oh).
- Meta trackers (HSReplay, Untapped, MTGGoldfish, MTGA Zone).
- Tournament decklists (Magic.gg, MTG Top8).
- Card ruling/errata databases; deck-stat APIs (Scryfall, MTGJSON).
- Reddit/forum deck primers.

### Academic & Research Sources
- Proceedings of CHI PLAY (ACM)
- IEEE Transactions on Games
- Entertainment Computing - Elsevier
- Artificial Intelligence (Elsevier)
- Computers in Human Behavior - Elsevier
- Simulation & Gaming - SAGE

### Academic Crawl Targets
- ArXiv categories `cs.AI` / `cs.GT` (enabled in `CrawlConfig.arxiv_categories`).
- Semantic Scholar keyword clusters (see `config.DEFAULT_KEYWORDS`).
- RSS feeds (configure in `CrawlConfig.rss_feeds`).

---

## Supporting Python Tools

| File | Purpose |
|------|---------|
| `tcg_deck_optimizer/` | Production engine: hypergeometric, mana_curve, card_eval, archetype, matchup, mulligan, deck_builder, analyzer, report, knowledge_base, crawler, cli. |
| `tools/deck_cli.py` | CLI launcher -> `tcg_deck_optimizer.cli` (analyze / build / consistency / crawl / kb / demo). |
| `tools/knowledge_updater.py` | Crawl pipeline launcher -> `tcg_deck_optimizer.crawler.Crawler`. |
| `tools/validate_project.py` | 8-File Contract + engine validation (offline). |
| `tools/run_test_scenarios.py` | End-to-end scenario orchestrator (build + analyze + gates). |
| `tools/test_knowledge_updater.py` | Crawl-pipeline unit tests (offline). |

---

## Automated Knowledge Update Schedule

```cron
# Weekly academic update (Mondays 8:00 AM)
0 8 * * 1 python D:/972026/196-tcg-ccg-deck-building-optimization/tools/knowledge_updater.py >> logs/knowledge_update.log 2>&1

# Daily news update (Daily 7:00 AM)
0 7 * * * python D:/972026/196-tcg-ccg-deck-building-optimization/tools/knowledge_updater.py --news-only >> logs/knowledge_news.log 2>&1
```

Manual: `python tools/knowledge_updater.py --dry-run` | `--keywords "..."` | `--news-only`

---

## Active Development Tasks

- [x] Phase 0: Architecture & source map (CLAUDE.md, PROJECT-detail.md, PDPT.md)
- [x] Phase 1: Core sub-skills (production-grade)
- [x] Phase 2: Main harness + quality gates + degradation
- [x] Phase 3: Knowledge pipeline + tests + cron
- [x] Phase 4: Testing & validation (unit + e2e scenarios)
- [x] Phase 5: Integration & polish + production engine (PRODUCTION READY v1.1.0)

---

## References

- `PROJECT-detail.md` - full technical specification
- `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` - build roadmap
- `SECOND-KNOWLEDGE-BRAIN.md` - self-improving knowledge base
- `D:\972026\SKILL-STANDARD.md` - library-wide standard