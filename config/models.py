"""
Configuration data models for tcg-ccg-deck-building-optimization.

This module defines all configuration data structures with validation,
defaults, and serialization support.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Union


class LogLevel(Enum):
    """Logging level enumeration."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class Language(Enum):
    """Supported language enumeration."""
    ENGLISH = "en"
    VIETNAMESE = "vi"


@dataclass(frozen=True)
class ScoringWeights:
    """Composite relevance-score weights for knowledge crawling.

    All weights must sum to 1.0.
    """
    recency: float = 0.4
    keyword_relevance: float = 0.4
    citation_count: float = 0.2

    def __post_init__(self) -> None:
        total = self.recency + self.keyword_relevance + self.citation_count
        if abs(total - 1.0) > 1e-6:
            raise ValueError(
                f"ScoringWeights must sum to 1.0, got {total:.6f}"
            )


@dataclass
class SystemConfig:
    """Top-level system configuration.

    Controls language, logging, and system-wide feature flags.
    """
    language: str = "en"
    log_level: str = "INFO"
    max_retries: int = 3
    request_timeout: float = 30.0
    enable_crawl: bool = True
    arxiv_api_key: Optional[str] = None
    s2_api_key: Optional[str] = None
    debug_mode: bool = False
    dry_run: bool = False

    # Paths
    package_root: Path = field(default_factory=lambda: Path(__file__).parent.parent)
    log_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent / "logs")
    brain_path: Path = field(default_factory=lambda: Path(__file__).parent.parent / "SECOND-KNOWLEDGE-BRAIN.md")

    def __post_init__(self) -> None:
        # Ensure paths are absolute
        if not self.package_root.is_absolute():
            object.__setattr__(self, 'package_root', Path.cwd() / self.package_root)
        if not self.log_dir.is_absolute():
            object.__setattr__(self, 'log_dir', self.package_root / self.log_dir)
        if not self.brain_path.is_absolute():
            object.__setattr__(self, 'brain_path', self.package_root / self.brain_path)


@dataclass
class CrawlConfig:
    """Configuration for knowledge crawl pipeline.

    Controls ArXiv, Semantic Scholar, and RSS crawling behavior.
    """
    domain: str = "Trading-Card Game Deck Building & Metagame Analysis"
    keywords: List[str] = field(default_factory=list)
    arxiv_categories: List[str] = field(default_factory=lambda: ["cs.AI", "cs.GT"])
    arxiv_base: str = "https://export.arxiv.org/api/query"
    semantic_scholar_base: str = "https://api.semanticscholar.org/graph/v1/paper/search"
    rss_feeds: List[str] = field(default_factory=list)
    authoritative_docs: List[str] = field(default_factory=lambda: [
        "Proceedings of CHI PLAY (ACM)",
        "IEEE Transactions on Games",
        "Entertainment Computing - Elsevier",
        "Artificial Intelligence (Elsevier)",
        "Computers in Human Behavior - Elsevier",
        "Simulation & Gaming - SAGE",
    ])
    scoring_weights: ScoringWeights = field(default_factory=ScoringWeights)
    max_results_per_source: int = 10
    max_new_entries_per_run: int = 20
    request_timeout: float = 30.0
    max_retries: int = 3
    base_retry_delay: float = 2.0
    user_agent: str = "tcg-ccg-deck-building-optimization/1.1.0"


