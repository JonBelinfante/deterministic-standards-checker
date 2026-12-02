#!/usr/bin/env python3
# python-kind: script
"""Write the verdict snapshots of the hand-written sets.

Usage:
    python3 -B -m tools.snapshot

For each set in tests/data/ the tool writes verdicts.txt: every rule's
findings for every file of the set. The snapshots are the reviewed
behaviour of the checker on awkward input. Each was reviewed before it
was kept, so a change shows up as a failing test, not as silent drift.
Refresh them after an intended change, and read the difference.

Exit codes:
    0  the snapshots were written.
"""

from __future__ import annotations

from pathlib import Path
import sys

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.registry import all_rules
from bashcheck.sources import load

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "tests" / "data"
ENCODING = "utf-8"
NEWLINE = "\n"
SUFFIX = ".sh"
PREFIX = "BSH-"
EXIT_OK = 0
# The awkward files are fragments and formatting traps, not whole
# scripts, so only the families that judge formatting and syntax are
# recorded. The other families are covered by their golden cases and
# unit tests.
FAMILIES = ("PRS", "WSP", "FMT", "LAY", "BAN", "QUO")
SETS = ["layout", "cases", "quoting", "quoting2", "bans", "whitespace"]


def snapshot(folder: Path | str) -> str:
    """Record the findings of the families for every file of a set.

    Args:
        folder: The folder of the set.

    Returns:
        One line for each file, in the order of the names.
    """
    folder = Path(folder)
    orchestrator = Orchestrator(Catalogue.load(), all_rules(),
                                Thresholds())
    lines = []
    for path in sorted(folder.glob("*" + SUFFIX)):
        verdict = orchestrator.check(load(str(folder), [str(path)]))
        found = " ".join(
            f"{item.rule.replace(PREFIX, '')}@{item.line}:{item.column}"
            for item in verdict.files[0].findings
            if item.rule.split("-")[1] in FAMILIES)
        lines.append(f"{path.stem}: {found}")
    return NEWLINE.join(lines) + NEWLINE


def main() -> int:
    """Write the snapshot of every set.

    Returns:
        The exit code.
    """
    for name in SETS:
        folder = DATA / name
        with (folder / "verdicts.txt").open(
                "w", encoding=ENCODING, newline=NEWLINE) as handle:
            handle.write(snapshot(folder))
        print("wrote", name)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
