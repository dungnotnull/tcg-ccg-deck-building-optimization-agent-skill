"""Central configuration for the tcg_deck_optimizer package.

All knobs (domain keywords, scoring weights, archetype defaults, vanilla
baselines) live here so the rest of the package stays declarative and easy to
audit. Values are production-grade defaults derived from the project brief and
the SECOND-KNOWLEDGE-BRAIN.md knowledge base.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Mapping

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PACKAGE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_ROOT.parent
BRAIN_PATH = PROJECT_ROOT / "SECOND-KNOWLEDGE-BRAIN.md"
LOG_DIR = PROJECT_ROOT / "logs"

# ---------------------------------------------------------------------------
# Domain keywords (used by the crawler and knowledge_base ranking)
# ---------------------------------------------------------------------------
DOMAIN_NAME = "Trading-Card Game Deck Building & Metagame Analysis"

DEFAULT_KEYWORDS: List[str] = [
    "TCG CCG deck building",
    "mana curve hypergeometric",
    "metagame matchup analysis",
    "card evaluation synergy",
    "mulligan sequencing",
    "sideboard tech",
]

# ---------------------------------------------------------------------------
# Evidence tiers (mirrors SECOND-KNOWLEDGE-BRAIN.md)
# ---------------------------------------------------------------------------
TIER_LABELS: Mapping[str, str] = {
    "1": "Tier 1 - Systematic review / Meta-analysis / Official standard",
    "2": "Tier 2 - Peer-reviewed academic paper / RCT",
    "3": "Tier 3 - Industry report / Professional guideline",
    "4": "Tier 4 - News / Blog / Vendor material",
}


@dataclass(frozen=True)
class ScoringWeights:
    """Composite relevance-score weights (must sum to 1.0)."""

    recency: float = 0.4
    keyword_relevance: float = 0.4
    citation_count: float = 0.2

    def __post_init__(self) -> None:
        total = self.recency + self.keyword_relevance + self.citation_count
        if abs(total - 1.0) > 1e-6:
            raise ValueError(
                f"ScoringWeights must sum to 1.0, got {total:.6f}"
            )


@dataclass(frozen=True)
class CrawlConfig:
    """Configuration for the knowledge crawl pipeline."""

    domain: str = DOMAIN_NAME
    keywords: List[str] = field(default_factory=lambda: list(DEFAULT_KEYWORDS))
    arxiv_categories: List[str] = field(default_factory=list)
    arxiv_base: str = "https://export.arxiv.org/api/query"
    semantic_scholar_base: str = "https://api.semanticscholar.org/graph/v1/paper/search"
    rss_feeds: List[str] = field(default_factory=list)
    authoritative_docs: List[str] = field(
        default_factory=lambda: [
            "Proceedings of CHI PLAY (ACM)",
            "IEEE Transactions on Games",
            "Entertainment Computing - Elsevier",
            "Artificial Intelligence (Elsevier)",
            "Computers in Human Behavior - Elsevier",
            "Simulation & Gaming - SAGE",
        ]
    )
    scoring_weights: ScoringWeights = field(default_factory=ScoringWeights)
    max_results_per_source: int = 10
    max_new_entries_per_run: int = 20
    request_timeout: float = 30.0
    max_retries: int = 3
    base_retry_delay: float = 2.0
    user_agent: str = (
        "tcg-ccg-deck-building-optimization/1.1 "
        "(knowledge-crawl; +https://github.com/your-org/tcg-ccg-deck-building-optimization)"
    )


# ---------------------------------------------------------------------------
# Deck-building defaults
# ---------------------------------------------------------------------------
DEFAULT_DECK_SIZE = 60          # MTG Constructed
DEFAULT_SIDEBOARD_SIZE = 15
DEFAULT_MAX_COPIES = 4          # MTG Constructed
OPENING_HAND_SIZE = 7


# Reference mana curves (fraction of non-land cards by CMC bucket).
# Calibrated against the aggro / midrange / control archetypes documented in
# SECOND-KNOWLEDGE-BRAIN.md Section 1.1.
REFERENCE_CURVES: Dict[str, Dict[int, float]] = {
    # CMC buckets: 0-1, 2, 3, 4, 5, 6+
    "aggro":     {1: 0.34, 2: 0.30, 3: 0.20, 4: 0.10, 5: 0.04, 6: 0.02},
    "midrange":  {1: 0.18, 2: 0.24, 3: 0.26, 4: 0.18, 5: 0.09, 6: 0.05},
    "control":   {1: 0.10, 2: 0.16, 3: 0.20, 4: 0.22, 5: 0.18, 6: 0.14},
    "ramp":      {1: 0.14, 2: 0.16, 3: 0.18, 4: 0.20, 5: 0.16, 6: 0.16},
    "combo":     {1: 0.20, 2: 0.22, 3: 0.20, 4: 0.18, 5: 0.12, 6: 0.08},
}

# Vanilla test baselines: expected "stats value" for an on-curve vanilla card.
# Game-agnostic, expressed as a power+toughness budget per mana cost.
# Used by card_eval.vanilla_score(). Higher cost => super-linear budget because
# multipliers / synergy floor.
VANILLA_BASELINE: Dict[int, float] = {
    0: 1.0, 1: 2.0, 2: 3.0, 3: 4.5, 4: 6.0, 5: 7.5, 6: 9.0, 7: 10.5, 8: 12.0,
}


# Matchup win-rate priors (archetype vs archetype), scale 0..1 win-rate for the
# row archetype against the column archetype. Seeded from conventional TCG
# metagame theory; refined by the crawl pipeline via matchup.update_priors.
MATCHUP_PRIORS: Dict[str, Dict[str, float]] = {
    "aggro":    {"aggro": 0.50, "midrange": 0.46, "control": 0.58, "combo": 0.55, "ramp": 0.60},
    "midrange": {"aggro": 0.54, "midrange": 0.50, "control": 0.52, "combo": 0.48, "ramp": 0.55},
    "control":  {"aggro": 0.42, "midrange": 0.48, "control": 0.50, "combo": 0.40, "ramp": 0.60},
    "combo":    {"aggro": 0.45, "midrange": 0.52, "control": 0.60, "combo": 0.50, "ramp": 0.65},
    "ramp":     {"aggro": 0.40, "midrange": 0.45, "control": 0.40, "combo": 0.35, "ramp": 0.50},
}


def get_default_config() -> CrawlConfig:
    """Return a fresh copy of the default crawl configuration."""
    return CrawlConfig()


__all__ = [
    "PACKAGE_ROOT", "PROJECT_ROOT", "BRAIN_PATH", "LOG_DIR",
    "DOMAIN_NAME", "DEFAULT_KEYWORDS", "TIER_LABELS",
    "ScoringWeights", "CrawlConfig", "get_default_config",
    "DEFAULT_DECK_SIZE", "DEFAULT_SIDEBOARD_SIZE", "DEFAULT_MAX_COPIES",
    "OPENING_HAND_SIZE", "REFERENCE_CURVES", "VANILLA_BASELINE", "MATCHUP_PRIORS",
]