# python-kind: library
"""The checker judged by its own standard (PRD AC14).

`findings` runs every rule on the code of the checker, its tools and its
tests. `python3.12 -B -m tools.record own-standard` records the count of
findings for each file and rule in
`testdata/own_standard_baseline.json`. The test holds the code to that
record: it may not get worse, and an improvement must be recorded, so
the record shrinks to empty (delivery plan, task A-6).
"""

__all__ = ["BASELINE", "FOLDERS", "findings", "judged", "record"]

import json
from pathlib import Path

from pythoncheck import catalogue, deadline, sources
from pythoncheck.orchestrator import Orchestrator
from pythoncheck.rules import registry

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "testdata" / "own_standard_baseline.json"
FOLDERS = ("pythoncheck", "tools", "tests")
SKIPPED = frozenset({"__pycache__"})


def judged(root: Path = ROOT) -> list[object]:
    """List the files of the checker, as paths relative to the root.

    Args:
        root: The root folder.

    Returns:
        The files of the checker, as paths relative to the root.
    """
    found: list[str] = []
    for folder in FOLDERS:
        paths = sorted((root / folder).rglob("*.py"))
        found.extend(
            path.relative_to(root).as_posix()
            for path in paths
            if not SKIPPED & set(path.parts)
        )
    return found


def findings(root: Path = ROOT) -> dict[str, object]:
    """Count the findings for each file and rule.

    Args:
        root: The folder that holds the three code folders.

    Returns:
        A dictionary of path to a dictionary of rule to count, with only
        the files that have findings.
    """
    loaded = sources.load(root, judged(root))
    rules = registry.all_rules()
    orchestrator = Orchestrator(
        catalogue.Catalogue.load(), rules, deadline.factory()
    )
    counts: dict[str, object] = {}
    for result in orchestrator.check(loaded):
        for report in result.reports:
            per_file = counts.setdefault(result.path, {})
            per_file[report.rule] = per_file.get(report.rule, 0) + 1
    return counts


def record() -> None:
    """Write the baseline from the findings of now."""
    text = json.dumps(findings(), indent=2, sort_keys=True) + "\n"
    BASELINE.write_text(text, encoding="utf-8")
