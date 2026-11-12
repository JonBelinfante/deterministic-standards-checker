"""Write tests/data/<set>/verdicts.txt: every rule's findings for every file of a hand-written set.

The snapshots are the reviewed behaviour of the checker on awkward input. Each was reviewed before being kept, so a change shows up as a failing test, not as silent drift.
Refresh after an intended change:  python3 -B -m tools.snapshot
"""
import glob
import os
import sys

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.registry import all_rules
from bashcheck.sources import load

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The awkward files are fragments and formatting traps, not whole scripts, so only the families that judge
# formatting and syntax are recorded; the other families are covered by their golden cases and unit tests.
FAMILIES = ("PRS", "WSP", "FMT", "LAY", "BAN", "QUO")
SETS = ["layout", "cases", "quoting", "quoting2", "bans", "whitespace"]


def snapshot(folder: str) -> str:
    orchestrator = Orchestrator(Catalogue.load(), all_rules(), Thresholds())
    lines = []
    for path in sorted(glob.glob(os.path.join(folder, "*.sh"))):
        file = orchestrator.check(load(folder, [path])).files[0]
        found = " ".join(f"{f.rule.replace('BSH-', '')}@{f.line}:{f.column}" for f in file.findings
                         if f.rule.split("-")[1] in FAMILIES)
        lines.append(f"{os.path.basename(path)[:-3]}: {found}")
    return "\n".join(lines) + "\n"


def main() -> int:
    for name in SETS:
        folder = os.path.join(ROOT, "tests", "data", name)
        with open(os.path.join(folder, "verdicts.txt"), "w", encoding="utf-8") as f:
            f.write(snapshot(folder))
        print("wrote", name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
