"""Reader / writer for SECOND-KNOWLEDGE-BRAIN.md.

The knowledge base is a plain-Markdown file with a fixed section layout (see
SECOND-KNOWLEDGE-BRAIN.md). This module parses the existing entries (for
dedup and ranking) and appends new entries scored by the crawl pipeline.

Entries appended under "## 7. Knowledge Update Log" follow the format:

    ### YYYY-MM-DD - Title
    - **Authors:** ...
    - **Year:** ...
    - **Venue:** ...
    - **DOI/URL:** ...
    - **Tier:** 1-4
    - **Relevance Score:** x.x/10
    - **Key Finding:** ...
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from .config import BRAIN_PATH, DEFAULT_KEYWORDS, TIER_LABELS


@dataclass
class KnowledgeEntry:
    title: str
    authors: str
    year: int
    venue: str
    doi_or_url: str
    tier: int = 4
    relevance_score: float = 0.0
    abstract: str = ""
    appended_date: str = ""

    def to_markdown(self) -> str:
        d = self.appended_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        return (
            f"\n### {d} - {self.title}\n"
            f"- **Authors:** {self.authors or 'Unknown'}\n"
            f"- **Year:** {self.year}\n"
            f"- **Venue:** {self.venue or 'Unknown'}\n"
            f"- **DOI/URL:** {self.doi_or_url}\n"
            f"- **Tier:** {self.tier}\n"
            f"- **Relevance Score:** {self.relevance_score:.2f}/10\n"
            f"- **Key Finding:** {self.abstract or 'No abstract available.'}\n"
        )

    def identifier(self) -> str:
        return self.doi_or_url.strip().lower()


@dataclass
class KnowledgeBase:
    path: Path = field(default_factory=lambda: BRAIN_PATH)
    content: str = ""
    entries: List[KnowledgeEntry] = field(default_factory=list)

    # ---- IO ---------------------------------------------------------------
    def load(self) -> "KnowledgeBase":
        if self.path.exists():
            self.content = self.path.read_text(encoding="utf-8")
        else:
            self.content = ""
        self.entries = self._parse(self.content)
        return self

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(self.content, encoding="utf-8")

    # ---- parsing ----------------------------------------------------------
    @staticmethod
    def _parse(content: str) -> List[KnowledgeEntry]:
        entries: List[KnowledgeEntry] = []
        # match appended entries (Section 7 format)
        pattern = re.compile(
            r"###\s*([^\n-]+?)\s*-\s*(.+?)\n"
            r"-\s*\*\*Authors:\*\*\s*(.*?)\n"
            r"-\s*\*\*Year:\*\*\s*(\d+)\n"
            r"-\s*\*\*Venue:\*\*\s*(.*?)\n"
            r"-\s*\*\*DOI/URL:\*\*\s*(\S+)\n"
            r"(?:-\s*\*\*Tier:\*\*\s*(\d+)\n)?"
            r"(?:-\s*\*\*Relevance Score:\*\*\s*([\d.]+)/10\n)?"
            r"-\s*\*\*Key Finding:\*\*\s*(.*)",
            re.S,
        )
        for m in pattern.finditer(content):
            entry = KnowledgeEntry(
                title=m.group(2).strip(),
                authors=m.group(3).strip(),
                year=int(m.group(4)),
                venue=m.group(5).strip(),
                doi_or_url=m.group(6).strip(),
                tier=int(m.group(7)) if m.group(7) else 4,
                relevance_score=float(m.group(8)) if m.group(8) else 0.0,
                abstract=(m.group(9) or "").strip(),
                appended_date=m.group(1).strip(),
            )
            entries.append(entry)
        return entries

    # ---- also parse the Section 2 reference table -------------------------
    def reference_table_entries(self) -> List[KnowledgeEntry]:
        rows = []
        table_re = re.compile(
            r"\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(\d{4})\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|"
        )
        for m in table_re.finditer(self.content):
            rows.append(KnowledgeEntry(
                title=m.group(1).strip(), authors=m.group(2).strip(),
                year=int(m.group(3)), venue=m.group(4).strip(),
                doi_or_url=m.group(5).strip(), tier=int(m.group(6)),
            ))
        return rows

    # ---- dedup + append ---------------------------------------------------
    def existing_hashes(self) -> set:
        hashes = set()
        for e in self.entries + self.reference_table_entries():
            if e.doi_or_url:
                hashes.add(_sha(e.doi_or_url))
        # also catch any inline DOI/URL mentions
        for m in re.finditer(r"\*\*DOI/URL:\*\*\s*(\S+)", self.content):
            hashes.add(_sha(m.group(1)))
        return hashes

    def append_entries(self, new_entries: Iterable[KnowledgeEntry],
                        max_new: int = 20) -> List[KnowledgeEntry]:
        existing = self.existing_hashes()
        added: List[KnowledgeEntry] = []
        for e in new_entries:
            if not e.doi_or_url:
                continue
            h = _sha(e.doi_or_url)
            if h in existing:
                continue
            existing.add(h)
            added.append(e)
            if len(added) >= max_new:
                break
        if not added:
            return []
        if "## 7. Knowledge Update Log" not in self.content:
            self.content = self.content.rstrip() + "\n\n## 7. Knowledge Update Log\n"
        self.content = self.content.rstrip() + "".join(e.to_markdown() for e in added)
        self.entries.extend(added)
        return added

    # ---- ranking ----------------------------------------------------------
    def rank(self, keywords: Iterable[str] = DEFAULT_KEYWORDS,
             top_k: int = 5) -> List[KnowledgeEntry]:
        kws = [k.lower() for k in keywords]
        def score(e: KnowledgeEntry) -> float:
            text = (e.title + " " + e.abstract).lower()
            hits = sum(1 for k in kws if k in text)
            tier_bonus = {1: 4.0, 2: 3.0, 3: 2.0, 4: 1.0}.get(e.tier, 0.0)
            return hits + tier_bonus + 0.5 * (e.relevance_score / 10.0)
        ranked = sorted(self.entries + self.reference_table_entries(),
                        key=score, reverse=True)
        return ranked[:top_k]

    def coverage(self, keywords: Iterable[str] = DEFAULT_KEYWORDS) -> str:
        ranked = self.rank(keywords, top_k=5)
        if len(ranked) >= 4:
            return "Strong"
        if len(ranked) >= 2:
            return "Moderate"
        return "Weak"


def _sha(identifier: str) -> str:
    return hashlib.sha256(identifier.strip().lower().encode("utf-8")).hexdigest()


def load(path: Optional[Path] = None) -> KnowledgeBase:
    return KnowledgeBase(path=path or BRAIN_PATH).load()


__all__ = ["KnowledgeEntry", "KnowledgeBase", "load"]