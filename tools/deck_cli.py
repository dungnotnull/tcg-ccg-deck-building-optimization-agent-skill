"""deck_cli.py - convenience launcher for the tcg_deck_optimizer CLI.

Equivalent to ``python -m tcg_deck_optimizer`` but kept as a standalone script
so it can be invoked from the repo without installing the package.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tcg_deck_optimizer.cli import main

if __name__ == "__main__":
    raise SystemExit(main())