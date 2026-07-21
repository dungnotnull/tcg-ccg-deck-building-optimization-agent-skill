"""Structured logging utilities for tcg_deck_optimizer.

A single :func:`get_logger` factory configures a module-level logger that
writes both to stderr (human-readable) and to the rotating ``logs/`` files
(machine-readable). Every log record carries a timestamp, level, logger name
and contextual key=value pairs so the crawl pipeline can be audited.
"""
from __future__ import annotations

import logging
import logging.handlers
import os
import sys
from pathlib import Path
from typing import Optional

from .config import LOG_DIR

_CONFIGURED = False


class _ContextFilter(logging.Filter):
    """Inject a stable set of extra fields on every record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.run_id = getattr(record, "run_id", "-")
        return True


def configure_logging(
    level: int = logging.INFO,
    log_file: Optional[Path] = None,
    max_bytes: int = 5 * 1024 * 1024,
    backup_count: int = 5,
) -> logging.Logger:
    """Configure the root package logger exactly once."""
    global _CONFIGURED
    logger = logging.getLogger("tcg_deck_optimizer")
    if _CONFIGURED:
        return logger

    logger.setLevel(level)
    logger.propagate = False
    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )
    ctx = _ContextFilter()

    stderr_handler = logging.StreamHandler(stream=sys.stderr)
    stderr_handler.setFormatter(fmt)
    stderr_handler.addFilter(ctx)
    logger.addHandler(stderr_handler)

    if log_file is None:
        try:
            LOG_DIR.mkdir(parents=True, exist_ok=True)
            log_file = LOG_DIR / "tcg_deck_optimizer.log"
        except OSError:
            log_file = None

    if log_file is not None:
        try:
            file_handler = logging.handlers.RotatingFileHandler(
                str(log_file),
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding="utf-8",
            )
            file_handler.setFormatter(fmt)
            file_handler.addFilter(ctx)
            logger.addHandler(file_handler)
        except OSError:
            # File logging is best-effort; never crash a CLI on a log setup failure.
            pass

    # Respect environment-driven verbosity overrides.
    if os.environ.get("TCG_DEBUG", "").lower() in ("1", "true", "yes"):
        logger.setLevel(logging.DEBUG)

    _CONFIGURED = True
    return logger


def get_logger(name: str = "tcg_deck_optimizer") -> logging.Logger:
    """Return a child logger under the package root, configured lazily."""
    if not _CONFIGURED:
        configure_logging()
    if name == "tcg_deck_optimizer":
        return logging.getLogger(name)
    return logging.getLogger(f"tcg_deck_optimizer.{name}")


__all__ = ["configure_logging", "get_logger"]