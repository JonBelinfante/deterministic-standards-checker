#!/usr/bin/env python3
# python-kind: script
"""Count the cyclomatic complexity of every function in the checkers.

Usage:
    python3 tools/complexity.py [--limit 8] [--all]
    python3 tools/complexity.py --tighten
    python3 tools/complexity.py --write-baseline

The first form lists the functions over the limit, worst first, and
`--all` lists every function. `--tighten` lowers the baseline to today's
scores and drops what is fixed. `--write-baseline` writes the baseline
from scratch, only when the limit is set up.

The count is McCabe's, as radon and mccabe count it: 1 for the
function, plus 1 for each `if` and `elif`, `for`, `while`, `except`,
conditional expression, `assert`, `case`, comprehension `for` and
comprehension `if`, plus 1 for each extra operand of `and` or `or`. A
nested function or class is counted on its own, not in the function that
holds it. The code is read, never run, and the same source always gives
the same numbers.

The ratchet (tools/test_complexity.py) holds the functions over the
limit today in tools/complexity-baseline.json. A new function over the
limit fails it, and so does a listed function that gets worse. A listed
function that improves must have its entry lowered or removed
(`--tighten`). It uses the standard library only. Run it from anywhere;
paths are relative to the repository.

Exit codes:
    0  the report or the baseline was written.
"""

from __future__ import annotations

import argparse
import ast
from collections.abc import Callable, Iterator, Sequence
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
LIMIT = 8
ENCODING = "utf-8"
BASELINE = ROOT / "tools" / "complexity-baseline.json"
# What is measured: each package and each tools folder. Tests are not
# measured. The Python checker (python/) needs Python 3.12 and has its
# own copy, python/tools/complexity.py.
FOLDERS = [
    "bash/bashcheck", "bash/tools", "docker-compose/composecheck",
    "docker-compose/tools", "docker/dockerfilecheck", "docker/tools",
    "tools", "vendor/python_code_coverage_check/covtrace", ".claude/hooks",
]
SKIP = {"__pycache__", "tests"}
CASE = getattr(ast, "match_case", None)  # Python 3.10 and later
DECISIONS = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler,
             ast.IfExp, ast.Assert, *([CASE] if CASE else []))
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
SCOPES = (*FUNCTIONS, ast.ClassDef, ast.Lambda)
INDENT = 1
EXIT_OK = 0
FLAG = "store_true"
SEPARATOR = "::"
NEWLINE = "\n"


def score(function: ast.AST) -> int:
    """Count the complexity of one function.

    The functions and classes defined inside it are left out.

    Args:
        function: The function node.

    Returns:
        The complexity, at least 1.
    """
    total = 1
    pending = list(ast.iter_child_nodes(function))
    while pending:
        node = pending.pop()
        if isinstance(node, SCOPES) and not isinstance(node, ast.Lambda):
            continue
        total += weight(node)
        pending.extend(ast.iter_child_nodes(node))
    return total


def weight(node: ast.AST) -> int:
    """Say what a node adds to the count.

    Args:
        node: Any node.

    Returns:
        1 for a decision, 1 and one for each `if` for a comprehension,
        one for each extra operand of a boolean operator, else 0.
    """
    if isinstance(node, DECISIONS):
        return 1
    if isinstance(node, ast.comprehension):
        return 1 + len(node.ifs)
    if isinstance(node, ast.BoolOp):
        return len(node.values) - 1
    return 0


def functions(source: str) -> list[tuple[str, int, int]]:
    """List every function of a module with its score.

    Args:
        source: The text of the module.

    Returns:
        The name, the line and the score of each function. A method is
        `Class.method` and a nested function is `outer.inner`.
    """
    found: list[tuple[str, int, int]] = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, FUNCTIONS):
                name = prefix + child.name
                found.append((name, child.lineno, score(child)))
                visit(child, name + ".")
            elif isinstance(child, ast.ClassDef):
                visit(child, prefix + child.name + ".")
            else:
                visit(child, prefix)

    visit(ast.parse(source), "")
    return found


def measure(
    root: Path = ROOT, folders: Sequence[str] | None = None
) -> dict[str, tuple[int, int]]:
    """Score every function under the folders.

    Args:
        root: The folder that the folders are relative to.
        folders: The folders to measure. The default is `FOLDERS`.

    Returns:
        The score and the line of each function, by `path::name`. A name
        used twice in a file gets `#2`, `#3` and so on.
    """
    scores: dict[str, tuple[int, int]] = {}
    for relative, path in python_files(root, folders or FOLDERS):
        text = path.read_text(encoding=ENCODING)
        for qualified, line, value in functions(text):
            key = free_key(scores, f"{relative}{SEPARATOR}{qualified}")
            scores[key] = (value, line)
    return scores


def python_files(root: Path,
                 folders: Sequence[str]) -> Iterator[tuple[str, Path]]:
    """Find the Python files under some folders, in a fixed order.

    Args:
        root: The folder that the folders are relative to.
        folders: The folders to search.

    Yields:
        The path relative to the root with `/`, and the full path.
    """
    for folder in folders:
        for path in sorted((root / folder).rglob("*.py")):
            if not SKIP & set(path.relative_to(root / folder).parts):
                yield path.relative_to(root).as_posix(), path


