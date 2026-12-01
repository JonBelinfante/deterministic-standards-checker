#!/usr/bin/env python3
# python-kind: script
"""Write the clause manifests of the golden tests (T0-5.

Test strategy, section 1).

Usage:
    python3.12 -B -m tools.make_clauses

Each file in tools/clauses/ defines CLAUSES, a list of (rule ID, 0, what
the clause says, pass case, fail case). A case is the name of a sample,
without `.py`, in testdata/golden/PYT-<ID>/pass or /fail. Clauses are
numbered in the order the files and rows appear. The manifest of each
rule is written to testdata/golden/PYT-<ID>/clauses.txt, one clause per
line, tab-separated: id, description, pass case, fail case.

Exit codes:
    0  every manifest was written.
    1  a case does not exist, or a sample proves no clause; nothing was written.
"""

from collections import defaultdict
import glob
import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAUSES_DIR = os.path.join(ROOT, "tools", "clauses")
GOLDEN = os.path.join(ROOT, "testdata", "golden")
PREFIX = "PYT-"
SUFFIX = ".py"


def load_clauses(clauses_dir: str = CLAUSES_DIR) -> dict[
    str, list[tuple[object, ...]]
]:
    """The clauses of each rule.

    Numbered from 1 in the order the files and rows appear.

    Args:
        clauses_dir: The clauses dir.

    Returns:
        The clauses, by rule.
    """
    by_rule: dict[str, list[tuple[object, ...]]] = defaultdict(list)
    for path in sorted(glob.glob(os.path.join(clauses_dir, "*.py"))):
        spec = importlib.util.spec_from_file_location("clauses", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for short, _, text, positive, negative in module.CLAUSES:
            by_rule[short].append(
                (len(by_rule[short]) + 1, text, positive, negative)
            )
    return dict(by_rule)


def render(golden: str = GOLDEN, clauses_dir: str = CLAUSES_DIR) -> tuple[
    dict[str, str], list[str]
]:
    """The manifest text for each rule, and the problems found.

    Nothing is written.

    Args:
        golden: The golden.
        clauses_dir: The clauses dir.

    Returns:
        The manifest text for each rule, and the problems found.
    """
    problems: list[str] = []
    manifests: dict[str, str] = {}
    for short, clauses in sorted(load_clauses(clauses_dir).items()):
        folder = os.path.join(golden, PREFIX + short)
        lines = []
        for number, text, positive, negative in clauses:
            problems += missing_samples(
                folder, short, number, positive, negative
            )
            lines.append(f"{short}.c{number}\t{text}\t{positive}\t{negative}")
        manifests[os.path.join(folder, "clauses.txt")] = "\n".join(
            lines
        ) + "\n"
        problems += unused_samples(folder, short, clauses)
    return manifests, problems


def missing_samples(folder: str, short: str, number: int, positive: str, negative: str) -> list[str]:
    """List the clauses that name a sample that is missing.

    Each sample that a clause names must exist.

    Args:
        folder: The folder.
        short: The short.
        number: The number.
        positive: The positive.
        negative: The negative.

    Returns:
        A sentence for each missing sample.
    """
    return [
        f"{short}.c{number}: no {kind} sample called {name}"
        for kind, name in (("pass", positive), ("fail", negative))
        if not os.path.exists(os.path.join(folder, kind, name + SUFFIX))
    ]


def unused_samples(folder: str, short: str, clauses: list[object]) -> list[
    str
]:
    """List the samples that no clause names.

    Args:
        folder: The folder.
        short: The short.
        clauses: The clauses.

    Returns:
        A sentence for each such sample.
    """
    used = set()
    for _, _, positive, negative in clauses:
        used.update({("pass", positive), ("fail", negative)})
    found = []
    for kind in ("pass", "fail"):
        for path in sorted(
            glob.glob(os.path.join(folder, kind, "*" + SUFFIX))
        ):
            name = os.path.basename(path)[: -len(SUFFIX)]
            if (kind, name) not in used:
                found.append(
                    f"{short}: the {kind} sample {name} proves no clause"
                )
    return found


def main() -> int:
    manifests, problems = render()
    if problems:
        for problem in problems:
            print(problem)
        print(f"{len(problems)} problems; nothing written")
        return 1
    for path, text in manifests.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    print(f"{len(manifests)} rules written, {sum(manifest.count(chr(10)) for manifest in manifests.values())} clauses")
    return 0


if __name__ == "__main__":
    sys.exit(main())
