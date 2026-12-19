#!/usr/bin/env python3
# python-kind: script
"""Check that an agent's final report has the form for its role.

Usage:
    python3 -B -m tools.agent_tools.report_check ROLE REPORT.json
    python3 -B -m tools.agent_tools.report_check ROLE --write TASK
        < report.json

With --write, the report is read from standard input, written to
.agent/reports/TASK.json in the checkout the command runs in, and then
checked. An agent that works in a worktree reports this way, so that
takeback finds the report there.

The form of each role is schemas/ROLE.json, in a small subset of JSON
Schema: type, required, properties, items and enum. The answer is JSON
on standard output, with each problem and its JSON path.

Exit codes:
    0  the report has the right form.
    1  the report has problems, or is not JSON.
    2  an unknown role, an unreadable report, or a schema that uses a
       keyword outside the subset.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import sys

from tools.agent_tools import common, progress

SCHEMAS = Path(__file__).resolve().parent / "schemas"
REPORTS = Path(".agent") / "reports"
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
TYPE = "type"
REQUIRED = "required"
PROPERTIES = "properties"
ITEMS = "items"
ENUM = "enum"
KEYWORDS = {TYPE, REQUIRED, PROPERTIES, ITEMS, ENUM}
TYPES: dict[str, type[object]] = {
    "array": list,
    "boolean": bool,
    "integer": int,
    "null": type(None),
    "object": dict,
    "string": str,
}


def _check_schema(schema: dict[str, object]) -> None:
    unknown = sorted(set(schema) - KEYWORDS)
    if unknown:
        message = f"schema keyword outside the subset: {unknown[0]}"
        raise common.UsageError(message)
    kind = schema.get(TYPE)
    if kind is not None and kind not in TYPES:
        message = f"schema type outside the subset: {kind}"
        raise common.UsageError(message)
    nested = list(schema.get(PROPERTIES, {}).values())
    if ITEMS in schema:
        nested.append(schema[ITEMS])
    for inner in nested:
        _check_schema(inner)


def _is_a(value: object, kind: str) -> bool:
    # In Python a boolean is an integer. In JSON it is not.
    if isinstance(value, bool):
        return kind == "boolean"
    return isinstance(value, TYPES[kind])


def _object_problems(
    value: dict[str, object], schema: dict[str, object], path: str
) -> list[str]:
    found = [
        f"{path}.{name}: missing"
        for name in schema.get(REQUIRED, [])
        if name not in value
    ]
    for name, inner in schema.get(PROPERTIES, {}).items():
        if name in value:
            found += _problems(value[name], inner, f"{path}.{name}")
    return found


def _array_problems(
    value: list[object], schema: dict[str, object], path: str
) -> list[str]:
    found: list[str] = []
    if ITEMS in schema:
        for index, item in enumerate(value):
            found += _problems(item, schema[ITEMS], f"{path}[{index}]")
    return found


def _problems(
    value: object, schema: dict[str, object], path: str
) -> list[str]:
    kind = schema.get(TYPE)
    if kind is not None and not _is_a(value, kind):
        return [f"{path}: expected {kind}"]
    if ENUM in schema and value not in schema[ENUM]:
        allowed = ", ".join(str(choice) for choice in schema[ENUM])
        return [f"{path}: expected one of {allowed}"]
    found: list[str] = []
    if isinstance(value, dict):
        found = _object_problems(value, schema, path)
    elif isinstance(value, list):
        found = _array_problems(value, schema, path)
    return found


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding=ENCODING)
    except (OSError, UnicodeDecodeError) as error:
        message = f"cannot read the report: {path.name}"
        raise common.UsageError(message) from error


def _check_report(text: str, schema: dict[str, object]) -> list[str]:
    try:
        report = json.loads(text)
    except json.JSONDecodeError as error:
        return [f"$: not JSON (line {error.lineno}, column {error.colno})"]
    return sorted(_problems(report, schema, "$"))


def check(role: str, text: str) -> list[str]:
    """Check the text of a report against the form of a role.

    Args:
        role: The role, which must have a schema.
        text: The report, as JSON.

    Returns:
        The problems, each with its JSON path, sorted; none if it is
        right.

    Raises:
        UsageError: If the role has no schema, or the schema uses a
            keyword outside the subset.
    """
    path = SCHEMAS / f"{role}.json"
    if not path.is_file():
        message = f"unknown role: {role}"
        raise common.UsageError(message)
    schema = json.loads(path.read_text(encoding=ENCODING))
    _check_schema(schema)
    return _check_report(text, schema)


def _source(arguments: argparse.Namespace) -> str:
    # The text to check. With --write it is also kept for takeback.
    if arguments.write and arguments.report:
        message = "give a report file or --write, not both"
        raise common.UsageError(message)
    if not (arguments.write or arguments.report):
        message = "give a report file or --write TASK"
        raise common.UsageError(message)
    if not arguments.write:
        return _read(arguments.report)
    if not progress.NAME.fullmatch(arguments.write):
        message = f"not a task name: {arguments.write}"
        raise common.UsageError(message)
    text = sys.stdin.read()
    target = progress.checkout_of(Path.cwd()) / REPORTS
    target.mkdir(parents=True, exist_ok=True)
    (target / f"{arguments.write}.json").write_text(text, encoding=ENCODING)
    return text


def main(argv: Sequence[str] | None = None) -> int:
    """Check the report that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    roles = sorted(path.stem for path in SCHEMAS.glob("*.json"))
    parser = argparse.ArgumentParser(
        prog="report_check", description="Check an agent's final report."
    )
    parser.add_argument("role", choices=roles)
    parser.add_argument("report", type=Path, nargs="?")
    parser.add_argument("--write", metavar="TASK")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    path = SCHEMAS / f"{arguments.role}.json"
    try:
        schema = json.loads(path.read_text(encoding=ENCODING))
        _check_schema(schema)
        text = _source(arguments)
    except common.UsageError as error:
        print(f"report_check: {error}", file=sys.stderr)
        return EXIT_USAGE
    problems = _check_report(text, schema)
    answer = {"role": arguments.role, "passed": not problems,
              "problems": problems}
    sys.stdout.write(common.render(answer))
    return EXIT_FAILED if problems else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