def free_key(scores: dict[str, tuple[int, int]], key: str) -> str:
    """Find a key that is not yet used.

    Args:
        scores: The scores so far.
        key: The wanted key.

    Returns:
        The key, or the key with `#2`, `#3` and so on when the name is
        already used in the file.
    """
    free, number = key, 1
    while free in scores:
        number += 1
        free = f"{key}#{number}"
    return free


def over(
    scores: dict[str, tuple[int, int]], limit: int = LIMIT
) -> dict[str, int]:
    """Pick the functions over the limit.

    Args:
        scores: The scores.
        limit: The limit.

    Returns:
        The score of each function over the limit.
    """
    return {key: value for key, (value, _) in scores.items()
            if value > limit}


def read_baseline(path: Path = BASELINE) -> dict[str, int]:
    """Read the baseline.

    Args:
        path: The baseline file.

    Returns:
        The score of each listed function.
    """
    return json.loads(path.read_text(encoding=ENCODING))["functions"]


def write_baseline(entries: dict[str, int], path: Path = BASELINE,
                   limit: int = LIMIT) -> None:
    """Write the baseline.

    Args:
        entries: The score of each listed function.
        path: The baseline file.
        limit: The limit that it is for.
    """
    data = {"limit": limit, "functions": dict(sorted(entries.items()))}
    text = json.dumps(data, indent=INDENT) + NEWLINE
    with path.open("w", encoding=ENCODING, newline=NEWLINE) as handle:
        handle.write(text)


def compare(scores: dict[str, tuple[int, int]], baseline: dict[str, int],
            limit: int = LIMIT) -> dict[str, list[str]]:
    """Say what the ratchet reports.

    Args:
        scores: Today's scores.
        baseline: The listed functions.
        limit: The limit.

    Returns:
        The new functions over the limit, the listed ones that got
        worse, and the entries to lower or to drop.
    """
    now = over(scores, limit)
    return {
        "new": sorted(f"{key}: {value}" for key, value in now.items()
                      if key not in baseline),
        "worse": changed(now, baseline, lambda old, new: new > old),
        "lower": changed(now, baseline, lambda old, new: new < old),
        "fixed": sorted(key for key in baseline if key not in now),
    }


def changed(now: dict[str, int], baseline: dict[str, int],
            wanted: Callable[[int, int], bool]) -> list[str]:
    """List the listed functions whose score changed as asked.

    Args:
        now: Today's scores over the limit.
        baseline: The listed functions.
        wanted: Says whether the change from the old to the new score is
            one to report.

    Returns:
        `name: old -> new` for each such function.
    """
    return sorted(f"{key}: {baseline[key]} -> {value}"
                  for key, value in now.items()
                  if key in baseline and wanted(baseline[key], value))


def tighten(scores: dict[str, tuple[int, int]], baseline: dict[str, int],
            limit: int = LIMIT) -> dict[str, int]:
    """Lower the baseline to today's scores and drop fixed entries.

    It never adds an entry and never raises one.

    Args:
        scores: Today's scores.
        baseline: The listed functions.
        limit: The limit.

    Returns:
        The new baseline.
    """
    now = over(scores, limit)
    return {key: min(value, now[key]) for key, value in baseline.items()
            if key in now}


def parse(argv: Sequence[str]) -> argparse.Namespace:
    """Read the command line.

    Args:
        argv: The arguments after the program name.

    Returns:
        The options.
    """
    parser = argparse.ArgumentParser(
        prog="complexity", description="Count cyclomatic complexity."
    )
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--all", action=FLAG)
    parser.add_argument("--tighten", action=FLAG)
    parser.add_argument("--write-baseline", action=FLAG)
    return parser.parse_args(argv)


def report(
    scores: dict[str, tuple[int, int]], args: argparse.Namespace
) -> None:
    """Print the functions that the options ask for.

    Args:
        scores: Today's scores.
        args: The options.
    """
    shown = scores if args.all else {
        key: value for key, value in scores.items() if value[0] > args.limit
    }
    ranked = sorted(shown.items(), key=lambda item: (-item[1][0], item[0]))
    for key, (value, line) in ranked:
        path, name = key.split(SEPARATOR, 1)
        print(f"{value:3d}  {path}:{line}  {name}")
    suffix = "" if args.all else f" over {args.limit}"
    print(f"{len(shown)} of {len(scores)} functions{suffix}")


def main(argv: Sequence[str] | None = None) -> int:
    """Do what the command line asks.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    args = parse(sys.argv[1:] if argv is None else argv)
    scores = measure()
    if args.write_baseline:
        found = over(scores, args.limit)
        write_baseline(found, BASELINE, args.limit)
        print(f"baseline: {len(found)} functions over {args.limit}")
    elif args.tighten:
        baseline = read_baseline(BASELINE)
        tightened = tighten(scores, baseline)
        write_baseline(tightened, BASELINE)
        print(f"baseline: {len(baseline)} -> {len(tightened)} functions")
    else:
        report(scores, args)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
