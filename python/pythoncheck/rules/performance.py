# python-kind: library
"""The performance rules (PERF): forms that do more work than needed."""

__all__ = [
    "AnyOfAList",
    "ListAroundAComprehension",
    "LenAsTruth",
    "LiteralMembership",
    "RULES",
    "SortedForOne",
    "StringConcatenation",
]

import ast
from typing import override

from pythoncheck import nodes
from pythoncheck.rules import base
from pythoncheck.sources import Source

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
LOOPS = (ast.For, ast.AsyncFor, ast.While)
LISTS = (ast.ListComp, ast.GeneratorExp)


def _is_call(node: ast.AST, name: str) -> bool:
    # Is a node a call of a plain name that has one argument?
    return (isinstance(node, ast.Call) and nodes.is_name(node.func, name)
            and len(node.args) == 1 and not node.keywords)


def _is_end(index: ast.AST) -> bool:
    # Is an index the first item, `0`, or the last one, `-1`?
    if isinstance(index, ast.UnaryOp) and isinstance(index.op, ast.USub):
        return nodes.is_number(index.operand, 1)
    return nodes.is_number(index, 0)


class SortedForOne(base.TreeRule):
    """PERF-001: `min` or `max`, not `sorted(x)[0]` or `[-1]`."""

    rule_id = "PYT-PERF-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.Subscript,))
             if isinstance(node.value, ast.Call)
             and nodes.is_name(node.value.func, "sorted")
             and _is_end(node.slice)],
            source, "a sort that is used to read one item")


class LiteralMembership(base.TreeRule):
    """PERF-002: a tuple or a set, not a list, in `x in [a, b]`."""

    rule_id = "PYT-PERF-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.Compare,))
             if isinstance(node.ops[0], (ast.In, ast.NotIn))
             and isinstance(node.comparators[0], ast.List)
             and node.comparators[0].elts
             and nodes.is_literal(node.comparators[0])],
            source, "a test of membership in a list literal")


def _is_len_test(node: ast.Compare) -> bool:
    # Is a node `len(x) == 0` or `len(x) > 0`?
    return (len(node.ops) == 1
            and isinstance(node.ops[0], (ast.Eq, ast.Gt))
            and _is_call(node.left, "len")
            and nodes.is_number(node.comparators[0], 0))


def _bare_len(test: ast.AST) -> bool:
    # Is a condition `len(x)` or `not len(x)`?
    while isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        test = test.operand
    return _is_call(test, "len")


def _tests(tree: ast.Module) -> list[ast.AST]:
    # List the conditions of the `if`, `while`, `assert` and `if` forms.
    kinds = (ast.If, ast.While, ast.IfExp, ast.Assert)
    return [node.test for node in base.find(tree, kinds)
            if _bare_len(node.test)]


class LenAsTruth(base.TreeRule):
    """PERF-003: `not x` or `x`, not a comparison of `len(x)` with 0."""

    rule_id = "PYT-PERF-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = [node for node in base.find(tree, (ast.Compare,))
                 if _is_len_test(node)]
        found += _tests(tree)
        found.sort(key=lambda node: (node.lineno, node.col_offset))
        return base.report(found, source, "the length used as a truth test")


class AnyOfAList(base.TreeRule):
    """PERF-004: a generator, not a list, in `any` and `all`."""

    rule_id = "PYT-PERF-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.Call,))
             if (_is_call(node, "any") or _is_call(node, "all"))
             and isinstance(node.args[0], (ast.ListComp, ast.List))],
            source, "a list built for `any` or `all`")


def _is_wrapped(node: ast.AST) -> bool:
    # Is a node `list(...)` around a comprehension or a generator?
    return _is_call(node, "list") and isinstance(node.args[0], LISTS)


class ListAroundAComprehension(base.TreeRule):
    """PERF-005: no `list(...)` around a comprehension or in a loop."""

    rule_id = "PYT-PERF-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = {id(node): node for node in base.find(tree, (ast.Call,))
                 if _is_wrapped(node)}
        found.update({id(node): node for node in nodes.loop_iterables(tree)
                      if _is_call(node, "list")})
        ordered = sorted(found.values(),
                         key=lambda node: (node.lineno, node.col_offset))
        return base.report(ordered, source, "a list built to be rebuilt")


def _is_text(value: ast.AST) -> bool:
    # Is a node a string, an f-string or a call that makes a string?
    return (isinstance(value, ast.JoinedStr)
            or (isinstance(value, ast.Constant)
                and isinstance(value.value, str))
            or any(_is_call(value, name) for name in ("str", "repr")))


def _text_names(parts: list[ast.AST]) -> set[str]:
    # Collect the names that a scope sets to a string.
    return {item.targets[0].id for item in parts
            if isinstance(item, ast.Assign) and _is_text(item.value)
            and isinstance(item.targets[0], ast.Name)}


def _additions(parts: list[ast.AST]) -> list[ast.AugAssign]:
    # List the `+=` statements that are inside a loop of a scope.
    found: dict[int, ast.AugAssign] = {}
    for loop in (item for item in parts if isinstance(item, LOOPS)):
        found.update({id(item): item for item in nodes.own_nodes(loop)
                      if isinstance(item, ast.AugAssign)
                      and isinstance(item.op, ast.Add)})
    return list(found.values())


def _concatenations(scope: ast.AST) -> list[ast.AugAssign]:
    # List the `+=` of a string in a loop of one scope.
    parts = nodes.own_nodes(scope)
    texts = _text_names(parts)
    return [item for item in _additions(parts)
            if _is_text(item.value)
            or (isinstance(item.target, ast.Name)
                and item.target.id in texts)]


class StringConcatenation(base.TreeRule):
    """PERF-006: no string `+=` in a loop."""

    rule_id = "PYT-PERF-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found: list[ast.AST] = []
        for scope in [tree, *base.find(tree, FUNCTIONS)]:
            found.extend(_concatenations(scope))
        found.sort(key=lambda node: (node.lineno, node.col_offset))
        return base.report(found, source, "a string joined with `+=`")


RULES = (
    SortedForOne,
    LiteralMembership,
    LenAsTruth,
    AnyOfAList,
    ListAroundAComprehension,
    StringConcatenation,
)
