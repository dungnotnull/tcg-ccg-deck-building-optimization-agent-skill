"""test_knowledge_updater.py - Skill 196: tcg-ccg-deck-building-optimization

Validation: hash dedup, scoring, entry formatting, and dry-run crawl safety.
Runs fully offline (no network); exit 0 == pass.
"""
from __future__ import annotations

import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tcg_deck_optimizer.config import get_default_config
from tcg_deck_optimizer.crawler import Crawler
from tcg_deck_optimizer.knowledge_base import KnowledgeBase, KnowledgeEntry


def _ok(name):
    print(f"[OK] {name}")


def test_hash():
    kb = KnowledgeBase(path=Path("/tmp/x.md"), content="")
    a = kb.existing_hashes  # ensure accessor works
    import hashlib
    from tcg_deck_optimizer.knowledge_base import _sha
    assert _sha("https://x.com/1") == _sha("https://x.com/1")
    assert _sha("https://x.com/1") != _sha("https://x.com/2")
    _ok("dedup hash")


def test_score():
    c = Crawler(get_default_config())
    e = KnowledgeEntry(
        title="TCG CCG deck building", authors="x", year=2026,
        venue="v", doi_or_url="https://x", tier=2,
        abstract="metagame matchup analysis", appended_date="2026-01-01",
    )
    s = c._score(e, datetime.datetime.now())
    assert 0.0 <= s <= 10.0, s
    _ok(f"score={s}")


def test_format():
    e = KnowledgeEntry(title="T", authors="A", year=2026, venue="V",
                       doi_or_url="https://x", tier=2, abstract="ab")
    txt = e.to_markdown()
    assert "DOI/URL:" in txt and "Relevance Score:" in txt and "Tier:" in txt
    _ok("format")


def test_dry_run_safety():
    c = Crawler(get_default_config())
    res = c.run(dry_run=True, news_only=True)
    assert res.dry_run is True
    _ok("dry-run safety")


if __name__ == "__main__":
    failures = 0
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            try:
                f()
            except Exception as ex:  # noqa: BLE001
                print(f"[FAIL] {n}: {ex}")
                failures += 1
    if failures:
        print(f"{failures} test(s) failed")
        sys.exit(1)
    print("all knowledge_updater tests passed")