"""Command-line interface for the tcg_deck_optimizer package.

Sub-commands:
    analyze     - analyze a deck JSON file and print the full report
    build       - build an optimized deck from a card-pool JSON file
    consistency - print land-drop consistency + draw probability for a deck
    crawl       - run the knowledge crawl pipeline (ArXiv/S2/RSS)
    kb          - query SECOND-KNOWLEDGE-BRAIN.md and print ranked citations
    demo        - run a self-contained aggro-vs-field demo

All commands are pure-Python and work offline unless a network crawl is
requested. JSON deck files use the schema documented in README.md.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from .__about__ import __version__
from .analyzer import analyze_deck
from .config import BRAIN_PATH, DEFAULT_DECK_SIZE, DEFAULT_KEYWORDS
from .crawler import Crawler
from .deck_builder import BuildConstraints, build
from .logging_utils import configure_logging, get_logger
from .models import Card, Deck, MetaDeck, MetaField
from .pool_examples import blue_control_pool, example_field, red_aggro_pool


def _load_card(obj: Dict) -> Card:
    return Card(
        name=obj["name"],
        cmc=int(obj.get("cmc", 0)),
        power=int(obj.get("power", 0)),
        toughness=int(obj.get("toughness", 0)),
        types=tuple(obj.get("types", ())),
        tags=tuple(obj.get("tags", ())),
        text=obj.get("text", ""),
    )


def load_deck(path: Path) -> Deck:
    data = json.loads(path.read_text(encoding="utf-8"))
    cards = [_load_card(c) for c in data.get("cards", [])]
    sideboard = [_load_card(c) for c in data.get("sideboard", [])]
    return Deck(name=data.get("name", path.stem), cards=cards,
                sideboard=sideboard, archetype=data.get("archetype"))


def load_field(path: Path) -> MetaField:
    data = json.loads(path.read_text(encoding="utf-8"))
    decks = tuple(
        MetaDeck(name=d["name"], archetype=d["archetype"], share=float(d["share"]))
        for d in data.get("decks", [])
    )
    return MetaField(decks=decks)


def cmd_analyze(args: argparse.Namespace) -> int:
    deck = load_deck(Path(args.deck))
    field = load_field(Path(args.field)) if args.field else None
    _, markdown, verdict = analyze_deck(deck, field=field,
                                          keywords=args.keywords, lang=args.lang)
    if args.out:
        Path(args.out).write_text(markdown, encoding="utf-8")
        print(f"report written to {args.out} (verdict: {verdict})")
    else:
        print(markdown)
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    pool_data = json.loads(Path(args.pool).read_text(encoding="utf-8"))
    pool = [_load_card(c) for c in pool_data.get("cards", pool_data if isinstance(pool_data, list) else [])]
    field = load_field(Path(args.field)) if args.field else None
    constraints = BuildConstraints(
        deck_size=args.deck_size,
        sideboard_size=args.sideboard_size,
        max_copies=args.max_copies,
        land_budget=args.land_budget,
        archetype=args.archetype,
        must_include=tuple(args.must_include or ()),
        banned=tuple(args.banned or ()),
    )
    result = build(pool, constraints=constraints, field=field, max_iters=args.iter)
    print(f"# Built deck: {result.deck.name} (archetype={result.deck.archetype})")
    print(f"# objective={result.objective} iterations={result.iterations}")
    print(f"# components={result.components}")
    counts = result.deck.card_counts()
    for name, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{n}x {name}")
    if result.sideboard:
        print("# Sideboard")
        for c in result.sideboard:
            print(f"1x {c.name}")
    return 0


def cmd_consistency(args: argparse.Namespace) -> int:
    deck = load_deck(Path(args.deck))
    from . import hypergeometric as hg
    from . import mulligan as mul
    print(f"# {deck.name}: {deck.size} cards, {deck.land_count} lands")
    print(f"consistency score: {hg.consistency_score(deck.land_count, deck.size):.2f}/100")
    print("\nland-drop probabilities (on the play):")
    for t in (1, 2, 3, 4, 5):
        p = hg.p_land_drop_by_turn(deck.land_count, deck.size, t, on_play=True, target_lands=t)
        print(f"  turn {t} land drop: {p:.3f}")
    print("\nopening hand land distribution:")
    for row in mul.opening_hand_distribution(deck):
        print(f"  {row['lands']} lands: {row['probability']:.4f}")
    return 0


def cmd_crawl(args: argparse.Namespace) -> int:
    crawler = Crawler()
    res = crawler.run(dry_run=args.dry_run, news_only=args.news_only,
                      keywords=args.keywords)
    print(f"candidates={len(res.candidates)} appended={len(res.appended)} "
          f"skipped_dup={res.skipped_duplicate} sources={res.sources}")
    return 0


def cmd_kb(args: argparse.Namespace) -> int:
    from .knowledge_base import load
    kb = load()
    ranked = kb.rank(args.keywords, top_k=args.top)
    for i, e in enumerate(ranked, 1):
        print(f"{i}. {e.authors} ({e.year}). {e.title}. {e.venue}. {e.doi_or_url} "
              f"Tier: {e.tier} Relevance: {e.relevance_score:.1f}/10")
    print(f"coverage: {kb.coverage(args.keywords)}")
    return 0


def cmd_demo(args: argparse.Namespace) -> int:
    pool = red_aggro_pool() if args.archetype == "aggro" else blue_control_pool()
    field = example_field()
    constraints = BuildConstraints(archetype=args.archetype, land_budget=22 if args.archetype == "aggro" else 26)
    result = build(pool, constraints=constraints, field=field)
    deck = result.deck
    _, markdown, verdict = analyze_deck(deck, field=field,
                                          keywords=DEFAULT_KEYWORDS, lang=args.lang)
    print(f"verdict: {verdict}  objective: {result.objective}")
    print(markdown)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="tcg_deck_optimizer",
        description="TCG/CCG deck building & metagame analysis engine",
    )
    p.add_argument("--version", action="version", version=f"tcg-deck-optimizer {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("analyze", help="analyze a deck JSON and print the report")
    a.add_argument("deck", help="path to deck JSON file")
    a.add_argument("--field", help="path to meta-field JSON file")
    a.add_argument("--keywords", nargs="+", default=DEFAULT_KEYWORDS)
    a.add_argument("--lang", default="en", choices=("en", "vi"))
    a.add_argument("--out", help="write report to file instead of stdout")
    a.set_defaults(func=cmd_analyze)

    b = sub.add_parser("build", help="build an optimized deck from a card-pool JSON")
    b.add_argument("pool", help="path to card-pool JSON")
    b.add_argument("--field", help="path to meta-field JSON file")
    b.add_argument("--deck-size", type=int, default=DEFAULT_DECK_SIZE)
    b.add_argument("--sideboard-size", type=int, default=15)
    b.add_argument("--max-copies", type=int, default=4)
    b.add_argument("--land-budget", type=int, default=24)
    b.add_argument("--archetype", default=None)
    b.add_argument("--must-include", nargs="*", default=[])
    b.add_argument("--banned", nargs="*", default=[])
    b.add_argument("--iter", type=int, default=60)
    b.set_defaults(func=cmd_build)

    c = sub.add_parser("consistency", help="print land-drop + mulligan math for a deck")
    c.add_argument("deck", help="path to deck JSON file")
    c.set_defaults(func=cmd_consistency)

    cr = sub.add_parser("crawl", help="run the knowledge crawl pipeline")
    cr.add_argument("--dry-run", action="store_true")
    cr.add_argument("--news-only", action="store_true")
    cr.add_argument("--keywords", nargs="+", default=DEFAULT_KEYWORDS)
    cr.set_defaults(func=cmd_crawl)

    k = sub.add_parser("kb", help="query SECOND-KNOWLEDGE-BRAIN.md")
    k.add_argument("--keywords", nargs="+", default=DEFAULT_KEYWORDS)
    k.add_argument("--top", type=int, default=5)
    k.set_defaults(func=cmd_kb)

    d = sub.add_parser("demo", help="run a self-contained demo")
    d.add_argument("--archetype", default="aggro", choices=("aggro", "control"))
    d.add_argument("--lang", default="en", choices=("en", "vi"))
    d.set_defaults(func=cmd_demo)
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    configure_logging()
    log = get_logger("cli")
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except KeyboardInterrupt:
        log.warning("interrupted by user")
        return 130
    except FileNotFoundError as ex:
        print(f"error: file not found: {ex.filename}", file=sys.stderr)
        return 2
    except Exception as ex:  # noqa: BLE001 - top-level CLI safety net
        log.error("command failed: %s", ex)
        print(f"error: {ex}", file=sys.stderr)
        return 1


__all__ = ["main", "build_parser", "load_deck", "load_field"]