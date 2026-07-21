# Prompt Templates Reference

This directory contains base prompt templates used by the skill for consistent, high-quality outputs.

## Template Index

| Template | Purpose | Usage Context |
|----------|---------|----------------|
| `analysis_report` | Main analysis output format | sub-core-analysis, sub-advisor |
| `evidence_collection` | Structured data gathering | sub-evidence-collector |
| `requirements_intake` | Initial requirements gathering | sub-gather-requirements |
| `knowledge_query` | Knowledge base queries | sub-knowledge-updater |
| `quality_gate_check` | Quality validation | main harness |

---

## Template: analysis_report

```markdown
# TCG/CCG Deck Building Optimization - Report
**Date:** {date} | **Analyst:** tcg-ccg-deck-building-optimization v{version} | **Language:** {language} | **Domain:** Trading-Card Game Deck Building & Metagame Analysis

## Executive Summary
{summary}

## Inputs & Scope
{inputs_scope}

## Evidence Collected
{evidence}

## Analysis / Scorecard
{analysis}

## Action / Control Plan
{action_plan}

## Academic & Research Evidence
{academic_evidence}

## Disclosure / Limitations
> {disclosure}

## Recommendation / Conclusion
{conclusion}

## Post-Execution Gate Checklist
{gate_checklist}
```

### Variables

- `{date}` - Analysis timestamp (ISO 8601)
- `{version}` - Skill version
- `{language}` - Output language (en/vi)
- `{summary}` - 2-3 sentence executive summary with verdict
- `{inputs_scope}` - Object of analysis, constraints, timeframe
- `{evidence}` - Real-time data + authoritative docs with sources
- `{analysis}` - Domain method results (curve, consistency, eval, matchups)
- `{action_plan}` - Sideboard tech, mulligan guidance, next actions
- `{academic_evidence}` - 3-5 entries from knowledge base
- `{disclosure}` - Mandatory risk/limitation disclosure
- `{conclusion}` - Verdict, scenarios, risks, evidence chain
- `{gate_checklist}` - U1-U6 + G1-G4 validation status

---

## Template: evidence_collection

```markdown
## Evidence Bundle

### Current Data
- **Card Pool:** {card_pool_source} ({date})
- **Format/Ban List:** {ban_list_source} ({date})
- **Meta Share:** {meta_source} ({date})
- **Tournament Decks:** {decklist_source} ({date})

### Authoritative Documentation
{authoritative_docs}

### Recent Developments
{recent_developments}

### Data Quality Assessment
- **Recency:** {recency_assessment}
- **Coverage:** {coverage_assessment}
- **Reliability:** {reliability_assessment}
```

### Variables

- `{card_pool_source}` - Card database source URL
- `{date}` - Data timestamp
- `{ban_list_source}` - Format/ban list source
- `{meta_source}` - Meta tracking source
- `{decklist_source}` - Tournament decklist source
- `{authoritative_docs}` - List of authoritative documents
- `{recent_developments}` - Recent news/developments
- `{recency_assessment}` - Data freshness rating
- `{coverage_assessment}` - Data completeness rating
- `{reliability_assessment}` - Source reliability rating

---

## Template: requirements_intake

```markdown
## Requirements Contract

### Object of Analysis
- **Game:** {game}
- **Format:** {format}
- **Target Deck:** {target_deck}

### Constraints
- **Deck Size:** {deck_size} cards
- **Sideboard Size:** {sideboard_size} cards
- **Max Copies:** {max_copies} per card
- **Land Budget:** {land_budget} lands
- **Banned List:** {banned_cards}

### Timeframe
- **Analysis Window:** {timeframe}
- **Meta Snapshot:** {meta_date}

### Available Inputs
- **Card Pool:** {card_pool_status}
- **Field Data:** {field_data_status}
- **Historical Performance:** {history_status}

### Target Audience
- **Skill Level:** {audience_level}
- **Use Case:** {use_case}
- **Output Preference:** {output_preference}

### Language
- **Primary:** {primary_language}
- **Secondary:** {secondary_language}
```

### Variables

