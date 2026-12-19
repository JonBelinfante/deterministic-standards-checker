#!/usr/bin/env python3
# python-kind: script
"""Check that a rule's golden samples are complete and well formed.

Usage:
    python3 -B -m tools.agent_tools.golden_lint FLAVOUR RULE-ID...
        [--root DIR]

With --root, the samples of another checkout are checked, such as an
agent's worktree.

No checker is run, so this works before the rule's code exists. It reads
clauses.txt, so run the flavour's `make py-clauses` first. The answer is
JSON on standard output.

Exit codes:
    0  every rule's samples are well formed.
    1  at least one problem was found.
    2  an unknown flavour, or a rule identifier that is not its own.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path
import re
import sys

from tools.agent_tools import common, golden

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
FIELDS = 4
PASS_FIELD = 2
FAIL_FIELD = 3
FAIL = "fail"
TAB = "\t"
POSITION = re.compile(r"([1-9]\d*):([1-9]\d*)")


def _clause_problems(
    folder: Path, found: list[golden.Sample]
) -> list[str]:
    manifest = folder / "clauses.txt"
    if not manifest.is_file():
        return ["no clauses.txt"]
    problems: list[str] = []
    named: set[str] = set()
    for line in manifest.read_text(encoding=ENCODING).splitlines():
        fields = line.split(TAB)
        if len(fields) != FIELDS:
            problems.append(f"clauses.txt: not four fields: {line}")
            continue
        named.add(f"pass/{fields[PASS_FIELD]}")
        named.add(f"fail/{fields[FAIL_FIELD]}")
    have = {f"{item.kind}/{item.path.stem}" for item in found}
    problems += [f"{name}: named by a clause but missing"
                 for name in named - have]
    problems += [f"{name}: belongs to no clause" for name in have - named]
    return problems


def _position_problem(word: str, lines: list[bytes]) -> str:
    match = POSITION.fullmatch(word)
    if not match:
        return f"{word} is not line:column"
    line, column = int(match.group(1)), int(match.group(2))
    if line > max(len(lines), 1):
        return f"{word} is after the last line"
    width = len(lines[line - 1]) if lines else 0
    if column > width + 1:
        return f"{word} is after the end of its line"
    return ""


def _expected_problems(sample: golden.Sample) -> list[str]:
    path = sample.path.with_suffix(".expected")
    if not path.is_file():
        return [f"{sample.name}: no .expected file"]
    words = path.read_text(encoding=ENCODING).split()
    if bool(words) != (sample.kind == FAIL):
        wanted = "at least one finding" if sample.kind == FAIL else "nothing"
        return [f"{sample.name}: .expected must record {wanted}"]
    lines = sample.path.read_bytes().splitlines()
    found = [_position_problem(word, lines) for word in words]
    return [f"{sample.name}: {problem}" for problem in found if problem]


def _rule_problems(
    root: Path, flavour: common.Flavour, rule: str
) -> list[str]:
    folder = golden.folder_of(root, flavour, rule)
    found = golden.samples(folder, flavour)
    problems = _clause_problems(folder, found)
    for sample in found:
        if flavour.positions:
            problems += _expected_problems(sample)
    return sorted(problems)


def main(argv: Sequence[str] | None = None) -> int:
    """Check the rules that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    flavours = common.load_flavours()
    parser = argparse.ArgumentParser(
        prog="golden_lint", description="Check golden samples."
    )
    parser.add_argument("flavour", choices=sorted(flavours))
    parser.add_argument("rules", nargs="+", metavar="RULE-ID")
    parser.add_argument("--root", type=Path, default=ROOT, metavar="DIR")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    flavour = flavours[arguments.flavour]
    try:
        results = [
            {"rule": rule, "problems": _rule_problems(
                arguments.root.resolve(), flavour, rule
            )}
            for rule in sorted(set(arguments.rules))
        ]
    except common.UsageError as error:
        print(f"golden_lint: {error}", file=sys.stderr)
        return EXIT_USAGE
    passed = not any(result["problems"] for result in results)
    sys.stdout.write(common.render({"passed": passed, "rules": results}))
    return EXIT_OK if passed else EXIT_FAILED


if __name__ == "__main__":
    sys.exit(main())
