"""Markdown report assembly for the deck-optimization harness.

The report is the final deliverable emitted by the skill. It follows the
template declared in ``skills/main.md`` and is rendered by the synthesizer
step (sub-advisor + main quality gate). Domain methods emit structured
:class:`AnalysisReport` data; this module formats them into the declared
Markdown template with mandatory disclosure, evidence chain, and the
post-execution gate checklist.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from .__about__ import __version__
from .card_eval import CardScore
from .mana_curve import CurveReport
from .matchup import MatchupReport
from .mulligan import MulliganDecision
from .models import Deck, MetaField

VERDICTS = ("Strong Deck", "Conditional (meta-call)",
            "Inconsistent Build", "Inconclusive")


@dataclass
class AnalysisReport:
    deck: Deck
    archetype: str
    curve: CurveReport
    matchups: Optional[MatchupReport]
    card_scores: List[CardScore]
    sideboard: List[str]
    consistency: float
    mulligan: Optional[MulliganDecision] = None
    evidence: List[str] = field(default_factory=list)
    knowledge_citations: List[str] = field(default_factory=list)
    knowledge_coverage: str = "Moderate"
    knowledge_gaps: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    degradation_level: int = 0
    lang: str = "en"
    field: Optional[MetaField] = None


def classify_verdict(report: AnalysisReport) -> str:
    """Map an analysis report onto one of the declared verdict categories."""
    cs = report.curve.fit_score
    cw = report.matchups.expected_winrate if report.matchups else 0.5
    avg = (sum(s.total for s in report.card_scores) / len(report.card_scores)) if report.card_scores else 0.0
    score = 0.5 * cs + 0.3 * (cw * 100.0) + 0.2 * avg
    if report.degradation_level >= 3:
        return "Inconclusive"
    if score >= 75.0:
        return "Strong Deck"
    if score >= 55.0:
        return "Conditional (meta-call)"
    if score >= 40.0:
        return "Inconsistent Build"
    return "Inconclusive"


def render(report: AnalysisReport, verdict: Optional[str] = None) -> str:
    """Render the final Markdown report."""
    verdict = verdict or classify_verdict(report)
    if verdict not in VERDICTS:
        raise ValueError(f"invalid verdict {verdict!r}; expected one of {VERDICTS}")
    lang_label = "Vietnamese" if report.lang == "vi" else "English"
    today = datetime.now().strftime("%Y-%m-%d")

    lines: List[str] = []
    lines.append("# TCG/CCG Deck Building Optimization - Report")
    lines.append("")
    lines.append(
        f"**Date:** {today} | **Analyst:** tcg-ccg-deck-building-optimization v{__version__} "
        f"| **Language:** {lang_label} | **Domain:** Trading-Card Game Deck Building & Metagame Analysis"
    )
    lines.append("")
    lines.append("## Executive Summary")
    lines.append(
        f"Deck **{report.deck.name}** ({report.archetype}) scores {report.curve.fit_score:.1f}/100 "
        f"on curve fit and an expected field win-rate of "
        f"{(report.matchups.expected_winrate if report.matchups else 0.5):.1%}. "
        f"Verdict: **{verdict}**."
    )
    lines.append("")

    lines.append("## Inputs & Scope")
    counts = report.deck.card_counts()
    lines.append(
        f"- Deck: {report.deck.name}, {report.deck.size} cards, "
        f"{report.deck.land_count} lands, archetype: {report.archetype}."
    )
    lines.append(f"- Unique cards: {len(counts)}.")
    if report.field is not None and not report.field.is_empty:
        archs = ", ".join(f"{k} {v:.0%}" for k, v in report.field.archetype_shares().items())
        lines.append(f"- Metagame field: {archs}.")
    else:
        lines.append("- Metagame field: none provided (neutral 50% prior assumed).")
    lines.append("")

    lines.append("## Evidence Collected")
    if report.evidence:
        for e in report.evidence:
            lines.append(f"- {e}")
    else:
        lines.append("- (no live evidence bundle provided; knowledge-base only)")
    lines.append("")

    lines.append("## Analysis / Scorecard")
    lines.append("### Mana curve & consistency")
    lines.append(f"- Curve fit vs {report.archetype} reference: {report.curve.fit_score:.1f}/100 "
                 f"(distance {report.curve.distance:.3f})")
    lines.append(f"- Land-drop consistency: {report.consistency:.1f}/100")
    lines.append(f"- Land count: {report.curve.land_count}")
    cstr = report.curve.curve_counts
    lines.append("- Curve counts by CMC bucket: "
                 + ", ".join(f"{k}-drop={v}" for k, v in cstr.items()))
    if report.curve.notes:
        for n in report.curve.notes:
            lines.append(f"  - note: {n}")
    if report.mulligan is not None:
        lines.append(f"- Mulligan: keep={report.mulligan.keep} "
                     f"(lands={report.mulligan.hand_lands}, keep EV={report.mulligan.keep_value:.3f}, "
                     f"mull EV={report.mulligan.mulligan_value:.3f}) - {report.mulligan.reason}")
    lines.append("")
    lines.append("### Card evaluation (top cards)")
    for s in report.card_scores[:8]:
        extra = ("; " + "; ".join(s.notes)) if s.notes else ""
        lines.append(f"- **{s.name}** (cmc {s.cmc}): total {s.total:.1f} "
                     f"(vanilla {s.vanilla:.0f}, synergy {s.synergy:.0f}, meta {s.meta:.0f}){extra}")
    lines.append("")
    if report.matchups is not None:
        lines.append("### Matchups")
        lines.append(f"- Expected win-rate vs field: {report.matchups.expected_winrate:.1%}")
        for arch, share in report.matchups.field_shares.items():
            wr = report.matchups.per_opponent.get(arch, 0.0)
            lines.append(f"  - vs {arch} ({share:.0%} of field): {wr:.3f} share-weighted")
        if report.matchups.recommended_tech_tags:
            lines.append("- Recommended tech tags: "
                         + ", ".join(report.matchups.recommended_tech_tags))
        lines.append("")

    lines.append("## Action / Control Plan")
    lines.append(f"- Sideboard tech: {', '.join(report.sideboard) if report.sideboard else '(none selected)'}")
    lines.append("- Recommended mulligan window applies at the documented land counts.")
    lines.append("- Re-evaluate after a major metagame shift; rerun the crawl pipeline.")
    lines.append("")

    lines.append("## Academic & Research Evidence")
    if report.knowledge_citations:
        for i, c in enumerate(report.knowledge_citations, 1):
            lines.append(f"{i}. {c}")
    else:
        lines.append("- (knowledge-base lookup returned no entries)")
    if report.knowledge_gaps:
        lines.append("")
        lines.append("**Knowledge gaps flagged for crawl pipeline:**")
        for g in report.knowledge_gaps:
            lines.append(f"- {g}")
    lines.append(f"\nEVIDENCE COVERAGE: {report.knowledge_coverage}")
    lines.append("")

    # Mandatory disclosure appears BEFORE the recommendation (U2).
    lines.append("## Disclosure / Limitations")
    if report.degradation_level >= 1:
        lines.append("")
        lines.append("---")
        lines.append("LIMITATION NOTICE")
        lines.append(
            f"This output was generated with reduced data availability "
            f"(Level {report.degradation_level}). Cross-check with current data "
            f"before acting on it. Substituted/missing sources are flagged inline."
        )
        lines.append("---")
    for lim in report.limitations:
        lines.append(f"- {lim}")
    if not report.limitations and report.degradation_level == 0:
        lines.append("- All primary sources reached; full-evidence analysis.")
    lines.append("")

    lines.append("## Recommendation / Conclusion")
    lines.append(f"**Verdict: {verdict}**")
    lines.append("")
    lines.append("### Scenarios")
    lines.append(f"- **Best:** archetype favoured across the field, ideal draws; "
                 f"win-rate approaches the matchup ceiling.")
    lines.append(f"- **Base:** expected field win-rate {report.matchups.expected_winrate:.1%} "
                 f"with documented mulligan/sequencing heuristics." if report.matchups else "- **Base:** neutral 50% prior.")
    lines.append(f"- **Worst:** dominant hostile archetype rises; expected win-rate "
                 f"degrades toward the worst single matchup.")
    lines.append("")
    lines.append("### Key risks")
    lines.append("- Metagame shift invalidates matchup priors (mitigate: rerun crawl).")
    lines.append("- Low land-drop consistency in opening hands (mitigate: see mulligan window).")
    lines.append("- Card-pool constraint forces off-archetype picks (mitigate: re-check pool).")
    lines.append("")

    lines.append("### Evidence chain")
    if report.evidence:
        for e in report.evidence:
            lines.append(f"- claim <- {e}")
    else:
        lines.append("- claim <- [analyst judgment; no live sources reached]")
    lines.append("")

    lines.append("### Remediation")
    lines.append("- Rebuild with sideboard tech vs the dominant archetype.")
    lines.append("- Rerun the crawl pipeline to refresh matchup priors and DOIs.")
    lines.append("")

    # Post-execution gate checklist
    gates = "U1 U2 U3 U4 U5 U6 G1 G2 G3 G4"
    lim_summary = ("Limitations: " + "; ".join(report.limitations)) if report.limitations else "Limitations: none"
    lines.append("## Post-Execution Gate Checklist")
    lines.append(f"[{gates} | {lim_summary}]")
    lines.append("")

    return "\n".join(lines)


__all__ = ["AnalysisReport", "VERDICTS", "classify_verdict", "render"]