@dataclass
class DeckBuildingConfig:
    """Configuration for deck building operations.

    Defines deck size limits, mana curve references, and vanilla baselines.
    """
    default_deck_size: int = 60
    default_sideboard_size: int = 15
    default_max_copies: int = 4
    opening_hand_size: int = 7

    # Reference mana curves (fraction of non-land cards by CMC bucket)
    reference_curves: Dict[str, Dict[int, float]] = field(default_factory=lambda: {
        "aggro":     {1: 0.34, 2: 0.30, 3: 0.20, 4: 0.10, 5: 0.04, 6: 0.02},
        "midrange":  {1: 0.18, 2: 0.24, 3: 0.26, 4: 0.18, 5: 0.09, 6: 0.05},
        "control":   {1: 0.10, 2: 0.16, 3: 0.20, 4: 0.22, 5: 0.18, 6: 0.14},
        "ramp":      {1: 0.14, 2: 0.16, 3: 0.18, 4: 0.20, 5: 0.16, 6: 0.16},
        "combo":     {1: 0.20, 2: 0.22, 3: 0.20, 4: 0.18, 5: 0.12, 6: 0.08},
    })

    # Vanilla test baselines
    vanilla_baseline: Dict[int, float] = field(default_factory=lambda: {
        0: 1.0, 1: 2.0, 2: 3.0, 3: 4.5, 4: 6.0, 5: 7.5, 6: 9.0, 7: 10.5, 8: 12.0,
    })

    # Matchup win-rate priors
    matchup_priors: Dict[str, Dict[str, float]] = field(default_factory=lambda: {
        "aggro":    {"aggro": 0.50, "midrange": 0.46, "control": 0.58, "combo": 0.55, "ramp": 0.60},
        "midrange": {"aggro": 0.54, "midrange": 0.50, "control": 0.52, "combo": 0.48, "ramp": 0.55},
        "control":  {"aggro": 0.42, "midrange": 0.48, "control": 0.50, "combo": 0.40, "ramp": 0.60},
        "combo":    {"aggro": 0.45, "midrange": 0.52, "control": 0.60, "combo": 0.50, "ramp": 0.65},
        "ramp":     {"aggro": 0.40, "midrange": 0.45, "control": 0.40, "combo": 0.35, "ramp": 0.50},
    })


@dataclass
class AnalysisConfig:
    """Configuration for analysis operations.

    Controls quality gates, thresholds, and output formatting.
    """
    # Quality gate thresholds
    min_sources_required: int = 3
    min_academic_sources: int = 1
    min_coverage_rating: float = 0.6

    # Consistency thresholds
    min_consistency_score: float = 0.7
    min_curve_fit_score: float = 0.6

    # Output formatting
    include_markdown: bool = True
    include_json: bool = True
    include_debug_info: bool = False

    # Language settings
    supported_languages: List[str] = field(default_factory=lambda: ["en", "vi"])
    default_language: str = "en"


@dataclass
class KnowledgeBaseConfig:
    """Configuration for knowledge base operations.

    Controls knowledge base parsing, ranking, and coverage assessment.
    """
    tier_labels: Mapping[str, str] = field(default_factory=lambda: {
        "1": "Tier 1 - Systematic review / Meta-analysis / Official standard",
        "2": "Tier 2 - Peer-reviewed academic paper / RCT",
        "3": "Tier 3 - Industry report / Professional guideline",
        "4": "Tier 4 - News / Blog / Vendor material",
    })

    min_coverage_for_full_analysis: float = 0.7
    max_entries_to_return: int = 10
    relevance_threshold: float = 5.0


@dataclass
class LLMConfig:
    """Configuration for LLM operations.

    Controls model parameters, context window management, and token optimization.
    """
    model_name: str = "claude-3-5-sonnet-20241022"
    max_tokens: int = 4096
    temperature: float = 0.7
    top_p: float = 0.95
    top_k: int = 40

    # Context window management
    max_context_tokens: int = 100000
    context_buffer_tokens: int = 10000
    max_history_messages: int = 50

    # Token optimization
    enable_context_compression: bool = True
    enable_response_compression: bool = True
    compression_ratio: float = 0.3


def get_default_config() -> SystemConfig:
    """Return a fresh copy of the default system configuration."""
    return SystemConfig()


# Serialization helpers
def _to_dict(obj: Any) -> Any:
    """Convert dataclass to dict recursively."""
    if hasattr(obj, 'to_dict'):
        return obj.to_dict()
    elif isinstance(obj, dict):
        return {k: _to_dict(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_to_dict(item) for item in obj]
    elif isinstance(obj, Path):
        return str(obj)
    elif hasattr(obj, '__dataclass_fields__'):
        return {k: _to_dict(v) for k, v in asdict(obj).items()}
    return obj


__all__ = [
    "LogLevel",
    "Language",
    "ScoringWeights",
    "SystemConfig",
    "CrawlConfig",
    "DeckBuildingConfig",
    "AnalysisConfig",
    "KnowledgeBaseConfig",
    "LLMConfig",
    "get_default_config",
]
