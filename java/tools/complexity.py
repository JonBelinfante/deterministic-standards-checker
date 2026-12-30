#!/usr/bin/env python3
# python-kind: script
"""The cyclomatic complexity of every function of the checker (T0-6).

The count is made from the syntax tree.

Usage:
    python3.12 -B -m tools.complexity [--limit 8] [--all]

The count is McCabe's, as the shared tool of the repository counts it: 1
for the function, plus 1 for each `if` and `elif`, `for`, `while`,
`except`, conditional expression, `assert`, `case`, comprehension `for`
and comprehension `if`, plus 1 for each extra operand of `and` or `or`.
A nested function or class is counted on its own. The code is read and
never run. There is no baseline: no function may be over the limit
(Repository decision 003). The shared tool in the repository's tools
folder runs on Python 3.9 and cannot read this package, which is why the
flavour has its own copy.

Exit codes:
    0  no function is over the limit.
    1  at least one function is over the limit.
"""

__all__ = [
    "DECISIONS",
    "FOLDERS",
    "LIMIT",
    "ROOT",
    "SCOPES",
    "SKIP",
    "free_key",
    "functions",
    "main",
    "measure",
    "over",
    "python_files",
    "score",
    "weight",
]

import argparse
import ast
from collections.abc import Iterator
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
LIMIT = 8
FOLDERS = ["javacheck", "tools"]
SKIP = {"__pycache__", "clauses"}

DECISIONS = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.IfExp,
    ast.Assert,
    ast.match_case,
)
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def score(function: ast.AST) -> int:
    """The complexity of one function.

    Leaving out the functions and classes defined inside it.

    Args:
        function: The function definition.

    Returns:
        The complexity of the function.
    """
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
    """What a node adds to the count.

    1 for a decision, 1 and one per `if` for a comprehension, one per
    extra operand.

    Args:
        node: The syntax node.

    Returns:
        What the node adds to the count.
    """
    if isinstance(node, DECISIONS):
        return 1
    if isinstance(node, ast.comprehension):
        return 1 + len(node.ifs)
    if isinstance(node, ast.BoolOp):
        return len(node.values) - 1
    return 0


def functions(source: str) -> list[tuple[str, int, int]]:
    """Score every function of a module.

    Methods as Class.method and nested as outer.inner.

    Args:
        source: The file being judged.

    Returns:
        A (qualified name, line, score) triple for each function.
    """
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


def python_files(
    root: Path | str, folders: list[str]
) -> Iterator[tuple[str, Path]]:
    """List the Python files under some folders.

    The files come in a fixed order.

    Args:
        root: The root folder.
        folders: The folders under the root to look in.

    Yields:
        The path relative to the root, with `/`, and the full path of
        each file.
    """
    base = Path(root)
    for folder in folders:
        for path in sorted((base / folder).rglob("*.py")):
            relative = path.relative_to(base)
            if not SKIP & set(relative.parts):
                yield relative.as_posix(), path


def measure(
    root: Path | str = ROOT, folders: list[str] | None = None
) -> dict[str, tuple[int, int]]:
    """Score every function under the folders.

    (score, line)} for every function under the folders.

    A name used twice in a file gets #2, #3.

    Args:
        root: The root folder.
        folders: The folders.

    Returns:
        A dictionary of `path::name` to (score, line).
    """
    scores: dict[str, tuple[int, int]] = {}
    for relative, path in python_files(root, folders or FOLDERS):
        source = path.read_text(encoding="utf-8")
        for qualified, line, value in functions(source):
            key = free_key(scores, f"{relative}::{qualified}")
            scores[key] = (value, line)
    return scores


def free_key(scores: dict[str, object], key: str) -> str:
    """Give a key that is not used yet.

    #3 and so on when the name is already used in the file.

    Args:
        scores: The scores.
        key: The key.

    Returns:
        The key, or the key with `#2` and the next number.
    """
    free, number = key, 1
    while free in scores:
        number += 1
        free = f"{key}#{number}"
    return free


def over(
    scores: dict[str, tuple[int, int]], limit: int = LIMIT
) -> dict[str, int]:
    """Pick the functions whose score is over the limit.

    Args:
        scores: The score and the line of each function.
        limit: The most that a function may score.

    Returns:
        The score of each function that is over the limit.
    """
    return {key: value for key, (value, _) in scores.items() if value > limit}


def main() -> int:
    """Print the functions over the limit.

    Returns:
        0 when no function is over the limit, else 1.
    """
    parser = argparse.ArgumentParser(
        prog="complexity",
        description="Cyclomatic complexity of the Java checker.",
    )
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    scores = measure()
    shown = (
        scores
        if args.all
        else {
            key: score
            for key, score in scores.items()
            if score[0] > args.limit
        }
    )
    for key, (value, line) in sorted(
        shown.items(), key=lambda item: (-item[1][0], item[0])
    ):
        path, name = key.split("::", 1)
        print(f"{value:3d}  {path}:{line}  {name}")
    print(
        f"{len(shown)} of {len(scores)} functions"
        + ("" if args.all else f" over {args.limit}")
    )
    return 1 if over(scores, args.limit) else 0


if __name__ == "__main__":
    sys.exit(main())
