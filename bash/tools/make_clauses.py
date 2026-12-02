#!/usr/bin/env python3
# python-kind: script
"""Write the clause manifests of the golden tests.

Usage:
    python3 -B -m tools.make_clauses

Each file in tools/clauses/ defines CLAUSES, a list of (rule ID, 0, what
the clause says, pass case, fail case). Clauses are numbered in the
order the files and rows appear. A case is the name of a file, without
`.sh`, in testdata/golden/BSH-<ID>/pass or /fail. The manifest of each
rule is written to testdata/golden/BSH-<ID>/clauses.txt, one clause per
line, tab-separated: id, description, pass case, fail case.

A rule that a file named v2_*.py writes again uses only the clauses of
those files (decision 010). A sample that none of its clauses names
proves nothing, and is reported.

Exit codes:
    0  every manifest was written.
    1  a case does not exist, or a sample proves no clause.
"""

from __future__ import annotations

from collections import defaultdict
import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
CLAUSES_DIR = ROOT / "tools" / "clauses"
GOLDEN = ROOT / "testdata" / "golden"
PREFIX = "BSH-"
SUFFIX = ".sh"
MANIFEST = "clauses.txt"
NEWLINE = "\n"
ENCODING = "utf-8"
REWRITTEN = "v2_"
PASS = "pass"
FAIL = "fail"
EXIT_OK = 0
EXIT_PROBLEM = 1


def load_tables() -> list[tuple[str, list[tuple[object, ...]]]]:
    """Read the clause tables, in file order.

    Returns:
        The file name and the rows of each table.
    """
    tables: list[tuple[str, list[tuple[object, ...]]]] = []
    for path in sorted(CLAUSES_DIR.glob("*.py")):
        spec = importlib.util.spec_from_file_location("clauses", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        tables.append((path.name, module.CLAUSES))
    return tables


def clauses_by_rule() -> tuple[dict[str, list[tuple[object, ...]]],
                               set[str]]:
    """Number the clauses of each rule in the order they appear.

    A rule that a version 2 table writes again uses only those tables.

    Returns:
        The clauses of each rule, and the rules written again.
    """
    tables = load_tables()
    rewritten = set()
    for name, rows in tables:
        if name.startswith(REWRITTEN):
            rewritten.update(row[0] for row in rows)
    by_rule: dict[str, list[tuple[object, ...]]] = defaultdict(list)
    for name, rows in tables:
        for short, _, text, positive, negative in rows:
            if short in rewritten and not name.startswith(REWRITTEN):
                continue
            number = len(by_rule[short]) + 1
            by_rule[short].append((number, text, positive, negative))
    return by_rule, rewritten


def missing_cases(folder: Path, short: str, number: int,
                  cases: tuple[str, str]) -> list[str]:
    """List the cases of a clause that do not exist.

    Args:
        folder: The folder of the golden samples of the rule.
        short: The short identifier of the rule.
        number: The number of the clause.
        cases: The names of the passing and the failing case.

    Returns:
        A sentence for each missing case.
    """
    kinds = ((PASS, cases[0]), (FAIL, cases[1]))
    return [f"{short}.c{number}: no {kind} case called {name}"
            for kind, name in kinds
            if not (folder / kind / (name + SUFFIX)).exists()]


def write_manifest(short: str,
                   clauses: list[tuple[object, ...]]) -> list[str]:
    """Write the manifest of one rule.

    Args:
        short: The short identifier of the rule.
        clauses: The numbered clauses of the rule.

    Returns:
        A sentence for each case that does not exist.
    """
    folder = GOLDEN / (PREFIX + short)
    problems: list[str] = []
    lines = []
    for number, text, positive, negative in clauses:
        problems += missing_cases(folder, short, number,
                                  (positive, negative))
        lines.append(f"{short}.c{number}\t{text}\t{positive}\t{negative}")
    with (folder / MANIFEST).open(
            "w", encoding=ENCODING, newline=NEWLINE) as handle:
        handle.write(NEWLINE.join(lines) + NEWLINE)
    return problems


def sample_names(short: str) -> list[tuple[str, str]]:
    """List the golden samples of a rule.

    Args:
        short: The short identifier of the rule.

    Returns:
        The kind and the name of each sample, passing ones first.
    """
    found: list[tuple[str, str]] = []
    for kind in (PASS, FAIL):
        folder = GOLDEN / (PREFIX + short) / kind
        found.extend((kind, path.stem)
                     for path in sorted(folder.glob("*" + SUFFIX)))
    return found


def unused_samples(short: str,
                   clauses: list[tuple[object, ...]]) -> list[str]:
    """List the samples of a rewritten rule that no clause names.

    Args:
        short: The short identifier of the rule.
        clauses: The numbered clauses of the rule.

    Returns:
        A sentence for each such sample.
    """
    used = set()
    for _, _, positive, negative in clauses:
        used.update({(PASS, positive), (FAIL, negative)})
    return [f"{short}: the {kind} sample {name} proves no clause"
            for kind, name in sample_names(short)
            if (kind, name) not in used]


def main() -> int:
    """Write every manifest and report the problems.

    Returns:
        The exit code.
    """
    by_rule, rewritten = clauses_by_rule()
    problems: list[str] = []
    for short, clauses in sorted(by_rule.items()):
        problems += write_manifest(short, clauses)
    for short in sorted(rewritten):
        problems += unused_samples(short, by_rule[short])
    for problem in problems:
        print(problem)
    total = sum(len(clauses) for clauses in by_rule.values())
    print(f"{len(by_rule)} rules, {total} clauses, "
          f"{len(problems)} problems")
    return EXIT_PROBLEM if problems else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
