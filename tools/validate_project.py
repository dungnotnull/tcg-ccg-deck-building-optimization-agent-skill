"""validate_project.py - Skill 196: tcg-ccg-deck-building-optimization

Validates the 8-File Contract plus the production engine package. Runs offline
and returns 0 only when every structural + import check passes.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

REQUIRED_FILES = [
    "CLAUDE.md", "PROJECT-detail.md", "PROJECT-DEVELOPMENT-PHASE-TRACKING.md",
    "README.md", "SECOND-KNOWLEDGE-BRAIN.md", "LICENSE",
    "requirements.txt", "pyproject.toml",
    "skills/main.md", "skills/sub-gather-requirements.md",
    "skills/sub-evidence-collector.md", "skills/sub-core-analysis.md",
    "skills/sub-knowledge-updater.md", "skills/sub-advisor.md",
    "tools/knowledge_updater.py", "tools/run_test_scenarios.py",
    "tools/test_knowledge_updater.py", "tools/validate_project.py",
    "tools/deck_cli.py",
    "tests/test-scenarios.md", "tests/TEST_RESULTS.md",
    "tcg_deck_optimizer/__init__.py", "tcg_deck_optimizer/cli.py",
]

REQUIRED_SUBSKILLS = {
    "sub-gather-requirements", "sub-evidence-collector", "sub-core-analysis",
    "sub-knowledge-updater", "sub-advisor",
}

GATES = ["U1", "U2", "U3", "U4", "U5", "U6", "G1", "G2", "G3", "G4"]
VERDICTS = ["Strong Deck", "Conditional (meta-call)", "Inconsistent Build", "Inconclusive"]


class Reporter:
    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0
        self.failures: list = []

    def check(self, cond: bool, label: str, detail: str = "") -> None:
        if cond:
            self.passed += 1
        else:
            self.failed += 1
            self.failures.append(f"{label}: {detail}")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def main() -> int:
    r = Reporter()

    # 1. Required files present
    for f in REQUIRED_FILES:
        r.check((ROOT / f).exists(), f"file present: {f}")

    # 2. Sub-skill set exactly matches
    skills = ROOT / "skills"
    subs = {p.stem for p in skills.glob("sub-*.md")}
    r.check(subs == REQUIRED_SUBSKILLS, "sub-skill set",
            f"got {subs} expected {REQUIRED_SUBSKILLS}")

    # 3. Frontmatter + sections in sub-skills
    fm = re.compile(r"^---\s*\n(.*?\n)---", re.S)
    for stem in REQUIRED_SUBSKILLS:
        sp = skills / f"{stem}.md"
        txt = read(sp)
        m = fm.search(txt)
        r.check(bool(m), f"{stem}: frontmatter")
        if m:
            r.check("name:" in m.group(1) and "description:" in m.group(1),
                    f"{stem}: name+description")
        for sec in ["Role & Persona", "Workflow", "Output Format", "Quality Gates"]:
            r.check(sec in txt, f"{stem}: section {sec}")

    # 4. main.md harness structure
    main_txt = read(skills / "main.md")
    for sec in ["Role & Persona", "Quality Gates", "Graceful Degradation",
                "Output Format", "Sub-skills Available"]:
        r.check(sec in main_txt, f"main.md: {sec}")
    r.check("Pre-Flight" in main_txt, "main.md: pre-flight language detection")
    r.check("LIMITATION" in main_txt.upper(), "main.md: limitation banner")
    r.check("Language Detection" in main_txt or "language" in main_txt.lower(),
            "main.md: language detection")
    for g in GATES:
        r.check(g in main_txt, f"main.md: gate {g}")
    adv_txt = read(skills / "sub-advisor.md")
    for v in VERDICTS:
        r.check(v in adv_txt or v in main_txt, f"verdict {v} present")

    # 5. Knowledge base
    brain = read(ROOT / "SECOND-KNOWLEDGE-BRAIN.md")
    r.check("Tier 1" in brain and "Tier 4" in brain, "brain: evidence tiers")
    dois = re.findall(r"10\.\d{4,9}/[^\s|]+", brain)
    r.check(len(dois) >= 2, "brain: >=2 DOI references", f"found {len(dois)}")
    r.check("## 1. Core Concepts" in brain, "brain: section 1")
    r.check("## 4. Authoritative Data Sources" in brain, "brain: section 4")
    r.check("## 6. Self-Update Protocol" in brain, "brain: section 6")
    r.check("## 7. Knowledge Update Log" in brain, "brain: section 7")

    # 6. test-scenarios.md
    sc = read(ROOT / "tests" / "test-scenarios.md")
    r.check(sc.count("Scenario") >= 5, "scenarios: >=5")
    r.check("degraded" in sc.lower(), "scenarios: degraded case")
    r.check("comparison" in sc.lower() or "conflict" in sc.lower(),
            "scenarios: comparison/conflict case")
    for g in ["G1", "G2", "G3"]:
        r.check(g in sc, f"scenarios: gate {g} referenced")

    # 7. Python package imports cleanly
    try:
        import tcg_deck_optimizer  # noqa: F401
        from tcg_deck_optimizer import (config, models, hypergeometric,
            mana_curve, card_eval, archetype, matchup, mulligan,
            deck_builder, knowledge_base, crawler, report, analyzer,
            cli, pool_examples)
        r.check(True, "package: imports")
    except Exception as ex:  # noqa: BLE001
        r.check(False, "package: imports", str(ex))

    # 8. Engine math sanity (deterministic, offline)
    try:
        from tcg_deck_optimizer import hypergeometric as hg
        p = hg.p_at_least_one(4, 60, 7)
        r.check(0.39 < p < 0.41, "hypergeometric: P(>=1 of 4 in 7)",
                f"got {p}")
        r.check(0.0 <= hg.consistency_score(24, 60) <= 100.0,
                "consistency_score range")
    except Exception as ex:  # noqa: BLE001
        r.check(False, "engine math", str(ex))

    # 9. CLI exposes required subcommands
    try:
        from tcg_deck_optimizer.cli import build_parser
        parser = build_parser()
        actions = {a for a in parser._subparsers._group_actions[0].choices}  # noqa: SLF001
        for cmd in ("analyze", "build", "consistency", "crawl", "kb", "demo"):
            r.check(cmd in actions, f"cli: subcommand {cmd}")
    except Exception as ex:  # noqa: BLE001
        r.check(False, "cli: subcommands", str(ex))

    # 10. PDPT + README + PROJECT-detail
    pdpt = read(ROOT / "PROJECT-DEVELOPMENT-PHASE-TRACKING.md")
    r.check("100%" in pdpt, "PDPT: 100% markers")
    r.check("Phase 5" in pdpt, "PDPT: Phase 5")
    readme = read(ROOT / "README.md")
    r.check("Usage" in readme, "README: usage")
    pd = read(ROOT / "PROJECT-detail.md")
    r.check("Idea (Vietnamese)" in pd, "PROJECT-detail: Idea (Vietnamese)")
    r.check("Harness Architecture" in pd, "PROJECT-detail: harness architecture")

    # 11. progress.json
    import json
    try:
        progress = json.loads((ROOT / "progression.json").read_text(encoding="utf-8"))
        r.check(str(progress.get("status", "")).lower() in ("complete", "done", "100%", "production ready"),
                "progression.json: status", str(progress.get("status")))
    except Exception as ex:  # noqa: BLE001
        r.check(False, "progression.json", str(ex))

    total = r.passed + r.failed
    print(f"[validate_project] {r.passed}/{total} checks passed")
    for f in r.failures:
        print(f"  - FAIL {f}")
    if r.failed:
        return 1
    print("[OK] 8-File Contract + production engine validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())