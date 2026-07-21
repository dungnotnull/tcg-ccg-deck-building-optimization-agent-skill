# PROJECT-detail.md - Skill 196: tcg-ccg-deck-building-optimization

## Executive Summary

`tcg-ccg-deck-building-optimization` is a professional-grade harness for Claude Code targeting the
**Trading-Card Game Deck Building & Metagame Analysis** domain. It transforms Claude into a domain-expert that delivers
structured, evidence-backed outputs by combining real-time data aggregation,
recognized domain methods, and academic research into a single orchestrated
workflow ending in a risk/limitation-disclosed recommendation. A fully-tested,
pure-Python engine (`tcg_deck_optimizer/`) implements every domain method so
every figure in a report is auditable and reproducible offline.

---

## Problem Statement

Practitioners in this domain face three structural gaps:
1. **Data fragmentation**: authoritative data scattered across meta trackers, tournament sites, card DBs.
2. **Methodology gaps**: most advice lacks systematic, evidence-graded methods (hypergeometric consistency, vanilla/synergy card eval, matchup modelling).
3. **No self-improvement**: static tools don't learn from new research or results.

This skill addresses all three via real-time aggregation, professional
frameworks (implemented in `tcg_deck_optimizer`), and a continuously-updated
knowledge crawl pipeline.

---

## Target Users & Use Cases

| User | Trigger Example | Skill Response |
|------|----------------|----------------|
| Practitioner | "Analyze Trading-Card Game Deck Building & Metagame Analysis case X" | Full evidenced report |
| Researcher | "What methods apply to Y?" | Method-grounded guidance with citations |
| Decision-maker | "Assess risk/feasibility of Z" | Risk-disclosed assessment with scenarios |
| Learner | "Explain method M in this domain" | Educational framing with evidence |

---

## Harness Architecture

```
USER INPUT
    |
    v
[main.md - tcg-ccg-deck-building-optimization]
    |
    +--> sub-gather-requirements.md  -> structured requirements contract
    +--> sub-evidence-collector.md  -> evidence bundle (pool/ban/meta/decks/news)
    +--> sub-core-analysis.md       -> archetype, curve, consistency, card eval, matchups, SB, mulligan
    |                                  (delegates numerics to tcg_deck_optimizer)
    +--> sub-knowledge-updater.md   -> academic citations + tier labels + gap flags
    +--> sub-advisor.md             -> verdict + scenarios + risks + evidence chain + remediation
    `--> [QUALITY GATE - main.md]
            v Claims cited to sources
            v Disclosure included before recommendation
            v Evidence hierarchy respected (Tier 1-4)
            v Output formatted per template (U1-U6 + G1-G4)
