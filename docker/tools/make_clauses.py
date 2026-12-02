#!/usr/bin/env python3
# python-kind: script
"""Write the clause manifests of the golden tests.

The test strategy describes them in section 1.

Usage:
    python3 -B -m tools.make_clauses

Each file in tools/clauses/ defines CLAUSES, a list of (rule ID, 0, what
the clause says, pass case, fail case). A case is the name of a sample,
without `.Dockerfile`, in testdata/golden/DKF-<ID>/pass or /fail.
Clauses are numbered in the order the files and rows appear. The
manifest of each rule is written to
testdata/golden/DKF-<ID>/clauses.txt, one clause per line,
tab-separated: id, description, pass case, fail case.

Exit codes:
    0  every manifest was written.
    1  a case does not exist, or a sample proves no clause. Nothing was
       written.
"""

from __future__ import annotations

from collections import defaultdict
import importlib.util
from pathlib import Path
import sys

PASS = "pass"
FAIL = "fail"
ROOT = Path(__file__).resolve().parent.parent
CLAUSES_DIR = ROOT / "tools" / "clauses"
GOLDEN = ROOT / "testdata" / "golden"
PREFIX = "DKF-"
SUFFIX = ".Dockerfile"
MANIFEST = "clauses.txt"
NEWLINE = "\n"
ENCODING = "utf-8"


def load_clauses(
    clauses_dir: Path | str = CLAUSES_DIR,
) -> dict[str, list[tuple[object, ...]]]:
    """Read the clauses of each rule.

    Numbered from 1 in the order the files and rows appear.

    Args:
        clauses_dir: The folder of the clause files.

    Returns:
        The clauses, by rule.
    """
    by_rule: dict[str, list[tuple[object, ...]]] = defaultdict(list)
    for path in sorted(Path(clauses_dir).glob("*.py")):
        spec = importlib.util.spec_from_file_location("clauses", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for short, _, text, positive, negative in module.CLAUSES:
            number = len(by_rule[short]) + 1
            by_rule[short].append((number, text, positive, negative))
    return dict(by_rule)


def render(
    golden: Path | str = GOLDEN, clauses_dir: Path | str = CLAUSES_DIR
) -> tuple[dict[str, str], list[str]]:
    """Make the manifest text for each rule, and find the problems.

    Nothing is written.

    Args:
        golden: The folder of the golden samples.
        clauses_dir: The folder of the clause files.

    Returns:
        The manifest text for each rule, and the problems found.
    """
    problems: list[str] = []
    manifests: dict[str, str] = {}
    for short, clauses in sorted(load_clauses(clauses_dir).items()):
        folder = Path(golden) / (PREFIX + short)
        lines = []
        for number, text, positive, negative in clauses:
            problems += missing_samples(
                folder, short, number, (positive, negative)
            )
            lines.append(f"{short}.c{number}\t{text}\t{positive}\t{negative}")
        manifests[str(folder / MANIFEST)] = NEWLINE.join(lines) + NEWLINE
        problems += unused_samples(folder, short, clauses)
    return manifests, problems


def missing_samples(
    folder: Path | str, short: str, number: int, samples: tuple[str, str]
) -> list[str]:
    """List the clauses that name a sample that is missing.

    Each sample that a clause names must exist.

    Args:
        folder: The folder of the golden samples of the rule.
        short: The short identifier of the rule.
        number: The number of the clause.
        samples: The names of the passing and the failing sample.

    Returns:
        A sentence for each missing sample.
    """
    kinds = ((PASS, samples[0]), (FAIL, samples[1]))
    return [
        f"{short}.c{number}: no {kind} sample called {name}"
        for kind, name in kinds
        if not (Path(folder) / kind / (name + SUFFIX)).exists()
    ]


def sample_names(folder: Path | str) -> list[tuple[str, str]]:
    """List the golden samples of a rule.

    Args:
        folder: The folder of the golden samples of the rule.

    Returns:
        The kind and the name of each sample, passing ones first.
    """
    found: list[tuple[str, str]] = []
    for kind in (PASS, FAIL):
        paths = sorted((Path(folder) / kind).glob("*" + SUFFIX))
        found.extend((kind, path.stem) for path in paths)
    return found


def unused_samples(
    folder: Path | str, short: str, clauses: list[tuple[object, ...]]
) -> list[str]:
    """List the samples that no clause names.

    Args:
        folder: The folder of the golden samples of the rule.
        short: The short identifier of the rule.
        clauses: The clauses of the rule.

    Returns:
        A sentence for each such sample.
    """
    used = set()
    for _, _, positive, negative in clauses:
        used.update({(PASS, positive), (FAIL, negative)})
    return [
        f"{short}: the {kind} sample {name} proves no clause"
        for kind, name in sample_names(folder)
        if (kind, name) not in used
    ]


def main() -> int:
    """Write the manifests, or list the problems and write nothing.

    Returns:
        The exit code.
    """
    manifests, problems = render()
    if problems:
        print(NEWLINE.join(problems))
        print(f"{len(problems)} problems; nothing written")
        return 1
    for path, text in manifests.items():
        with Path(path).open("w", encoding=ENCODING, newline=NEWLINE) as out:
            out.write(text)
    total = sum(text.count(NEWLINE) for text in manifests.values())
    print(f"{len(manifests)} rules written, {total} clauses")
    return 0


if __name__ == "__main__":
    sys.exit(main())
