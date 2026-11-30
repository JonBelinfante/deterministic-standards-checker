"""The cyclomatic complexity of every Python function in the checkers and their tools, counted from the syntax tree.

    python3 tools/complexity.py [--limit 8] [--all]       the functions over the limit, worst first (--all: every function)
    python3 tools/complexity.py --tighten                  lower the baseline to today's scores and drop what is fixed
    python3 tools/complexity.py --write-baseline           write the baseline from scratch (only when the limit is set up)

The count is McCabe's, as radon and mccabe count it: 1 for the function, plus 1 for each `if` and `elif`, `for`, `while`,
`except`, conditional expression, `assert`, `case`, comprehension `for` and comprehension `if`, plus 1 for each extra operand
of `and` or `or`. A nested function or class is counted on its own, not in the function that holds it. The code is read,
never run, and the same source always gives the same numbers.

The ratchet (tools/test_complexity.py) holds the functions over the limit today in tools/complexity-baseline.json. A new
function over the limit fails it, and so does a listed function that gets worse; a listed function that improves must have
its entry lowered or removed (--tighten). Standard library only. Run from anywhere; paths are relative to the repository.
"""
import argparse
import ast
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 8
BASELINE = os.path.join(ROOT, "tools", "complexity-baseline.json")
# What is measured: each package and each tools folder. Tests are not measured. The Python checker (python/) needs Python 3.12 and has its own copy, python/tools/complexity.py.
FOLDERS = ["bash/bashcheck", "bash/tools", "docker-compose/composecheck", "docker-compose/tools", "docker/dockerfilecheck",
           "docker/tools", "tools", "vendor/python_code_coverage_check/covtrace"]
SKIP = {"__pycache__", "tests"}

DECISIONS = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp, ast.Assert)
CASE = getattr(ast, "match_case", None)  # Python 3.10 and later
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)


def score(function: ast.AST) -> int:
    """The complexity of one function, leaving out the functions and classes defined inside it."""
    total = 1
    pending = list(ast.iter_child_nodes(function))
    while pending:
        node = pending.pop()
        if isinstance(node, SCOPES) and not isinstance(node, ast.Lambda):
            continue
        total += _weight(node)
        pending.extend(ast.iter_child_nodes(node))
    return total


def _weight(node: ast.AST) -> int:
    """What a node adds to the count: 1 for a decision, 1 and one per `if` for a comprehension, one per extra operand."""
    if isinstance(node, DECISIONS) or (CASE is not None and isinstance(node, CASE)):
        return 1
    if isinstance(node, ast.comprehension):
        return 1 + len(node.ifs)
    if isinstance(node, ast.BoolOp):
        return len(node.values) - 1
    return 0


def functions(source: str) -> list:
    """(qualified name, line, score) for every function in a module, methods as Class.method, nested as outer.inner."""
    found = []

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


def measure(root: str = ROOT, folders: list = None) -> dict:
    """{"path::name": (score, line)} for every function under the folders; a name used twice in a file gets #2, #3."""
    scores = {}
    for relative, path in _python_files(root, folders or FOLDERS):
        with open(path, encoding="utf-8") as f:
            for qualified, line, value in functions(f.read()):
                scores[_free_key(scores, f"{relative}::{qualified}")] = (value, line)
    return scores


def _python_files(root: str, folders: list):
    """(path relative to the root with `/`, full path) of each Python file under the folders, in a fixed order."""
    for folder in folders:
        for here, dirs, names in os.walk(os.path.join(root, folder)):
            dirs[:] = sorted(d for d in dirs if d not in SKIP)
            for name in sorted(n for n in names if n.endswith(".py")):
                path = os.path.join(here, name)
                yield os.path.relpath(path, root).replace(os.sep, "/"), path


def _free_key(scores: dict, key: str) -> str:
    """The key, or the key with #2, #3 ... when the name is already used in the file."""
    free, n = key, 1
    while free in scores:
        n += 1
        free = f"{key}#{n}"
    return free


def over(scores: dict, limit: int = LIMIT) -> dict:
    return {key: value for key, (value, _) in scores.items() if value > limit}


def read_baseline(path: str = BASELINE) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["functions"]


def write_baseline(entries: dict, path: str = BASELINE, limit: int = LIMIT) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"limit": limit, "functions": dict(sorted(entries.items()))}, f, indent=1)
        f.write("\n")


def compare(scores: dict, baseline: dict, limit: int = LIMIT) -> dict:
    """What the ratchet reports: new functions over the limit, listed ones that got worse, and entries to lower or drop."""
    now = over(scores, limit)
    return {
        "new": sorted(f"{k}: {v}" for k, v in now.items() if k not in baseline),
        "worse": _changed(now, baseline, lambda old, new: new > old),
        "lower": _changed(now, baseline, lambda old, new: new < old),
        "fixed": sorted(k for k in baseline if k not in now),
    }


def _changed(now: dict, baseline: dict, wanted) -> list:
    """`name: old -> new` for each listed function whose score changed in the way `wanted(old, new)` asks for."""
    return sorted(f"{k}: {baseline[k]} -> {v}" for k, v in now.items() if k in baseline and wanted(baseline[k], v))


def tighten(scores: dict, baseline: dict, limit: int = LIMIT) -> dict:
    """The baseline with each entry lowered to today's score and fixed entries removed. It never adds or raises an entry."""
    now = over(scores, limit)
    return {k: min(v, now[k]) for k, v in baseline.items() if k in now}


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="complexity", description=__doc__.split("\n")[0])
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--tighten", action="store_true")
    parser.add_argument("--write-baseline", action="store_true")
    args = parser.parse_args(argv)
    scores = measure()
    if args.write_baseline:
        write_baseline(over(scores, args.limit), limit=args.limit)
        print(f"baseline: {len(over(scores, args.limit))} functions over {args.limit}")
        return 0
    if args.tighten:
        baseline = read_baseline()
        tightened = tighten(scores, baseline)
        write_baseline(tightened)
        print(f"baseline: {len(baseline)} -> {len(tightened)} functions")
        return 0
    shown = scores if args.all else {k: v for k, v in scores.items() if v[0] > args.limit}
    for key, (value, line) in sorted(shown.items(), key=lambda item: (-item[1][0], item[0])):
        path, name = key.split("::", 1)
        print(f"{value:3d}  {path}:{line}  {name}")
    print(f"{len(shown)} of {len(scores)} functions" + ("" if args.all else f" over {args.limit}"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
