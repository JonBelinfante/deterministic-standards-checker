#!/usr/bin/env python3
# python-kind: script
"""List the small breaks that can be made to one rule's logic.

Usage:
    INTERPRETER -B -m tools.agent_tools.mutants MODULE RULE-ID

MODULE is the file that holds the rule's class. `mutate` runs this under
the flavour's own interpreter, because only that interpreter can parse
the flavour's code. The breaks are made to the rule's class and to what
it uses from the same module: a comparison moved, a whole number raised
by one, `and` and `or` swapped, a condition negated, and a `return`,
`break` or `continue` inside an `if` removed.

Exit codes:
    0  the breaks were printed as JSON.
    2  the module has no class for the rule.
"""

from __future__ import annotations

import argparse
import ast
from collections.abc import Iterator, Sequence
import copy
from dataclasses import dataclass
import itertools
import json
from pathlib import Path
import sys

ENCODING = "utf-8"
EXIT_OK = 0
EXIT_USAGE = 2
RULE_ID = "rule_id"
SWAPS: dict[type[ast.cmpop], type[ast.cmpop]] = {
    ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn,
    ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is,
}
JUMPS = (ast.Return, ast.Break, ast.Continue)


@dataclass(frozen=True)
class _Change:
    node: ast.AST
    text: str


def _rule_of(node: ast.stmt) -> object:
    # The identifier a top-level class gives itself, or None.
    body = node.body if isinstance(node, ast.ClassDef) else []
    for item in body:
        named = isinstance(item, ast.Assign) and RULE_ID in _defined(item)
        if named and isinstance(item.value, ast.Constant):
            return item.value.value
    return None


def _defined(node: ast.stmt) -> list[str]:
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        return [node.name]
    targets: list[ast.expr] = []
    if isinstance(node, ast.Assign):
        targets = node.targets
    elif isinstance(node, ast.AnnAssign):
        targets = [node.target]
    return [item.id for item in targets if isinstance(item, ast.Name)]


def _table(tree: ast.Module) -> dict[str, ast.stmt]:
    # Each name the module defines at the top, with its definition.
    table: dict[str, ast.stmt] = {}
    for node in tree.body:
        table.update(dict.fromkeys(_defined(node), node))
    table.pop("RULES", None)
    table.pop("__all__", None)
    return table


def _used(tree: ast.Module, rule: str) -> list[ast.stmt]:
    # The rule's class and every definition it reaches by name, without
    # going into the classes of other rules.
    table = _table(tree)
    waiting = [node for node in tree.body if _rule_of(node) == rule]
    found: list[ast.stmt] = []
    while waiting:
        node = waiting.pop()
        if node in found:
            continue
        found.append(node)
        waiting += _reached(node, table, rule)
    return sorted(found, key=lambda item: item.lineno)


def _reached(
    node: ast.stmt, table: dict[str, ast.stmt], rule: str
) -> list[ast.stmt]:
    # The definitions a node names that are not another rule's class.
    names = [item.id for item in ast.walk(node) if isinstance(item, ast.Name)]
    named = [table[name] for name in names if name in table]
    return [item for item in named if _rule_of(item) in (None, rule)]


def _expression(node: ast.AST) -> str:
    return f"({ast.unparse(node)})"


def _comparisons(node: ast.AST) -> Iterator[_Change]:
    if not isinstance(node, ast.Compare):
        return
    for index, operator in enumerate(node.ops):
        swapped = copy.deepcopy(node)
        swapped.ops[index] = SWAPS[type(operator)]()
        yield _Change(node, _expression(swapped))


def _numbers(node: ast.AST) -> Iterator[_Change]:
    if isinstance(node, ast.Constant) and type(node.value) is int:
        yield _Change(node, str(node.value + 1))


def _junctions(node: ast.AST) -> Iterator[_Change]:
    if not isinstance(node, ast.BoolOp):
        return
    swapped = copy.deepcopy(node)
    swapped.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
    yield _Change(node, _expression(swapped))


def _conditions(node: ast.AST) -> Iterator[_Change]:
    if isinstance(node, (ast.If, ast.IfExp)):
        yield _Change(node.test, f"(not ({ast.unparse(node.test)}))")


def _jumps(node: ast.AST) -> Iterator[_Change]:
    if not isinstance(node, ast.If):
        return
    for statement in node.body + node.orelse:
        if isinstance(statement, JUMPS):
            yield _Change(statement, "pass")


OPERATORS = (_comparisons, _numbers, _junctions, _conditions, _jumps)


def _nodes(node: ast.AST) -> Iterator[ast.AST]:
    # Like ast.walk, but not into f-strings, whose positions are not
    # reliable before 3.12.
    if isinstance(node, ast.JoinedStr):
        return
    yield node
    for child in ast.iter_child_nodes(node):
        yield from _nodes(child)


def _changes(definitions: list[ast.stmt]) -> Iterator[_Change]:
    for definition in definitions:
        for node in _nodes(definition):
            for operator in OPERATORS:
                yield from operator(node)


def _span(node: ast.AST, starts: list[int]) -> tuple[int, int]:
    first = starts[node.lineno - 1] + node.col_offset
    last = starts[(node.end_lineno or node.lineno) - 1]
    return first, last + (node.end_col_offset or 0)


def _parses(source: bytes) -> bool:
    try:
        ast.parse(source)
    except SyntaxError:
        return False
    return True


def _mutant(
    change: _Change, source: bytes, starts: list[int]
) -> dict[str, object] | None:
    start, end = _span(change.node, starts)
    broken = source[:start] + change.text.encode(ENCODING) + source[end:]
    if not _parses(broken):
        return None
    return {
        "line": change.node.lineno,
        "before": source[start:end].decode(ENCODING),
        "after": change.text,
        "start": start,
        "end": end,
    }


def _report(source: bytes, rule: str) -> dict[str, object] | None:
    definitions = _used(ast.parse(source), rule)
    if not definitions:
        return None
    lengths = map(len, source.splitlines(keepends=True))
    starts = list(itertools.accumulate(lengths, initial=0))
    found = [
        _mutant(change, source, starts) for change in _changes(definitions)
    ]
    mutants = sorted(
        (item for item in found if item is not None),
        key=lambda item: (item["start"], item["end"], item["after"]),
    )
    ranges = [[node.lineno, node.end_lineno] for node in definitions]
    return {"definitions": ranges, "mutants": mutants}


def main(argv: Sequence[str] | None = None) -> int:
    """Print the breaks for the rule that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(
        prog="mutants", description="List the breaks for one rule."
    )
    parser.add_argument("module", type=Path)
    parser.add_argument("rule", metavar="RULE-ID")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    report = _report(arguments.module.read_bytes(), arguments.rule)
    if report is None:
        print(f"mutants: no class for {arguments.rule}", file=sys.stderr)
        return EXIT_USAGE
    print(json.dumps(report, indent=2, sort_keys=True))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
