#!/usr/bin/env python3
# python-kind: script
"""Add a missing `__all__`, and drop `__main__` guards from tests.

Usage:
    python3.12 -B -m tools.fixer.tidy FILE...

A file under a `tests` folder loses a guard that only calls
`unittest.main()`. Any other file with public names and no `__all__`
gets one. Do not run it on a script: a script needs no `__all__`.

Exit codes:
    0  every file was handled.
    2  the arguments were not valid.
"""

import argparse
import ast
from collections.abc import Sequence
import sys

from tools.fixer import common

EXIT_OK = 0
EXPORTS = "__all__"
GUARD = "__name__ == '__main__'"
RUNNER = "unittest.main()"


def _assigned(node: ast.stmt) -> list[str]:
    # Give the names that one module statement defines.
    if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
        return [node.name]
    if isinstance(node, ast.Assign):
        return [target.id for target in node.targets
                if isinstance(target, ast.Name)]
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id]
    return []


def _public(tree: ast.Module) -> list[str]:
    # List the public names of a module, sorted.
    names: list[str] = []
    for node in tree.body:
        names.extend(_assigned(node))
    return sorted(name for name in names if not name.startswith("_"))


def _is_guard(node: ast.stmt) -> bool:
    # Say whether a statement only runs the tests.
    if not isinstance(node, ast.If) or ast.unparse(node.test) != GUARD:
        return False
    return len(node.body) == 1 and ast.unparse(node.body[0]) == RUNNER


def _drop_guards(tree: ast.Module, lines: list[str]) -> None:
    # Remove the guards, and the blank lines they leave at the end.
    for node in reversed(tree.body):
        if _is_guard(node):
            del lines[node.lineno - 1: node.end_lineno]
            while lines[-2:] == ["", ""]:
                lines.pop()


def _export_line(tree: ast.Module) -> int:
    # Find where `__all__` goes.
    future = [node for node in tree.body
              if isinstance(node, ast.ImportFrom)
              and node.module == "__future__"]
    if future:
        return future[0].end_lineno
    return tree.body[0].end_lineno if ast.get_docstring(tree) else 0


def _add_exports(tree: ast.Module, lines: list[str]) -> None:
    # Add `__all__` where there are public names and no list.
    present = any(
        isinstance(node, ast.Assign)
        and getattr(node.targets[0], "id", "") == EXPORTS
        for node in tree.body)
    names = _public(tree)
    if present or not names:
        return
    at = _export_line(tree)
    listed = [f'    "{name}",' for name in names]
    lines[at:at] = ["", f"{EXPORTS} = [", *listed, "]"]


def _tidy(path: str) -> None:
    # Tidy one file.
    text = common.read(path)
    tree = ast.parse(text)
    lines = text.split(common.NEWLINE)
    if "/tests/" in f"/{path}":
        _drop_guards(tree, lines)
    else:
        _add_exports(tree, lines)
    new = common.NEWLINE.join(lines)
    ast.parse(new)
    common.write(path, new)


def main(argv: Sequence[str] | None = None) -> int:
    """Tidy each file.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="tidy")
    parser.add_argument("files", nargs="+")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    for path in arguments.files:
        _tidy(path)
    print("tidied", len(arguments.files))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
