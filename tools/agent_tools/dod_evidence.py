#!/usr/bin/env python3
# python-kind: script
"""Gather the evidence for a flavour's definition of done.

Usage:
    dod_evidence FLAVOUR

Run it as `python3 -B -m tools.agent_tools.dod_evidence`. It reads the
tables of docs/definition-of-done.md in the flavour's folder, runs each
command they name that is on a fixed list, once, and checks that each
file they cite exists. A command that is not on the list is reported
and never run. The document is not changed.

Exit codes:
    0  every command that was run passed, and every cited file exists.
    1  a command failed or a cited file is missing.
    2  an unknown flavour, or a document that cannot be read.
    3  a command could not be run, so there is no answer for it.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import contextlib
import io
import json
from pathlib import Path
import re
import sys

from tools.agent_tools import common, events, gate

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
SECONDS = 1800
DOCUMENT = "definition-of-done.md"
GATES = {
    "make py-test": "test",
    "make py-branch": "branch",
    "make py-run": "run",
    "make py-docs": "docs",
    "make py-build": "build",
    "python3 tools/complexity.py": "complexity",
}
# These have no gate, so only their exit code is read.
PLAIN = ("make py-reference", "make py-release")
PASSED = "passed"
PROBLEM = "problem"
COMMANDS = "commands"
QUOTED = re.compile(r"`([^`]+)`")
COMMAND = re.compile(r"^(make|python3?)\s")
FILE = re.compile(r"^[\w./-]+\.(py|yml)$")
TEST_MODULE = re.compile(r"^test_\w+$")


def _exists(folder: Path, name: str) -> bool:
    places = [
        folder / name, ROOT / name, folder / "tests" / name,
        folder / "plugin" / name,
        ROOT / "tools" / name, ROOT / ".github" / "workflows" / name,
    ]
    return any(place.is_file() for place in places)


def _cited(quoted: list[str]) -> set[str]:
    found = {name for name in quoted if FILE.match(name)}
    return found | {
        f"{name}.py" for name in quoted if TEST_MODULE.match(name)
    }


def _row(folder: Path, cells: dict[str, str]) -> dict[str, object]:
    quoted = QUOTED.findall(" ".join(cells.values()))
    known = {*GATES, *PLAIN}
    missing = [
        name for name in sorted(_cited(quoted)) if not _exists(folder, name)
    ]
    return {
        "row": next(iter(cells.values()), ""),
        "claims": cells.get("Status", cells.get("Result", "")),
        COMMANDS: sorted(known.intersection(quoted)),
        "not_run": sorted(
            text for text in set(quoted) - known if COMMAND.match(text)
        ),
        "missing": missing,
    }


def _through_gate(flavour: common.Flavour, name: str) -> dict[str, object]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = gate.main([flavour.name, name])
    if not out.getvalue():
        return {PASSED: False, PROBLEM: err.getvalue().strip()}
    (result,) = json.loads(out.getvalue())["gates"]
    return {**result, PASSED: code == EXIT_OK}


def _plain(flavour: common.Flavour, command: str) -> dict[str, object]:
    try:
        done = common.run(command.split(), ROOT / flavour.folder, SECONDS)
    except common.CannotRunError as error:
        return {PASSED: False, PROBLEM: str(error)}
    return {PASSED: done.code == EXIT_OK, "exit_code": done.code}


def _result(flavour: common.Flavour, command: str) -> dict[str, object]:
    with events.timed(ROOT, "dod_evidence", flavour=flavour.name,
                      command=command):
        if command in GATES:
            return _through_gate(flavour, GATES[command])
        return _plain(flavour, command)


def _rows(folder: Path) -> list[dict[str, object]]:
    path = folder / "docs" / DOCUMENT
    try:
        text = path.read_text(encoding=ENCODING)
    except OSError as error:
        message = f"cannot read {DOCUMENT}: {error.strerror}"
        raise common.UsageError(message) from error
    rows = []
    for table in common.tables(text):
        rows += [_row(folder, cells) for cells in table]
    if not rows:
        message = f"{DOCUMENT} has no tables"
        raise common.UsageError(message)
    return rows


def _report(flavour: common.Flavour) -> dict[str, object]:
    rows = _rows(ROOT / flavour.folder)
    named: set[str] = set()
    for row in rows:
        named.update(row[COMMANDS])
    commands = {name: _result(flavour, name) for name in sorted(named)}
    passed = all(result[PASSED] for result in commands.values())
    complete = not any(row["missing"] for row in rows)
    return {COMMANDS: commands, "rows": rows, PASSED: passed and complete}


def _exit_code(report: dict[str, object]) -> int:
    results = report[COMMANDS].values()
    if any(PROBLEM in result for result in results):
        return EXIT_CANNOT
    return EXIT_OK if report[PASSED] else EXIT_FAILED


def main(argv: Sequence[str] | None = None) -> int:
    """Gather the evidence for one flavour.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    flavours = common.load_flavours()
    parser = argparse.ArgumentParser(
        prog="dod_evidence", description="Gather definition-of-done evidence."
    )
    parser.add_argument("flavour", choices=sorted(flavours))
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        report = _report(flavours[arguments.flavour])
    except common.UsageError as error:
        print(f"dod_evidence: {error}", file=sys.stderr)
        return EXIT_USAGE
    sys.stdout.write(common.render(report))
    return _exit_code(report)


if __name__ == "__main__":
    sys.exit(main())
