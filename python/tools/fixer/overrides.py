#!/usr/bin/env python3
# python-kind: script
"""Draft docstrings for the check methods of rule classes.

Usage:
    python3.12 -B -m tools.fixer.overrides OUT.json
        (--summary TEXT | --lines LINES.json) FILE...

A rule class sets `id` or `rule_id` to a string. In TEXT, {rule} is that
ID and {cls} the class name. LINES.json is {class: summary}. An existing
docstring is kept as the summary and body. Methods that cannot be worded
are listed. Then run `docs apply OUT.json`.

Exit codes:
    0  the draft was written.
    2  the arguments were not valid.
"""

import argparse
import ast
from collections.abc import Sequence
import json
import sys

from tools.fixer import common, docstrings

EXIT_OK = 0
SUMMARY_WIDTH = 61
SHOWN = 40
METHODS = ("check", "check_tree", "check_command", "check_source")
RULE_FIELDS = ("id", "rule_id")
SUMMARY = "summary"
WORDING = {
    "tree": "The parsed script.",
    "source": "The file being judged.",
    "config": "The thresholds.",
    "node": "The command.",
    "name": "The name of the command.",
    "args": "The arguments of the command.",
}


def _rule_of(cls: ast.ClassDef) -> object:
    # Give the rule ID that a class sets, if any.
    for item in cls.body:
        if not isinstance(item, ast.Assign):
            continue
        field = getattr(item.targets[0], "id", "")
        if field in RULE_FIELDS and isinstance(item.value, ast.Constant):
            return item.value.value
    return None


def _kept(old: str) -> dict[str, object]:
    # Keep an existing docstring as summary and body.
    first, _, rest = old.partition("\n\n")
    entry: dict[str, object] = {SUMMARY: " ".join(first.split())}
    if rest:
        entry["body"] = rest
    return entry


def _summary_for(cls: ast.ClassDef, template: str | None,
                 lines: dict[str, str]) -> str | None:
    # Give the summary for a class that has no docstring.
    if template is None:
        return lines.get(cls.name)
    return template.format(rule=_rule_of(cls), cls=cls.name)


def _args_for(method: ast.FunctionDef) -> dict[str, str] | None:
    # Word every parameter, or give none.
    names = docstrings.parameters(method)
    # A leading underscore marks a parameter that is not used.
    if any(name.removeprefix("_") not in WORDING for name in names):
        return None
    return {name: WORDING[name.removeprefix("_")] for name in names}


def _entry(method: ast.FunctionDef,
           summary: str | None) -> dict[str, object] | None:
    # Word one method, or give none when it cannot be worded.
    old = ast.get_docstring(method)
    entry = _kept(old) if old else {SUMMARY: summary}
    if entry[SUMMARY] is None or len(entry[SUMMARY]) > SUMMARY_WIDTH:
        return None
    worded = _args_for(method)
    if worded is None:
        return None
    entry["args"] = worded
    kind = docstrings.result_kind(method)
    if kind:
        command = method.name == "check_command"
        entry[kind] = "The findings." if command else "What the rule found."
    return entry


def _wanting(method: ast.stmt) -> bool:
    # Say whether a statement is a check method that needs wording.
    if not isinstance(method, ast.FunctionDef) or method.name not in METHODS:
        return False
    return docstrings.needs(method) is not None


def _methods(tree: ast.Module,
             ) -> list[tuple[ast.ClassDef, ast.FunctionDef]]:
    # Find the check methods of rule classes that need wording.
    classes = [cls for cls in tree.body
               if isinstance(cls, ast.ClassDef) and _rule_of(cls)]
    found = []
    for cls in classes:
        found.extend((cls, item) for item in filter(_wanting, cls.body))
    return found


def _arguments(argv: Sequence[str]) -> argparse.Namespace:
    # Read the command line.
    parser = argparse.ArgumentParser(prog="overrides")
    parser.add_argument("out")
    wording = parser.add_mutually_exclusive_group(required=True)
    wording.add_argument("--summary")
    wording.add_argument("--lines")
    parser.add_argument("files", nargs="+")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Draft the entries and say what was left.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    arguments = _arguments(sys.argv[1:] if argv is None else argv)
    lines: dict[str, str] = {}
    if arguments.lines:
        lines = json.loads(common.read(arguments.lines))
    table: dict[str, dict[str, object]] = {}
    left: list[str] = []
    for path in arguments.files:
        for cls, method in _methods(ast.parse(common.read(path))):
            summary = _summary_for(cls, arguments.summary, lines)
            entry = _entry(method, summary)
            name = f"{cls.name}.{method.name}"
            if entry:
                table.setdefault(path, {})[name] = entry
            else:
                left.append(f"{path} {name}")
    common.write(arguments.out, json.dumps(table, indent=1))
    drafted = sum(len(entries) for entries in table.values())
    print(drafted, "drafted;", len(left), "left")
    print(common.NEWLINE.join(left[:SHOWN]))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
