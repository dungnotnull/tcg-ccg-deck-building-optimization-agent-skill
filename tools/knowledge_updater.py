"""knowledge_updater.py - Skill 196: tcg-ccg-deck-building-optimization

Thin, backward-compatible CLI wrapper around
``tcg_deck_optimizer.crawler.Crawler``. The crawl pipeline fetches the latest
academic papers (ArXiv / Semantic Scholar) and domain RSS, scores them, and
appends the deduplicated top entries to SECOND-KNOWLEDGE-BRAIN.md.

Cron usage (see CLAUDE.md):

    0 8 * * 1 python tools/knowledge_updater.py            # weekly academic
    0 7 * * * python tools/knowledge_updater.py --news-only  # daily news

Manual:

    python tools/knowledge_updater.py --dry-run
    python tools/knowledge_updater.py --news-only --keywords "metagame matchup"
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

# Make the package importable when run directly from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tcg_deck_optimizer.config import DEFAULT_KEYWORDS
from tcg_deck_optimizer.crawler import Crawler
from tcg_deck_optimizer.logging_utils import configure_logging, get_logger


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="knowledge_updater",
        description="Crawl academic + domain sources into SECOND-KNOWLEDGE-BRAIN.md",
    )
    p.add_argument("--dry-run", action="store_true",
                   help="compute new entries but do not write to the knowledge base")
    p.add_argument("--news-only", action="store_true",
                   help="only fetch RSS news feeds (skip ArXiv/Semantic Scholar)")
    p.add_argument("--keywords", nargs="+", default=DEFAULT_KEYWORDS,
                   help="override the keyword cluster for this run")
    p.add_argument("--quiet", action="store_true", help="reduce log verbosity")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    configure_logging()
    log = get_logger("knowledge_updater")
    if args.quiet:
        configure_logging(level=30)  # WARNING
    log.info("knowledge_updater start %s dry=%s news=%s keywords=%d",
             datetime.now().isoformat(timespec="seconds"),
             args.dry_run, args.news_only, len(args.keywords))
    crawler = Crawler()
    result = crawler.run(dry_run=args.dry_run, news_only=args.news_only,
                         keywords=args.keywords)
    print(f"[knowledge_updater] candidates={len(result.candidates)} "
          f"appended={len(result.appended)} skipped_duplicate={result.skipped_duplicate} "
          f"sources={result.sources} dry_run={result.dry_run}")
    log.info("knowledge_updater done appended=%d", len(result.appended))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())