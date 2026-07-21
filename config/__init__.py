"""
Production-grade configuration management system for tcg-ccg-deck-building-optimization.

This module provides type-safe, hierarchical configuration management with:
- Environment variable support
- LLM parameter configuration
- System-wide feature flags
- Domain-specific settings
- Validation and defaults
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from .models import (
    AnalysisConfig,
    CrawlConfig,
    DeckBuildingConfig,
    KnowledgeBaseConfig,
    SystemConfig,
    get_default_config,
)

__all__ = [
    "AnalysisConfig",
    "CrawlConfig",
    "DeckBuildingConfig",
    "KnowledgeBaseConfig",
    "SystemConfig",
    "get_default_config",
    "load_config_from_env",
    "load_config_from_file",
    "save_config_to_file",
]


def load_config_from_env() -> SystemConfig:
    """Load system configuration from environment variables.

    Environment variables:
        TCG_LANG: Default language (en/vi)
        TCG_LOG_LEVEL: Logging level (DEBUG/INFO/WARNING/ERROR/CRITICAL)
        TCG_MAX_RETRIES: Maximum retry attempts for network requests
        TCG_REQUEST_TIMEOUT: Request timeout in seconds
        TCG_ENABLE_CRAWL: Enable knowledge crawl (true/false)
        TCG_ARXIV_API_KEY: ArXiv API key (if needed)
        TCG_S2_API_KEY: Semantic Scholar API key
    """
    return SystemConfig(
        language=os.getenv("TCG_LANG", "en"),
        log_level=os.getenv("TCG_LOG_LEVEL", "INFO"),
        max_retries=int(os.getenv("TCG_MAX_RETRIES", "3")),
        request_timeout=float(os.getenv("TCG_REQUEST_TIMEOUT", "30.0")),
        enable_crawl=os.getenv("TCG_ENABLE_CRAWL", "true").lower() == "true",
        arxiv_api_key=os.getenv("TCG_ARXIV_API_KEY"),
        s2_api_key=os.getenv("TCG_S2_API_KEY"),
    )


def load_config_from_file(path: Union[str, Path]) -> SystemConfig:
    """Load configuration from a JSON or YAML file.

    Args:
        path: Path to configuration file

    Returns:
        SystemConfig instance

    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config file format is invalid
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    if path.suffix in [".json"]:
        import json
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return SystemConfig.from_dict(data)
    elif path.suffix in [".yaml", ".yml"]:
        import yaml
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return SystemConfig.from_dict(data)
    else:
        raise ValueError(f"Unsupported config file format: {path.suffix}")


def save_config_to_file(config: SystemConfig, path: Union[str, Path]) -> None:
    """Save configuration to a JSON file.

    Args:
        config: SystemConfig instance to save
        path: Output file path
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    import json
    with open(path, "w", encoding="utf-8") as f:
        json.dump(config.to_dict(), f, indent=2)


# Auto-load default configuration
_default_config: Optional[SystemConfig] = None


def get_config() -> SystemConfig:
    """Get the current system configuration, loading from defaults or environment.

    Returns:
        SystemConfig instance
    """
    global _default_config
    if _default_config is None:
        _default_config = load_config_from_env()
    return _default_config


def reload_config() -> SystemConfig:
    """Force reload configuration from environment variables.

    Returns:
        Freshly loaded SystemConfig instance
    """
    global _default_config
    _default_config = load_config_from_env()
    return _default_config
