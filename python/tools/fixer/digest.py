#!/usr/bin/env python3
# python-kind: script
"""Print the findings of the Python checker in a compact form.

Usage:
    python3.12 -B -m tools.fixer.digest [--root DIR] [--summary] [--all]
        [--rules RULE,RULE] FILE...

File names are relative to --root (default: the current folder). By
default each file lists its rules and lines, and what each rule found
and its fix are printed once. --summary counts by rule and by file.
--all removes the limits on long lists. --rules keeps only those rules,
such as LAY-005. The checker used is dist/pythoncheck.pyz: build it with
`make py-build`.

Exit codes:
    0  the findings were printed.
    1  the checker did not give a verdict.
    2  the arguments were not valid.
"""

import argparse
import collections
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
import re
import sys

from tools.fixer import common

CHECKER = Path(__file__).resolve().parents[2] / "dist" / "pythoncheck.pyz"
HEAD = re.compile(r"^(\S+?):(\d+):\d+\s+PYT-([A-Z]+-\d+)")
FOUND = "  Found: "
FIX = "  Fix: "
FILES_SHOWN = 12
ROWS_SHOWN = 60
LINES_SHOWN = 15
TAIL = 2000
EXIT_OK = 0
EXIT_NO_VERDICT = 1
VERDICTS = (0, 1)
STORE = "store_true"


@dataclass
class _Finding:
    """One finding of the checker."""

    file: str
    line: int
    rule: str
    found: str = ""
    fix: str = ""


def _parse(output: str) -> list[_Finding]:
    # Read the text verdict of the checker.
    findings: list[_Finding] = []
    for line in output.split(common.NEWLINE):
        hit = HEAD.match(line)
        if hit:
            name, number, rule = hit.groups()
            findings.append(_Finding(name, int(number), rule))
        elif findings and line.startswith(FOUND):
            findings[-1].found = line.removeprefix(FOUND)
        elif findings and line.startswith(FIX):
            findings[-1].fix = line.removeprefix(FIX)
    return findings


def _check(root: str, files: Sequence[str]) -> list[_Finding]:
    # Run the checker on the files.
    done = common.run((sys.executable, "-B", str(CHECKER), "check",
                       "--root", root, *files))
    if done.returncode not in VERDICTS:
        message = done.stdout[-TAIL:] + done.stderr[-TAIL:]
        raise common.FixerError(message)
    return _parse(done.stdout)


def _summary(rows: list[_Finding], *, everything: bool) -> list[str]:
    # Count the findings by rule and by file.
    by_rule = collections.Counter(row.rule for row in rows)
    counts = ", ".join(f"{rule} {count}"
                       for rule, count in by_rule.most_common())
    ranked = collections.Counter(row.file for row in rows).most_common()
    shown = ranked if everything else ranked[:FILES_SHOWN]
    out = [f"rules: {counts}"]
    out.extend(f"{count:5} {name}" for name, count in shown)
    if len(ranked) > len(shown):
        out.append(f"      ... {len(ranked) - len(shown)} more files (--all)")
    return out


def _rule_row(rule: str, lines: list[str], *, everything: bool) -> str:
    # Show one rule of one file with its line numbers.
    shown = lines if everything else lines[:LINES_SHOWN]
    rest = len(lines) - len(shown)
    more = f" +{rest}" if rest else ""
    return f"  {rule}: {','.join(shown)}{more}"


def _detail(rows: list[_Finding], *, everything: bool) -> list[str]:
    # List each file's rules and lines, after a legend of the rules.
    legend: dict[str, str] = {}
    table: dict[str, dict[str, list[str]]] = {}
    for row in rows:
        legend.setdefault(row.rule, f"{row.found} -> {row.fix}")
        rules = table.setdefault(row.file, {})
        rules.setdefault(row.rule, []).append(str(row.line))
    out = [f"# {rule}: {legend[rule]}" for rule in sorted(legend)]
    printed, hidden = 0, 0
    for name in sorted(table):
        if not everything and printed >= ROWS_SHOWN:
            hidden += 1
            continue
        out.append(name)
        out.extend(_rule_row(rule, lines, everything=everything)
                   for rule, lines in sorted(table[name].items()))
        printed += len(table[name])
    if hidden:
        out.append(f"... {hidden} more files: name fewer files or rules, "
                   "or use --all")
    return out


def _arguments(argv: Sequence[str]) -> argparse.Namespace:
    # Read the command line.
    parser = argparse.ArgumentParser(prog="digest")
    parser.add_argument("--root", default=".")
    parser.add_argument("--summary", action=STORE)
    parser.add_argument("--all", action=STORE, dest="everything")
    parser.add_argument("--rules")
    parser.add_argument("files", nargs="+")
    return parser.parse_args(argv)


def _report(arguments: argparse.Namespace,
            rows: list[_Finding]) -> list[str]:
    # Filter the findings and lay them out as asked.
    if arguments.rules:
        only = set(arguments.rules.split(","))
        rows = [row for row in rows if row.rule in only]
    show = _summary if arguments.summary else _detail
    files = len({row.file for row in rows})
    return [*show(rows, everything=arguments.everything),
            f"total {len(rows)} in {files} files"]


def main(argv: Sequence[str] | None = None) -> int:
    """Check the files and print the digest.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    arguments = _arguments(sys.argv[1:] if argv is None else argv)
    try:
        rows = _check(arguments.root, arguments.files)
    except common.FixerError as problem:
        print(f"digest: no verdict: {problem}", file=sys.stderr)
        return EXIT_NO_VERDICT
    print(common.NEWLINE.join(_report(arguments, rows)))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
