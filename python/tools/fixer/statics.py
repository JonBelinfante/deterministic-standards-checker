#!/usr/bin/env python3
# python-kind: script
"""Move private static methods to module functions (CLS-007).

Usage:
    python3.12 -B -m tools.fixer.statics [--scope DIR] [--base FILE]
        FILE...

A method is left, with the reason, when moving it could change
behaviour. --scope is the folder searched for other uses (default: the
current folder). --base is a file of base classes: a name defined there
is left. A file is written only if its tree equals the expected one.
Run `pyfix fix` afterwards.

Exit codes:
    0  every movable method was moved.
    1  a file was refused.
    2  the arguments were not valid.
"""

import argparse
import ast
from collections.abc import Sequence
from pathlib import Path
import re
import sys

from tools.fixer import common, moves

EXIT_OK = 0
EXIT_REFUSED = 1
SKIPPED_FOLDER = "dist"
WORD = re.compile(r"\w+")
# A method in a class, or a name at the start of a line.
DEFINED = re.compile(r"""
    ^(?:\s+def\ (\w+)\(|(?:def\ )?(\w+))
""", re.VERBOSE | re.MULTILINE)


def _in_base(name: str, base: str | None) -> bool:
    # Say whether the base file has the name.
    if base is None:
        return False
    found = DEFINED.finditer(common.read(base))
    return any(name in hit.groups() for hit in found)


def _module_has(tree: ast.Module, name: str) -> bool:
    # Say whether the module level already uses the name.
    for item in tree.body:
        targets = getattr(item, "targets", [])
        assigned = any(getattr(node, "id", "") == name for node in targets)
        if assigned or getattr(item, "name", "") == name:
            return True
    return False


def _in_class_body(cls: ast.ClassDef, name: str) -> bool:
    # Say whether the class body itself uses the name.
    nodes: list[ast.AST] = []
    for item in cls.body:
        if not isinstance(item, (ast.FunctionDef, ast.ClassDef)):
            nodes.extend(ast.walk(item))
    return any(getattr(node, "id", "") == name for node in nodes)


def _other_user(path: str, scope: str, cls: str, name: str) -> Path | None:
    # Find another file that names both the class and the method.
    mine = Path(path).resolve()
    for other in sorted(Path(scope).rglob("*.py")):
        if other.resolve() == mine or SKIPPED_FOLDER in other.parts:
            continue
        words = set(WORD.findall(common.read(str(other))))
        if {name, cls} <= words:
            return other
    return None


def _two_define(tree: ast.Module, name: str) -> bool:
    # Say whether more than one class defines the name.
    owners = [
        cls for cls in tree.body
        if isinstance(cls, ast.ClassDef)
        and any(getattr(item, "name", "") == name for item in cls.body)
    ]
    return len(owners) > 1


def _outside_use(tree: ast.Module, cls: ast.ClassDef,
                 name: str) -> str | None:
    # Find a reference that the move would break.
    for owner, node in moves.references(tree, name):
        receiver = ast.unparse(node.value)
        mine = receiver == "self" and owner == cls.name
        if not mine and receiver != cls.name:
            return f"referenced as {receiver}.{name}"
    return None


def _local_reason(tree: ast.Module, cls: ast.ClassDef,
                  name: str) -> str | None:
    # Say why the file itself forbids the move.
    if _two_define(tree, name):
        return "two classes define it"
    if _module_has(tree, name):
        return "module already has the name"
    outside = _outside_use(tree, cls, name)
    if outside:
        return outside
    return "used in the class body" if _in_class_body(cls, name) else None


def _refusal(arguments: argparse.Namespace, path: str, tree: ast.Module,
             found: tuple[ast.ClassDef, str]) -> str | None:
    # Say why a method must stay, or give none.
    cls, name = found
    if not name.startswith("_") or name.startswith("__"):
        return "not a private name"
    if _in_base(name, arguments.base):
        return "the base file has the name"
    reason = _local_reason(tree, cls, name)
    if reason:
        return reason
    other = _other_user(path, arguments.scope, cls.name, name)
    return f"used in {other}" if other else None


def _choose(arguments: argparse.Namespace, path: str,
            tree: ast.Module) -> tuple[list[tuple[str, str]], list[str]]:
    # Split the static methods of a file into movable and left.
    chosen: list[tuple[str, str]] = []
    left: list[str] = []
    for cls in (item for item in tree.body if isinstance(item, ast.ClassDef)):
        for method in filter(moves.is_static, cls.body):
            why = _refusal(arguments, path, tree, (cls, method.name))
            if why:
                left.append(f"{path} {cls.name}.{method.name}: {why}")
            else:
                chosen.append((cls.name, method.name))
    return chosen, left


def main(argv: Sequence[str] | None = None) -> int:
    """Move what can be moved and say what was left.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="statics")
    parser.add_argument("--scope", default=".")
    parser.add_argument("--base")
    parser.add_argument("files", nargs="+")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    total, left, status = 0, [], EXIT_OK
    for path in arguments.files:
        source = common.read(path)
        chosen, others = _choose(arguments, path, ast.parse(source))
        left.extend(others)
        if not chosen:
            continue
        try:
            new = moves.moved_text(source, chosen)
        except (common.FixerError, SyntaxError) as problem:
            print(f"REFUSED {path}: {problem}")
            status = EXIT_REFUSED
        else:
            common.write(path, new)
            total += len(chosen)
    print(total, "moved;", len(left), "left")
    print(common.NEWLINE.join(left))
    return status


if __name__ == "__main__":
    sys.exit(main())
