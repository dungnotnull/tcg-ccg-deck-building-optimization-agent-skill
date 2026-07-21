"""Unit tests for the knowledge-base reader/writer."""
from __future__ import annotations

import tempfile
from pathlib import Path

import conftest
run = conftest.run

from tcg_deck_optimizer.knowledge_base import KnowledgeBase, KnowledgeEntry


SEED = """# SECOND-KNOWLEDGE-BRAIN.md

## 2. Key Research Papers & Standards

| Title | Authors | Year | Venue | DOI/URL | Tier |
|------|---------|------|-------|---------|------|
| Search in card games | Buro | 2003 | Artif. Intell. | 10.1016/S0004-3702(02)00272-2 | 1 |

## 7. Knowledge Update Log
"""


def test_parse_reference_table():
    kb = KnowledgeBase(path=Path(tempfile.mkdtemp()) / "brain.md", content=SEED)
    rows = kb.reference_table_entries()
    assert rows and rows[0].year == 2003
    assert "10.1016" in rows[0].doi_or_url


def test_append_dedup():
    d = Path(tempfile.mkdtemp())
    p = d / "brain.md"
    p.write_text(SEED, encoding="utf-8")
    kb = KnowledgeBase(path=p).load()
    new = KnowledgeEntry(title="t", authors="a", year=2026, venue="v",
                         doi_or_url="https://example.com/x", tier=2,
                         abstract="TCG CCG deck building")
    added = kb.append_entries([new])
    assert len(added) == 1
    kb.save()
    # second append of same doi dedups (reload from disk)
    kb2 = KnowledgeBase(path=p).load()
    added2 = kb2.append_entries([new])
    assert len(added2) == 0


def test_rank_returns_entries():
    kb = KnowledgeBase(path=Path(tempfile.mkdtemp()) / "brain.md", content=SEED)
    ranked = kb.rank(["deck building"], top_k=5)
    assert ranked  # at least the reference table row


def test_coverage_levels():
    kb = KnowledgeBase(path=Path(tempfile.mkdtemp()) / "brain.md", content=SEED)
    cov = kb.coverage(["deck building", "metagame"])
    assert cov in ("Strong", "Moderate", "Weak")


def test_entry_to_markdown():
    e = KnowledgeEntry(title="T", authors="A", year=2026, venue="V",
                       doi_or_url="https://x", tier=2, relevance_score=7.5,
                       abstract="abs")
    md = e.to_markdown()
    assert "DOI/URL:" in md and "Relevance Score:" in md and "Tier:" in md


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            run(n, f)
    print("test_knowledge_base: all passed")