- `{game}` - TCG/CCG name
- `{format}` - Format (e.g., Standard, Modern, Legacy)
- `{target_deck}` - Target deck archetype or strategy
- `{deck_size}` - Target deck size
- `{sideboard_size}` - Sideboard size
- `{max_copies}` - Maximum copies per card
- `{land_budget}` - Land/spell slot budget
- `{banned_cards}` - Banned/restricted cards
- `{timeframe}` - Analysis window
- `{meta_date}` - Meta snapshot date
- `{card_pool_status}` - Card pool availability
- `{field_data_status}` - Field data availability
- `{history_status}` - Historical data availability
- `{audience_level}` - Target audience skill level
- `{use_case}` - Analysis use case
- `{output_preference}` - Output format preference
- `{primary_language}` - Primary language
- `{secondary_language}` - Secondary language

---

## Template: knowledge_query

```markdown
## Knowledge Base Query

### Query Parameters
- **Keywords:** {keywords}
- **Tier Filter:** {tier_filter}
- **Date Range:** {date_range}
- **Max Results:** {max_results}

### Retrieved Entries
{knowledge_entries}

### Coverage Assessment
- **Total Entries:** {total_entries}
- **Relevant Entries:** {relevant_entries}
- **Coverage Rating:** {coverage_rating}
- **Gaps Identified:** {gaps}

### Quality Metrics
- **Average Relevance Score:** {avg_relevance}
- **Tier Distribution:** {tier_distribution}
- **Recency:** {recency_metrics}
```

### Variables

- `{keywords}` - Search keywords
- `{tier_filter}` - Tier filter (1-4)
- `{date_range}` - Date range for entries
- `{max_results}` - Maximum results
- `{knowledge_entries}` - Retrieved entries
- `{total_entries}` - Total entries in knowledge base
- `{relevant_entries}` - Relevant entries found
- `{coverage_rating}` - Coverage rating (0-1)
- `{gaps}` - Identified knowledge gaps
- `{avg_relevance}` - Average relevance score
- `{tier_distribution}` - Distribution by tier
- `{recency_metrics}` - Recency statistics

---

## Template: quality_gate_check

```markdown
## Quality Gate Validation

### Universal Gates (U1-U6)
| Gate | Status | Evidence | Notes |
|------|--------|----------|-------|
| U1: ≥3 sources, ≥1 academic | {u1_status} | {u1_evidence} | {u1_notes} |
| U2: Disclosure before recommendation | {u2_status} | {u2_evidence} | {u2_notes} |
| U3: Evidence hierarchy stated | {u3_status} | {u3_evidence} | {u3_notes} |
| U4: Language matches preference | {u4_status} | {u4_evidence} | {u4_notes} |
| U5: Output template complete | {u5_status} | {u5_evidence} | {u5_notes} |
| U6: Claims traceable to sources | {u6_status} | {u6_evidence} | {u6_notes} |

### Domain Gates (G1-G4)
| Gate | Status | Evidence | Notes |
|------|--------|----------|-------|
| G1: Curve & draw consistency | {g1_status} | {g1_evidence} | {g1_notes} |
| G2: Matchups mapped | {g2_status} | {g2_evidence} | {g2_notes} |
| G3: Card evaluation explicit | {g3_status} | {g3_evidence} | {g3_notes} |
| G4: Sideboard/tech present | {g4_status} | {g4_evidence} | {g4_notes} |

### Auto-Fix Attempts
{auto_fix_attempts}

### Final Validation
- **All Gates Passed:** {all_passed}
- **Limitations Flagged:** {limitations}
- **Degradation Level:** {degradation_level}
```

### Variables

- `{u1_status}` through `{g4_status}` - Pass/Fail status
- `{u1_evidence}` through `{g4_evidence}` - Evidence for gate
- `{u1_notes}` through `{g4_notes}` - Additional notes
- `{auto_fix_attempts}` - Auto-fix attempts log
- `{all_passed}` - Overall pass/fail
- `{limitations}` - Any limitations flagged
- `{degradation_level}` - Degradation level (0-4)

---

## Usage Guidelines

1. **Variable Substitution**: Always validate variables before template rendering
2. **Localization**: Ensure all user-facing text is translated according to language preference
3. **Validation**: Validate rendered output against quality gates
4. **Version Control**: Track template versions for reproducibility
5. **Testing**: Test templates with realistic data before production use
