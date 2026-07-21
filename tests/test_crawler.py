"""Unit tests for the crawl pipeline (offline; no network)."""
from __future__ import annotations

import conftest
run = conftest.run

from tcg_deck_optimizer.config import CrawlConfig, get_default_config
from tcg_deck_optimizer.crawler import Crawler, CrawlResult
from tcg_deck_optimizer.knowledge_base import KnowledgeEntry


def test_crawler_dry_run_no_network():
    # with no requests/feeds configured the crawler returns an empty result
    crawler = Crawler(get_default_config())
    res = crawler.run(dry_run=True, news_only=True)
    assert isinstance(res, CrawlResult)
    assert res.dry_run is True


def test_score_in_range():
    c = Crawler(get_default_config())
    e = KnowledgeEntry(title="TCG CCG deck building", authors="x", year=2026,
                       venue="v", doi_or_url="https://x", tier=2,
                       abstract="metagame matchup", appended_date="2026-01-01")
    import datetime
    s = c._score(e, datetime.datetime.now())
    assert 0.0 <= s <= 10.0


def test_config_weights_validate():
    cfg = get_default_config()
    assert cfg.scoring_weights.recency + cfg.scoring_weights.keyword_relevance + \
           cfg.scoring_weights.citation_count == 1.0


def test_parse_date_helper():
    from tcg_deck_optimizer.crawler import _parse_date
    assert _parse_date("2026-01-02T00:00:00Z") == "2026-01-02"
    assert _parse_date("") == ""


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_") and callable(f):
            run(n, f)
    print("test_crawler: all passed")