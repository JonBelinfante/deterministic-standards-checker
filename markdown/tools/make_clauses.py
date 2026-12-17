#!/usr/bin/env python3
# python-kind: script
"""Write the clause manifests of the golden tests.

Usage:
    python3.12 -B -m tools.make_clauses

Each file in tools/clauses/ defines CLAUSES, a list of (short rule ID,
0, what the clause says, pass case, fail case). A case is the name of a
sample, without its `.md` suffix, and the sample is a file directly in
the rule's `pass` or `fail` folder. The manifest of each rule is written
to testdata/golden/MKD-<ID>/clauses.txt, one clause per line,
tab-separated: id, description, pass case, fail case.

Exit codes:
    0  every manifest was written.
    1  a case names a sample that does not exist. Nothing was written.
"""

from collections import defaultdict
import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
CLAUSES_DIR = ROOT / "tools" / "clauses"
GOLDEN = ROOT / "testdata" / "golden"
PREFIX = "MKD-"
SUFFIX = ".md"
EXIT_OK = 0
EXIT_MISSING = 1

type Clause = tuple[int, str, str, str]


def load_clauses(folder: Path = CLAUSES_DIR) -> dict[str, list[Clause]]:
    """Read the clauses of each rule.

    Args:
        folder: The folder of the clause files.

    Returns:
        The clauses by short rule ID, numbered from 1 in the order the
        files and rows appear.
    """
    by_rule: dict[str, list[Clause]] = defaultdict(list)
    for path in sorted(folder.glob("*.py")):
        spec = importlib.util.spec_from_file_location("clauses", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for short, _, text, positive, negative in module.CLAUSES:
            number = len(by_rule[short]) + 1
            by_rule[short].append((number, text, positive, negative))
    return dict(by_rule)


def is_sample(folder: Path, name: str) -> bool:
    """Say whether a folder holds a sample of exactly this name.

    The folder is listed, so the answer does not depend on whether the
    file system tells letter cases apart, and a name that leads into
    another folder is never a sample.

    Args:
        folder: The `pass` or `fail` folder of one rule.
        name: The name of the sample, with its suffix.

    Returns:
        True when a file of that name is directly in the folder.
    """
    if not folder.is_dir():
        return False
    return any(
        path.name == name and path.is_file() for path in folder.iterdir()
    )


def missing(short: str, clauses: list[Clause]) -> list[str]:
    """List the samples that one rule's clauses name and do not exist.

    Args:
        short: The short rule ID.
        clauses: The rule's clauses.

    Returns:
        The missing samples, as paths inside the golden folder.
    """
    found = []
    for _, _, positive, negative in clauses:
        for kind, case in (("pass", positive), ("fail", negative)):
            folder = f"{PREFIX}{short}/{kind}"
            name = f"{case}{SUFFIX}"
            if not is_sample(GOLDEN / folder, name):
                found.append(f"{folder}/{name}")
    return found


def manifest(clauses: list[Clause]) -> str:
    """Write the text of one rule's manifest.

    Args:
        clauses: The rule's clauses.

    Returns:
        One tab-separated line for each clause.
    """
    return "".join(
        "\t".join(str(field) for field in clause) + "\n" for clause in clauses
    )


def main() -> int:
    """Write every manifest, or none.

    Returns:
        The exit code.
    """
    by_rule = load_clauses(CLAUSES_DIR)
    found = []
    for short, clauses in by_rule.items():
        found += missing(short, clauses)
    for name in found:
        print(f"missing sample: {name}", file=sys.stderr)
    if found:
        return EXIT_MISSING
    for short, clauses in by_rule.items():
        path = GOLDEN / f"{PREFIX}{short}" / "clauses.txt"
        path.write_text(manifest(clauses), encoding="utf-8")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
