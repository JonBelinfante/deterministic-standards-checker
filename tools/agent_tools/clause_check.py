#!/usr/bin/env python3
# python-kind: script
"""Check that a flavour's clause lists are data, without running them.

Usage:
    python3 -B -m tools.agent_tools.clause_check FLAVOUR [--root DIR]

The clause lists in tools/clauses/ are Python files that `make
py-clauses` executes, and an agent writes them. Run this before that
target. Each file is parsed and never run, and may hold only a
docstring and assignments of constants, names, lists and tuples. A
constant may not be named with a word that the Python standard reads as
a secret (PASSWORD, SECRET, TOKEN, KEY, PRIVATE and so on, SEC-006): a
name like that costs a re-freeze after the samples are frozen.

Exit codes:
    0  every clause list is data.
    1  a file holds something else, or does not parse.
    2  an unknown flavour, or a flavour with no clause lists.
"""

from __future__ import annotations

import argparse
import ast
from collections.abc import Sequence
from pathlib import Path
import sys

from tools.agent_tools import common

ROOT = Path(__file__).resolve().parents[2]
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
VALUES = (ast.Constant, ast.Name, ast.List, ast.Tuple, ast.Load)
ALL = "__all__"
# The words of SEC-006 in python/pythoncheck/standard.py, copied because
# a tool never imports a flavour.
SENSITIVE = frozenset({
    "PASSWORD", "PASSWD", "SECRET", "TOKEN", "KEY", "CREDENTIAL",
    "CREDENTIALS", "PRIVATE",
})
CHECKSUM_ENDINGS = frozenset({
    "FILE", "PATH", "DIR", "SHA256", "SHA512", "CHECKSUM", "DIGEST",
})


def _is_docstring(node: ast.stmt) -> bool:
    return isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)


def _target_is_plain(node: ast.Assign) -> bool:
    names = [
        item.id for item in node.targets if isinstance(item, ast.Name)
    ]
    plain = len(names) == len(node.targets)
    dunder = any(name.startswith("__") and name != ALL for name in names)
    return plain and not dunder


def _sensitive(name: str) -> bool:
    parts = name.upper().split("_")
    return bool(SENSITIVE.intersection(parts)) and (
        parts[-1] not in CHECKSUM_ENDINGS
    )


def _name_problem(node: ast.Assign) -> str:
    for target in node.targets:
        if isinstance(target, ast.Name) and _sensitive(target.id):
            return (f"line {node.lineno}: {target.id} reads as a secret "
                    "(SEC-006): rename it")
    return ""


def _value_problem(node: ast.Assign) -> str:
    for inner in ast.walk(node.value):
        if not isinstance(inner, VALUES):
            return (f"line {node.lineno}: {type(inner).__name__} is not "
                    "allowed, only constants, names, lists and tuples")
    return ""


def _statement_problem(node: ast.stmt) -> str:
    if _is_docstring(node):
        return ""
    if not isinstance(node, ast.Assign) or not _target_is_plain(node):
        return f"line {node.lineno}: only assignments to plain names"
    return _name_problem(node) or _value_problem(node)


def _file_problems(path: Path) -> list[str]:
    try:
        tree = ast.parse(path.read_bytes())
    except (SyntaxError, ValueError):
        return [f"{path.name}: does not parse"]
    found = [_statement_problem(node) for node in tree.body]
    return [f"{path.name}: {problem}" for problem in found if problem]


def _problems(root: Path, flavour: common.Flavour) -> list[str]:
    folder = root / flavour.folder / "tools" / "clauses"
    files = sorted(folder.rglob("*.py"))
    if not files:
        message = f"{flavour.name} has no clause lists under {root}"
        raise common.UsageError(message)
    problems: list[str] = []
    for path in files:
        problems += _file_problems(path)
    return problems


def main(argv: Sequence[str] | None = None) -> int:
    """Check the clause lists of the flavour the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    flavours = common.load_flavours()
    parser = argparse.ArgumentParser(
        prog="clause_check", description="Check clause lists are data."
    )
    parser.add_argument("flavour", choices=sorted(flavours))
    parser.add_argument("--root", type=Path, default=ROOT, metavar="DIR")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        problems = _problems(
            arguments.root.resolve(), flavours[arguments.flavour]
        )
    except common.UsageError as error:
        print(f"clause_check: {error}", file=sys.stderr)
        return EXIT_USAGE
    report = {"passed": not problems, "problems": problems}
    sys.stdout.write(common.render(report))
    return EXIT_FAILED if problems else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
