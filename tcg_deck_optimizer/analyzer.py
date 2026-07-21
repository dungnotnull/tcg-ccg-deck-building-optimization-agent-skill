"""End-to-end deck analyzer: wires every engine module into one report.

``analyze_deck`` is the single entry point the CLI and the skill harness call.
It runs the full pipeline in the order declared in ``skills/main.md``:

    profile -> curve -> card eval -> matchup -> mulligan -> knowledge -> report

It also implements graceful degradation: if the knowledge base or field is
missing, it raises the degradation level and appends explicit limitations
rather than fabricating data.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import archetype as arch
from . import card_eval
from . import hypergeometric as hg
from . import knowledge_base as kb_mod
from . import mana_curve as mc
from . import matchup as mu
from . import mulligan as mul
from .config import DEFAULT_KEYWORDS, OPENING_HAND_SIZE
from .models import Deck, MetaField, MulliganConfig
from .report import AnalysisReport, render


def detect_archetype(deck: Deck) -> Tuple[str, float]:
    """Classify the deck's archetype and return (name, confidence)."""
    name, score = arch.best_archetype(deck)
    if name is None:
        name, score = "midrange", 0.0
    return name, score


def analyze_deck(
    deck: Deck,
    field: Optional[MetaField] = None,
    keywords: Sequence[str] = DEFAULT_KEYWORDS,
    lang: str = "en",
    matchup_model: Optional[mu.MatchupModel] = None,
    hand_lands: int = 3,
    evidence: Optional[List[str]] = None,
) -> Tuple[AnalysisReport, str, str]:
    """Run the full analysis pipeline and return (report, markdown, verdict)."""
    if deck.archetype:
        archetype = deck.archetype
    else:
        archetype, conf = detect_archetype(deck)
        deck.archetype = archetype

    curve = mc.analyze_curve(deck, archetype)
    consistency = hg.consistency_score(deck.land_count, deck.size or 1)
    card_scores = [card_eval.score_card(c, deck, field) for c in deck.cards]
    # de-duplicate card scores by name for reporting
    seen = set()
    unique_scores = []
    for s in card_scores:
        if s.name in seen:
            continue
        seen.add(s.name)
        unique_scores.append(s)
    unique_scores.sort(key=lambda s: s.total, reverse=True)

    matchup_report = None
    if field is not None and not field.is_empty:
        matchup_report = mu.analyze_matchup(archetype, field, matchup_model)

    mull = mul.decide(hand_lands, deck)

    # Knowledge-base lookup with graceful degradation.
    citations: List[str] = []
    gaps: List[str] = []
    coverage = "Moderate"
    degradation = 0
    limitations: List[str] = []
    try:
        kb = kb_mod.load()
        ranked = kb.rank(keywords, top_k=5)
        for e in ranked:
            citations.append(
                f"{e.authors} ({e.year}). {e.title}. {e.venue}. "
                f"{e.doi_or_url}  Tier: {e.tier}  Relevance: {e.relevance_score:.1f}/10"
            )
        coverage = kb.coverage(keywords)
        if coverage == "Weak":
            gaps.append(f"{', '.join(keywords[:2])} - suggested crawl query for academic DBs")
    except Exception as ex:  # noqa: BLE001 - degrade rather than crash the report
        degradation = max(degradation, 2)
        limitations.append(f"knowledge-base lookup failed: {ex}")
        coverage = "Weak"

    if (field is None or field.is_empty) and evidence is None:
        degradation = max(degradation, 1)
        limitations.append("no metagame field supplied; neutral 50% matchup prior assumed")
    if evidence is None:
        evidence = []
        degradation = max(degradation, 1)
        limitations.append("no live evidence bundle supplied; knowledge-base only")
    elif len(evidence) < 3:
        degradation = max(degradation, 1)
        limitations.append("evidence bundle below the 3-source threshold")

    sideboard_names = [c.name for c in deck.sideboard]
    report = AnalysisReport(
        deck=deck,
        archetype=archetype,
        curve=curve,
        matchups=matchup_report,
        card_scores=unique_scores,
        sideboard=sideboard_names,
        consistency=consistency,
        mulligan=mull,
        evidence=evidence,
        knowledge_citations=citations,
        knowledge_coverage=coverage,
        knowledge_gaps=gaps,
        limitations=limitations,
        degradation_level=degradation,
        lang=lang,
        field=field,
    )
    from .report import classify_verdict
    verdict = classify_verdict(report)
    markdown = render(report, verdict=verdict)
    return report, markdown, verdict


__all__ = ["analyze_deck", "detect_archetype"]