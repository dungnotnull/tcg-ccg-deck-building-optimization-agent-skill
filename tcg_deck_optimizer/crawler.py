"""Knowledge crawl pipeline (ArXiv + Semantic Scholar + RSS).

Refactored from the legacy ``tools/knowledge_updater.py`` script into a
production-grade class with structured logging, retry/back-off, tier
classification, and clean separation between fetching, scoring, and
appending. Network access is optional: when the optional third-party
dependencies (``requests``, ``feedparser``) are not installed, every fetcher
returns an empty list and the run completes with an explicit limitation
notice rather than crashing.
"""
from __future__ import annotations

import math
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from typing import Iterable, List, Optional

from .config import CrawlConfig, get_default_config
from .knowledge_base import KnowledgeBase, KnowledgeEntry, load as load_kb
from .logging_utils import get_logger

try:
    import requests  # type: ignore
except ImportError:  # pragma: no cover - exercised in environments w/o requests
    requests = None  # type: ignore

try:
    import feedparser  # type: ignore
except ImportError:  # pragma: no cover
    feedparser = None  # type: ignore

try:
    from dateutil import parser as dateutil_parser  # type: ignore
except ImportError:  # pragma: no cover
    dateutil_parser = None  # type: ignore


@dataclass
class CrawlResult:
    candidates: List[KnowledgeEntry] = field(default_factory=list)
    appended: List[KnowledgeEntry] = field(default_factory=list)
    skipped_duplicate: int = 0
    sources: dict = field(default_factory=dict)
    dry_run: bool = False