```

---

## Full Sub-Skill Catalog

### 1. `sub-gather-requirements.md`
- **Purpose:** Clarify object, scope, timeframe, available inputs, target audience, language, constraints before any data fetching.
- **Role:** intake specialist.
- **Inputs:** Raw user message + any provided materials.
- **Outputs:** `{object, scope, timeframe, available_inputs, target_audience, language, analysis_type, constraints}`.
- **Tools:** Conversation only.
- **Quality Gate:** At least one object of analysis confirmed.

### 2. `sub-evidence-collector.md`
- **Purpose:** Fetch authoritative current/reference data (card pool, format/ban docs, meta trackers, tournament decklists, recent developments).
- **Role:** Data librarian.
- **Inputs:** Requirements contract.
- **Outputs:** Evidence bundle `{current_data, authoritative_docs, recent_news, reference_benchmarks}` with source + date + tier per item.
- **Tools:** WebSearch, WebFetch, Read (SECOND-KNOWLEDGE-BRAIN.md).
- **Quality Gate:** Current data + 1 authoritative doc, or limitation flag.

### 3. `sub-core-analysis.md`
- **Purpose:** Analyze and propose optimal decks balancing synergy, consistency, and metagame matchups.
- **Role:** TCG/CCG deckbuilding & metagame analyst.
- **Inputs:** Game, format, card pool, meta data, target, constraints.
- **Outputs:** Archetype + curve/consistency + card eval + matchups + sideboard + mulligan + scenarios.
- **Tools:** `tcg_deck_optimizer` (`archetype`, `mana_curve`, `hypergeometric`, `card_eval`, `matchup`, `deck_builder`, `mulligan`), Read, WebFetch.
- **Quality Gate:** Mana curve & draw consistency computed (hypergeometric); matchups mapped; card evaluation explicit (vanilla/synergy).

### 4. `sub-knowledge-updater.md`
- **Purpose:** Query SECOND-KNOWLEDGE-BRAIN.md for academic/professional evidence; surface citations with tier labels; flag crawl gaps.
- **Role:** Research librarian.
- **Inputs:** Topic keywords from the current analysis.
- **Outputs:** 3-5 citations with Tier labels + flagged gaps + coverage rating.
- **Tools:** Read (SECOND-KNOWLEDGE-BRAIN.md), `knowledge_base`, WebSearch (gap-fill, max 2).
- **Quality Gate:** At least 1 academic/authoritative source surfaced; coverage rating provided.

### 5. `sub-advisor.md`
- **Purpose:** Synthesize all prior analysis into a risk-disclosed conclusion with a full evidence chain and recommended actions.
- **Role:** Senior advisor.
- **Inputs:** Core-analysis scorecard + evidence bundle + knowledge-base evidence.
- **Outputs:** Verdict (one of the closed set) + scenarios + key risks + evidence chain + remediation + disclosure.
- **Tools:** Reasoning/synthesis, `report.classify_verdict`/`render`, optional sub-knowledge-updater.
- **Quality Gate:** Conclusion is exactly one of: Strong Deck / Conditional (meta-call) / Inconsistent Build / Inconclusive; disclosure appears before the conclusion.

---

## Engine: `tcg_deck_optimizer`

| Module | Responsibility |
|--------|---------------|
| `config` | Central config: keywords, scoring weights, reference curves, vanilla baselines, matchup priors. |
| `models` | `Card`, `Deck`, `MetaDeck`, `MetaField`, `MulliganConfig` data models with validation. |
| `hypergeometric` | PMF/CDF, P(at least one), land-drop probabilities, consistency score, draw curves. |
| `mana_curve` | Curve fractions, fit score vs archetype reference, dead-draw risk, `CurveReport`. |
| `card_eval` | Vanilla test, synergy value, meta value, composite `CardScore`, card ranking. |
| `archetype` | Deck profiling + classification (aggro/midrange/control/combo/ramp). |
| `matchup` | `MatchupModel` (Bayesian priors), expected field win-rate, `recommend_sideboard`. |
| `mulligan` | Keep-value model, mulligan EV, keep/mulligan `decide`, opening-hand distribution. |
| `deck_builder` | Greedy fill + local-search swap under `BuildConstraints`; `BuildResult`. |
| `analyzer` | `analyze_deck`: wires every module into one `AnalysisReport` + verdict + markdown. |
| `report` | Verdict classification + Markdown rendering (the main template). |
| `knowledge_base` | SECOND-KNOWLEDGE-BRAIN.md parser/append + ranking + coverage. |
| `crawler` | `Crawler`: ArXiv + Semantic Scholar + RSS, retry/back-off, scoring, dedup, append. |
| `cli` / `__main__` | `analyze` / `build` / `consistency` / `crawl` / `kb` / `demo`. |

---

## Skill File Format Specification

```markdown
---
name: {skill-name}
description: {one-line summary}
---
## Role & Persona
## Workflow (Harness Flow)
## Sub-skills Available   (main.md only)
## Tools
## Output Format
## Quality Gates
```

---

## E2E Execution Flow

```
1. User invokes /tcg-ccg-deck-building-optimization [query]
2. main.md -> sub-gather-requirements -> structured requirements
3. sub-evidence-collector -> data bundle
4. core analysis (sub-core-analysis) -> archetype, curve, consistency, card eval, matchups, sideboard, mulligan
5. sub-knowledge-updater -> academic evidence entries
6. sub-advisor/synthesizer -> final draft (report.render)
7. main.md Quality Gate -> verify U1-U6 + G1-G4; auto-fix; deliver
```

**Error handling:** primary sources fail -> fallback chain -> knowledge base ->
explicit limitation flag (degradation Levels 0-4); never silently proceed with stale data.

---

## SECOND-KNOWLEDGE-BRAIN Integration

- **Sources crawled:** ArXiv (cs.AI/cs.GT), Semantic Scholar keyword clusters, RSS.
- **Crawl config:** `CrawlConfig` in `tcg_deck_optimizer/config.py`.
- **Dedup:** SHA256 of DOI/URL (`knowledge_base._sha`).
- **Scoring:** composite 0-10 = recency(0.4) + keyword_relevance(0.4) + citation_count(0.2).
- **Append:** under Section 7 with date stamp + relevance score + tier.

---

## Quality Gates Definition

Universal gates U1-U6 (see library SKILL-STANDARD.md) plus the domain gates
defined in `skills/main.md`: G1 (curve & draw consistency), G2 (matchups
mapped), G3 (card evaluation explicit), G4 (sideboard/tech present).

---

## Test Scenarios

See `tests/test-scenarios.md` for 5+ concrete scenario tests; runnable
counterparts live in `tests/test_scenarios_e2e.py` and
`tools/run_test_scenarios.py`.

---

## Key Design Decisions

1. Domain sub-skills kept separate (distinct methods/data).
2. Authoritative domain sources as primary; global fallback secondary.
3. Disclosure enforced at the quality-gate level, not optional (U2 ordering).
4. SECOND-KNOWLEDGE-BRAIN as living memory updated by crawl pipeline.
5. Graceful degradation to knowledge base with explicit limitation flags (Levels 0-4).
6. All numerics in a pure-Python engine so reports are auditable and reproducible offline.
7. Deck builder is deterministic (greedy + local search) - fast and auditable; metaheuristics plug in behind the same `BuildConstraints` interface.

---

## Idea (Vietnamese)

> Tao skill phan tich va de xuat bo bai (Deck Building) toi uu cho cac game the bai (TCG/CCG), viec danh gia va dua de xuat phai dua tren cac phuong phap danh gia uy tin tren the gioi va dua ra cac de xuat, giai phap cai tien, khong ngung di crawl data tu cac giai dau lon, ty le thang cua cac la bai hoac document uy tin lien quan de cap nhat kien thuc cho skill ngay cang tot hon, xu huong hon.