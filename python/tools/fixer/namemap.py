#!/usr/bin/env python3
# python-kind: script
"""Draft a rename map for one-letter names, for `pyfix rename`.

Usage:
    python3.12 -B -m tools.fixer.namemap [--scope PATHSPEC] OUT.json
        FILE...

A name is mapped only when every binding in the function suggests the
same new name, that name is free there and is not a builtin, and, for a
parameter, no git-tracked file in the scope passes it by keyword. The
rest are printed for you to name. The suggestions come from the names
this repository uses. The default scope is `*.py` below the current
folder; run it inside a git repository.

Exit codes:
    0  the map was written.
    2  the arguments were not valid.
"""

import argparse
import ast
import builtins
from collections.abc import Sequence
import json
import keyword
import sys

from tools.fixer import common, rename

EXIT_OK = 0
INDEX = "index"
ENUMERATE = "enumerate"
NODE = "node"
PART = "part"
FINDING = "finding"
RECORD = "record"
TREE = "tree"
VERDICT = "verdict"

ANNOTATIONS = {
    "Node": NODE, "Word": "word", "Part": PART, "Outline": TREE,
    "SourceFile": "source", "Finding": FINDING, "Outcome": "outcome",
}
# The end of the text of an iterable, and what one item of it is.
ENDINGS = (
    (("words_", "words()", "assigns"), "word"),
    (("redirs",), "redirect"),
    (("parts", ".inner"), PART),
    (("branches",), "branch"),
    (("patterns",), "pattern"),
    (("records", "records[1:]", "block[1:]"), RECORD),
    (("['files']",), "entry"),
    (("['findings']", "findings"), FINDING),
    (("patches",), "patch"),
    (("targets",), "target"),
    (("lines", "split('\\n')", "splitlines()"), "line"),
    (("body", "walk()", "stages", "else_body", "cond"), NODE),
)
CALLS = {
    "parse": TREE, "run_rule": "outcome", "SourceFile": "source",
    "tree": "parsed", "check": VERDICT, "Verdict": VERDICT,
    "sample": VERDICT, "Thresholds": "thresholds", "open": "handle",
    "mkdtemp": "folder", "TemporaryDirectory": "folder",
    "NamedTemporaryFile": "handle", "run": "done",
}


def _plain_name(function: ast.expr) -> str:
    # Give the name that a call uses, if it is a bare name.
    return function.id if isinstance(function, ast.Name) else ""


def _from_iterable(expr: ast.expr) -> str | None:
    # Suggest a name for one item of an iterable.
    text = ast.unparse(expr)
    if text.startswith("range("):
        return INDEX
    called = isinstance(expr, ast.Call) and _plain_name(expr.func)
    walked = ".walk(" in text and text.endswith(")")
    if called in {"calls", "kinds"} or walked:
        return NODE
    return next((new for ends, new in ENDINGS if text.endswith(ends)), None)


def _from_value(expr: ast.expr) -> str | None:
    # Suggest a name for what an expression gives.
    if isinstance(expr, ast.Attribute) and expr.attr == "parent":
        return "parent"
    if not isinstance(expr, ast.Call):
        return None
    if ast.unparse(expr.func) == "config.parse":
        return "thresholds"
    function = expr.func
    method = isinstance(function, ast.Attribute)
    called = function.attr if method else _plain_name(function)
    return CALLS.get(called)


def _is_enumerate(target: ast.expr, source: ast.expr) -> bool:
    # Say whether a loop unpacks `enumerate` into two names.
    if not isinstance(source, ast.Call):
        return False
    if _plain_name(source.func) != ENUMERATE:
        return False
    return isinstance(target, ast.Tuple) and len(target.elts) == len("ij")


def _loop(node: ast.For | ast.comprehension) -> dict[int, str | None]:
    # Suggest names for the targets of a loop.
    target, source = node.target, node.iter
    if _is_enumerate(target, source):
        first, second = target.elts
        return {id(first): INDEX,
                id(second): _from_iterable(source.args[0])}
    return {id(target): _from_iterable(source)}