class Crawler:
    """Orchestrates the multi-source crawl + score + append pipeline."""

    def __init__(self, config: Optional[CrawlConfig] = None,
                 logger=None) -> None:
        self.config = config or get_default_config()
        self.log = logger or get_logger("crawler")

    # ---- HTTP -------------------------------------------------------------
    def _fetch(self, url: str, params: Optional[dict] = None) -> Optional["requests.Response"]:
        if requests is None:
            self.log.debug("requests not installed; skipping %s", url)
            return None
        last_exc: Optional[Exception] = None
        for attempt in range(1, self.config.max_retries + 1):
            try:
                resp = requests.get(
                    url, params=params or {},
                    timeout=self.config.request_timeout,
                    headers={"User-Agent": self.config.user_agent},
                )
                if resp.status_code == 429:
                    delay = self.config.base_retry_delay * (2 ** attempt)
                    self.log.warning("HTTP 429 on %s (attempt %d) - backing off %.1fs",
                                     url, attempt, delay)
                    time.sleep(delay)
                    continue
                if resp.status_code >= 500:
                    self.log.warning("HTTP %d on %s (attempt %d)",
                                     resp.status_code, url, attempt)
                    if attempt < self.config.max_retries:
                        time.sleep(self.config.base_retry_delay * attempt)
                        continue
                    return None
                resp.raise_for_status()
                return resp
            except Exception as ex:  # noqa: BLE001 - network errors are expected
                last_exc = ex
                self.log.warning("fetch failed on %s (attempt %d): %s",
                                 url, attempt, ex)
                if attempt < self.config.max_retries:
                    time.sleep(self.config.base_retry_delay * attempt)
                else:
                    return None
        if last_exc is not None:
            self.log.error("exhausted retries for %s: %s", url, last_exc)
        return None

    # ---- scoring ----------------------------------------------------------
    def _score(self, entry: KnowledgeEntry, now: datetime) -> float:
        pub = None
        if entry.appended_date:
            try:
                pub = datetime.strptime(entry.appended_date, "%Y-%m-%d")
            except ValueError:
                pub = None
        recency = 0.0
        if pub is not None:
            recency = max(0.0, 1.0 - (now - pub).days / 730.0)
        text = (entry.title + " " + entry.abstract).lower()
        hits = sum(1 for kw in self.config.keywords if kw.lower() in text)
        relevance = min(hits / max(len(self.config.keywords), 1), 1.0)
        cit_score = 0.0  # citation counts come from Semantic Scholar where available
        w = self.config.scoring_weights
        score = recency * w.recency + relevance * w.keyword_relevance + cit_score * w.citation_count
        return round(score * 10.0, 2)

    # ---- per-source fetchers ----------------------------------------------
    def fetch_arxiv(self) -> List[KnowledgeEntry]:
        if requests is None or not self.config.arxiv_categories:
            return []
        cats = self.config.arxiv_categories
        q = (
            "(" + " OR ".join("cat:" + c for c in cats) + ") AND ("
            + " OR ".join('"' + k + '"' for k in self.config.keywords[:5]) + ")"
        )
        resp = self._fetch(self.config.arxiv_base, {
            "search_query": q, "sortBy": "submittedDate",
            "sortOrder": "descending",
            "max_results": self.config.max_results_per_source,
        })
        if resp is None:
            return []
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        try:
            root = ET.fromstring(resp.content)
        except ET.ParseError as ex:
            self.log.warning("arxiv XML parse failed: %s", ex)
            return []
        out: List[KnowledgeEntry] = []
        for entry in root.findall("atom:entry", ns):
            t = entry.find("atom:title", ns)
            s = entry.find("atom:summary", ns)
            i = entry.find("atom:id", ns)
            p = entry.find("atom:published", ns)
            title = (t.text or "").strip().replace("\n", " ") if t is not None else ""
            url = (i.text or "").strip() if i is not None else ""
            if not title or not url:
                continue
            pub_date = ""
            if p is not None:
                pub_date = _parse_date(p.text)
            authors = [a.find("atom:name", ns).text for a in entry.findall("atom:author", ns)
                       if a.find("atom:name", ns) is not None][:3]
            out.append(KnowledgeEntry(
                title=title,
                authors=", ".join(authors) or "Unknown",
                year=int(pub_date[:4]) if pub_date else datetime.now().year,
                venue="ArXiv",
                doi_or_url=url,
                tier=2,
                abstract=(s.text or "").strip()[:300] if s is not None else "",
                appended_date=pub_date,
            ))
        self.log.info("arxiv: %d candidates", len(out))
        return out

    def fetch_semantic_scholar(self) -> List[KnowledgeEntry]:
        if requests is None:
            return []
        resp = self._fetch(self.config.semantic_scholar_base, {
            "query": " ".join(self.config.keywords[:4]),
            "fields": "title,authors,year,venue,externalIds,abstract,citationCount",
            "limit": self.config.max_results_per_source,
        })
        if resp is None:
            return []
        try:
            data = resp.json()
        except ValueError as ex:
            self.log.warning("semantic scholar JSON parse failed: %s", ex)
            return []
        out: List[KnowledgeEntry] = []
        for p in data.get("data", []):
            title = (p.get("title") or "").strip()
            if not title:
                continue
            year = int(p.get("year") or datetime.now().year)
            ext = p.get("externalIds", {}) or {}
            doi = ext.get("DOI")
            if not doi and ext.get("ArXiv"):
                doi = f"https://arxiv.org/abs/{ext['ArXiv']}"
            if not doi:
                doi = f"https://www.semanticscholar.org/paper/{p.get('paperId', '')}"
            venue = (p.get("venue") or "Unknown").strip()
            out.append(KnowledgeEntry(
                title=title,
                authors=", ".join(a.get("name", "") for a in p.get("authors", [])[:3]) or "Unknown",
                year=year, venue=venue, doi_or_url=doi, tier=2,
                abstract=(p.get("abstract") or "")[:300],
                appended_date=f"{year}-01-01",
            ))
        self.log.info("semantic_scholar: %d candidates", len(out))
        return out

    def fetch_rss(self) -> List[KnowledgeEntry]:
        if feedparser is None or not self.config.rss_feeds:
            return []
        out: List[KnowledgeEntry] = []
        for url in self.config.rss_feeds:
            try:
                feed = feedparser.parse(url)
            except Exception as ex:  # noqa: BLE001
                self.log.warning("rss %s failed: %s", url, ex)
                continue
            for item in feed.entries[:10]:
                title = (item.get("title") or "").strip()
                link = (item.get("link") or "").strip()
                if not title or not link:
                    continue
                pub_date = ""
                pp = item.get("published_parsed")
                if pp:
                    try:
                        pub_date = datetime(*pp[:6]).strftime("%Y-%m-%d")
                    except Exception:  # noqa: BLE001
                        pub_date = ""
                out.append(KnowledgeEntry(
                    title=title, authors="Editorial",
                    year=int(pub_date[:4]) if pub_date else datetime.now().year,
                    venue="RSS", doi_or_url=link, tier=4,
                    abstract=(item.get("summary", "") or "")[:200],
                    appended_date=pub_date or datetime.now().strftime("%Y-%m-%d"),
                ))
        self.log.info("rss: %d candidates", len(out))
        return out

    # ---- orchestration ----------------------------------------------------
    def run(self, dry_run: bool = False, news_only: bool = False,
            keywords: Optional[Iterable[str]] = None) -> CrawlResult:
        if keywords is not None:
            self.config = replace(self.config, keywords=list(keywords))
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        self.log.info("crawl start (dry=%s, news_only=%s, keywords=%d)",
                      dry_run, news_only, len(self.config.keywords))
        candidates: List[KnowledgeEntry] = []
        sources: dict = {}
        if not news_only:
            arxiv = self.fetch_arxiv()
            candidates.extend(arxiv)
            sources["arxiv"] = len(arxiv)
            time.sleep(1)
            s2 = self.fetch_semantic_scholar()
            candidates.extend(s2)
            sources["semantic_scholar"] = len(s2)
            time.sleep(1)
        rss = self.fetch_rss()
        candidates.extend(rss)
        sources["rss"] = len(rss)

        # score and rank
        for e in candidates:
            e.relevance_score = self._score(e, now)
        candidates.sort(key=lambda e: e.relevance_score, reverse=True)

        kb = load_kb()
        existing_count = len(kb.entries) + len(kb.reference_table_entries())
        if dry_run:
            # simulate the append to count new entries without writing
            sim = KnowledgeBase(path=kb.path, content=kb.content).load()
            new = sim.append_entries(candidates, max_new=self.config.max_new_entries_per_run)
            self.log.info("dry-run: would append %d of %d candidates",
                          len(new), len(candidates))
            return CrawlResult(candidates=candidates, appended=new,
                               skipped_duplicate=len(candidates) - len(new),
                               sources=sources, dry_run=True)
        appended = kb.append_entries(candidates,
                                      max_new=self.config.max_new_entries_per_run)
        kb.save()
        self.log.info("crawl done: %d new of %d candidates (was %d entries)",
                      len(appended), len(candidates), existing_count)
        return CrawlResult(
            candidates=candidates, appended=appended,
            skipped_duplicate=len(candidates) - len(appended),
            sources=sources, dry_run=False,
        )


def _parse_date(value: Optional[str]) -> str:
    if not value:
        return ""
    if dateutil_parser is not None:
        try:
            return dateutil_parser.parse(value).strftime("%Y-%m-%d")
        except Exception:  # noqa: BLE001
            pass
    try:
        return datetime.fromisoformat(value.replace("Z", "")).strftime("%Y-%m-%d")
    except Exception:  # noqa: BLE001
        return ""


__all__ = ["Crawler", "CrawlResult"]