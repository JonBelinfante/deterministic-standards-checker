#!/usr/bin/env python3
# python-kind: script
"""The cyclomatic complexity of every function of the Python checker and its tools, counted from the syntax tree (T0-6).

Usage:
    python3.12 -B -m tools.complexity [--limit 8] [--all]

The count is McCabe's, as the shared tool of the repository counts it: 1 for the function, plus 1 for each `if` and `elif`, `for`,
`while`, `except`, conditional expression, `assert`, `case`, comprehension `for` and comprehension `if`, plus 1 for each extra operand of
`and` or `or`. A nested function or class is counted on its own. The code is read and never run. There is no baseline: no function may be
over the limit (Repository decision 003). The shared tool in the repository's tools folder runs on Python 3.9 and cannot read this
package, which is why the flavour has its own copy.

Exit codes:
    0  no function is over the limit.
    1  at least one function is over the limit.
"""

import argparse
import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 8
FOLDERS = ["pythoncheck", "tools"]
SKIP = {"__pycache__", "clauses"}

DECISIONS = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp, ast.Assert, ast.match_case)
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def score(function: ast.AST) -> int:
    """The complexity of one function, leaving out the functions and classes defined inside it."""
    total = 1
    pending = list(ast.iter_child_nodes(function))
    while pending:
        node = pending.pop()
        if isinstance(node, SCOPES):
            continue
        total += weight(node)
        pending.extend(ast.iter_child_nodes(node))
    return total


def weight(node: ast.AST) -> int:
    """What a node adds to the count: 1 for a decision, 1 and one per `if` for a comprehension, one per extra operand."""
    if isinstance(node, DECISIONS):
        return 1
    if isinstance(node, ast.comprehension):
        return 1 + len(node.ifs)
    if isinstance(node, ast.BoolOp):
        return len(node.values) - 1
    return 0


def functions(source: str) -> list[tuple[str, int, int]]:
    """(qualified name, line, score) for every function in a module, methods as Class.method and nested as outer.inner."""
    found: list[tuple[str, int, int]] = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = prefix + child.name
                found.append((name, child.lineno, score(child)))
                visit(child, name + ".")
            elif isinstance(child, ast.ClassDef):
                visit(child, prefix + child.name + ".")
            else:
                visit(child, prefix)

    visit(ast.parse(source), "")
    return found


def python_files(root: str, folders: list[str]):
    """(path relative to the root with `/`, full path) of each Python file under the folders, in a fixed order."""
    for folder in folders:
        for here, dirs, names in os.walk(os.path.join(root, folder)):
            dirs[:] = sorted(d for d in dirs if d not in SKIP)
            for name in sorted(n for n in names if n.endswith(".py")):
                path = os.path.join(here, name)
                yield os.path.relpath(path, root).replace(os.sep, "/"), path


def measure(root: str = ROOT, folders: list[str] | None = None) -> dict[str, tuple[int, int]]:
    """{"path::name": (score, line)} for every function under the folders. A name used twice in a file gets #2, #3."""
    scores: dict[str, tuple[int, int]] = {}
    for relative, path in python_files(root, folders or FOLDERS):
        with open(path, encoding="utf-8") as f:
            for qualified, line, value in functions(f.read()):
                scores[free_key(scores, f"{relative}::{qualified}")] = (value, line)
    return scores


def free_key(scores: dict, key: str) -> str:
    """The key, or the key with #2, #3 and so on when the name is already used in the file."""
    free, n = key, 1
    while free in scores:
        n += 1
        free = f"{key}#{n}"
    return free


def over(scores: dict, limit: int = LIMIT) -> dict[str, int]:
    return {key: value for key, (value, _) in scores.items() if value > limit}


def main() -> int:
    parser = argparse.ArgumentParser(prog="complexity", description="Cyclomatic complexity of the Python checker.")
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    scores = measure()
    shown = scores if args.all else {k: v for k, v in scores.items() if v[0] > args.limit}
    for key, (value, line) in sorted(shown.items(), key=lambda item: (-item[1][0], item[0])):
        path, name = key.split("::", 1)
        print(f"{value:3d}  {path}:{line}  {name}")
    print(f"{len(shown)} of {len(scores)} functions" + ("" if args.all else f" over {args.limit}"))
    return 1 if over(scores, args.limit) else 0


if __name__ == "__main__":
    sys.exit(main())