def _with_item(node: ast.withitem) -> dict[int, str | None]:
    # Suggest a name for what a `with` binds.
    if node.optional_vars is None:
        return {}
    return {id(node.optional_vars): _from_value(node.context_expr)}


def _argument(node: ast.arg) -> dict[int, str | None]:
    # Suggest a name from the annotation of a parameter.
    if node.annotation is None:
        return {}
    text = ast.unparse(node.annotation).strip("'\"")
    return {id(node): ANNOTATIONS.get(text)}


def _hint(node: ast.AST) -> dict[int, str | None]:
    # Suggest names for what one node binds, keyed by binding node.
    hints: dict[int, str | None] = {}
    match node:
        case ast.For() | ast.comprehension():
            hints = _loop(node)
        case ast.withitem():
            hints = _with_item(node)
        case ast.Assign(targets=[target]):
            hints = {id(target): _from_value(node.value)}
        case ast.arg():
            hints = _argument(node)
        case _:
            pass
    return hints


def _keyword_used(name: str, scope: str) -> bool:
    # Say whether some call passes the name as a keyword.
    # A keyword opens a call, follows a comma, or starts a line.
    pattern = rf"(^|[(,])[[:space:]]*{name}="
    done = common.run(("git", "grep", "-nE", pattern, "--", scope))
    return bool(done.stdout)


def _free(pick: str | None, taken: set[str | None]) -> bool:
    # Say whether a suggested name can be used at all.
    if not pick or pick in taken:
        return False
    return pick not in dir(builtins) and not keyword.iskeyword(pick)


def _pick(name: str, where: list[ast.AST], hints: dict[int, str | None],
          taken: set[str | None], scope: str) -> str | None:
    # Choose the new name for one old name, or none.
    suggested = {hints.get(id(node)) for node in where}
    pick = suggested.pop() if len(suggested) == 1 else None
    if not _free(pick, taken):
        return None
    parameter = any(isinstance(node, ast.arg) for node in where)
    if parameter and _keyword_used(name, scope):
        return None
    return pick


def _map_function(function: ast.AST,
                  scope: str) -> tuple[dict[str, str], dict[str, int]]:
    # Map the one-letter names of a function; list the others.
    nodes = list(common.walk_scope(function))
    hints: dict[int, str | None] = {}
    sites: dict[str, list[ast.AST]] = {}
    for node in nodes:
        hints.update(_hint(node))
        if rename.stores_short_name(node):
            sites.setdefault(common.bound_name(node), []).append(node)
    used = {common.bound_name(node) for node in nodes}
    chosen: dict[str, str] = {}
    left: dict[str, int] = {}
    for name, where in sorted(sites.items()):
        taken = used | set(chosen.values())
        pick = _pick(name, where, hints, taken, scope)
        if pick:
            chosen[name] = pick
        else:
            left[name] = where[0].lineno
    return chosen, left


def _draft(files: Sequence[str], scope: str,
           ) -> tuple[dict[str, dict[str, dict[str, str]]], list[str]]:
    # Draft the whole map.
    table: dict[str, dict[str, dict[str, str]]] = {}
    left: list[str] = []
    for path in files:
        tree = ast.parse(common.read(path))
        for label, function in common.scopes(tree):
            chosen, others = _map_function(function, scope)
            if chosen:
                table.setdefault(path, {})[label] = chosen
            left.extend(f"{path} {label} {name} L{line}"
                        for name, line in others.items())
    return table, left


def main(argv: Sequence[str] | None = None) -> int:
    """Write the map and say what was left.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="namemap")
    parser.add_argument("--scope", default="*.py")
    parser.add_argument("out")
    parser.add_argument("files", nargs="+")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    table, left = _draft(arguments.files, arguments.scope)
    common.write(arguments.out, json.dumps(table, indent=1))
    mapped: list[dict[str, str]] = []
    for functions in table.values():
        mapped.extend(functions.values())
    made = sum(map(len, mapped))
    print(made, "mapped;", len(left), "left")
    print(common.NEWLINE.join(left))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
