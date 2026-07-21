"""tcg_deck_optimizer - production-grade TCG/CCG deck building & metagame analysis engine.

This package implements the analytical core behind the
`tcg-ccg-deck-building-optimization` Claude Code skill. It is fully runnable
offline (pure-Python) and integrates with the self-improving knowledge crawl
pipeline that maintains SECOND-KNOWLEDGE-BRAIN.md.

Public modules:
    hypergeometric   - draw-probability math
    mana_curve       - mana curve scoring & optimization
    card_eval        - vanilla test / synergy / meta-value card evaluation
    archetype        - archetype classification & curves
    matchup          - matchup matrix & expected field win-rate
    mulligan         - mulligan decision solver
    deck_builder     - greedy + local-search deck optimizer
    knowledge_base   - SECOND-KNOWLEDGE-BRAIN.md reader/append
    crawler          - ArXiv / Semantic Scholar / RSS crawl pipeline
    report           - markdown report assembly
    cli              - command-line interface
"""

from .__about__ import (
    __title__,
    __version__,
    __author__,
    __license__,
)

__all__ = [
    "__title__",
    "__version__",
    "__author__",
    "__license__",
]