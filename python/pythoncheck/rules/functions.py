# python-kind: library
"""The function rules (FUNC).

They judge the size and shape of a function: its complexity, length,
parameters, nesting, defaults, returns and nested functions.
"""

__all__ = [
    "BooleanKeywordOnly",
    "ComplexityLimit",
    "ConsistentReturns",
    "LengthLimit",
    "NestedFunctionUsesLocals",
    "NestingLimit",
    "NoLambdaNames",
    "NoMutableDefaults",
    "NoReduce",
    "ParameterLimit",
    "RULES",
    "ReturnLimit",
]

import ast
import itertools
from typing import override

from pythoncheck import complexity, nodes, scope_model, scopes, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

REDUCE = "reduce"

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
SELF_NAMES = ("self", "cls")
MUTABLE = (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp,
           ast.SetComp, ast.Call)


def _functions(tree: ast.Module) -> list[ast.AST]:
    # List every function and method of a module, nested ones included.
    return [node for node in ast.walk(tree) if isinstance(node, FUNCTIONS)]


def _over(
    tree: ast.Module, source: Source, measure: object, key: str, text: str
) -> base.Outcome:
    # Report each function whose measure passes the threshold of a key.
    limit = standard.THRESHOLDS[key]
    return base.Outcome(True, tuple(
        base.at_node(source, function, text)
        for function in _functions(tree)
        if measure(function) > limit
    ))


class ComplexityLimit(base.TreeRule):
    """FUNC-001: cyclomatic complexity is at most 8."""

    rule_id = "PYT-FUNC-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _over(tree, source, complexity.score, "complexity",
                     "a function with a complexity over the limit")


class LengthLimit(base.TreeRule):
    """FUNC-002: a function is at most 40 lines."""

    rule_id = "PYT-FUNC-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _over(tree, source, complexity.lines, "function lines",
                     "a function longer than the limit")


class ParameterLimit(base.TreeRule):
    """FUNC-003: at most 5 parameters, and more are keyword-only."""

    rule_id = "PYT-FUNC-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _over(tree, source, complexity.parameters, "parameters",
                     "a function with more parameters than the limit")


class NestingLimit(base.TreeRule):
    """FUNC-004: block nesting is at most 3 deep."""

    rule_id = "PYT-FUNC-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _over(tree, source, complexity.nesting, "nesting",
                     "a function with blocks nested deeper than the limit")


class ReturnLimit(base.TreeRule):
    """FUNC-008: at most 4 `return` statements."""

    rule_id = "PYT-FUNC-008"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _over(tree, source, complexity.returns, "returns",
                     "a function with more returns than the limit")


def _defaults(function: ast.AST) -> list[ast.AST]:
    # List the default values of a function, none left out.
    arguments = function.args
    values = arguments.defaults + arguments.kw_defaults
    return [value for value in values if value is not None]


class NoMutableDefaults(base.TreeRule):
    """FUNC-005: no mutable default and no call as a default."""

    rule_id = "PYT-FUNC-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        values = itertools.chain.from_iterable(
            _defaults(function) for function in _functions(tree)
        )
        return base.Outcome(True, tuple(
            base.at_node(source, value, "a mutable default or a call")
            for value in values
            if isinstance(value, MUTABLE)
        ))


def _enclosing_reads(
    scope: scope_model.Scope, facts: scope_model.Analysis
) -> list[scope_model.Read]:
    # List the reads in a scope, or in code inside it, that resolve to
    # the scope around it and are not `self` or `cls`.
    found = []
    for read in facts.reads:
        if read.home is not scope.parent or read.name in SELF_NAMES:
            continue
        inside = read.scope
        while inside is not None and inside is not scope:
            inside = inside.parent
        if inside is scope:
            found.append(read)
    return found


class NestedFunctionUsesLocals(base.TreeRule):
    """FUNC-006: a nested function reads a local of its parent."""

    rule_id = "PYT-FUNC-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        facts = scopes.analyse(tree)
        return base.Outcome(True, tuple(
            base.at_node(source, scope.node, "a nested function that uses "
                         "no local of the function around it")
            for scope in facts.scopes
            if scope.kind == "function"
            and scope.parent is not None
            and scope.parent.kind == "function"
            and not _enclosing_reads(scope, facts)
        ))


def _assigns_a_name(node: ast.AST) -> bool:
    # Does an assignment bind a plain name?
    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
    return any(isinstance(target, ast.Name) for target in targets)


class NoLambdaNames(base.TreeRule):
    """FUNC-007: no lambda is assigned to a name."""

    rule_id = "PYT-FUNC-007"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a lambda assigned to a name")
            for node in ast.walk(tree)
            if isinstance(node, (ast.Assign, ast.AnnAssign))
            and isinstance(node.value, ast.Lambda)
            and _assigns_a_name(node)
        ))


def _is_boolean(item: ast.arg, default: ast.AST | None) -> bool:
    # Is a parameter a boolean, by its annotation or its default?
    if isinstance(item.annotation, ast.Name) and item.annotation.id == "bool":
        return True
    return isinstance(default, ast.Constant) and isinstance(
        default.value, bool)


def _positional_with_defaults(
    function: ast.AST,
) -> list[tuple[ast.arg, ast.AST | None]]:
    # Pair each positional parameter with its default, or with None.
    arguments = function.args
    positional = arguments.posonlyargs + arguments.args
    defaults = [None] * (len(positional) - len(arguments.defaults))
    return list(
        zip(positional, defaults + list(arguments.defaults), strict=False)
    )


class BooleanKeywordOnly(base.TreeRule):
    """FUNC-009: a boolean parameter is keyword-only."""

    rule_id = "PYT-FUNC-009"
    profiles = ("L",)

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        pairs = itertools.chain.from_iterable(
            _positional_with_defaults(function)
            for function in _functions(tree)
        )
        return base.Outcome(True, tuple(
            base.at_node(source, item, "a boolean parameter that is not "
                         "keyword-only")
            for item, default in pairs
            if _is_boolean(item, default)
        ))


def _reduce_imported(tree: ast.Module) -> bool:
    # Does the file import `reduce` from `functools`?
    return any(
        isinstance(node, ast.ImportFrom) and node.module == "functools"
        and any(alias.name == REDUCE for alias in node.names)
        for node in ast.walk(tree)
    )


class NoReduce(base.TreeRule):
    """FUNC-010: no `functools.reduce`."""

    rule_id = "PYT-FUNC-010"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        imported = _reduce_imported(tree)
        found = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            dotted = (isinstance(func, ast.Attribute)
                      and func.attr == REDUCE
                      and nodes.is_name(func.value, "functools"))
            plain = imported and nodes.is_name(func, REDUCE)
            if dotted or plain:
                found.append(base.at_node(
                    source, node, "a call of `functools.reduce`"))
        return base.Outcome(True, tuple(found))


def _return_nodes(function: ast.AST) -> list[ast.Return]:
    # List the `return` statements of a function, but not nested ones.
    found = [node for node in nodes.own_nodes(function)
             if isinstance(node, ast.Return)]
    return sorted(found, key=lambda item: (item.lineno, item.col_offset))


def _yields(function: ast.AST) -> bool:
    # Does a function yield?
    return any(isinstance(node, (ast.Yield, ast.YieldFrom))
               for node in nodes.own_nodes(function))


class ConsistentReturns(base.TreeRule):
    """FUNC-011: every return gives a value, or none does."""

    rule_id = "PYT-FUNC-011"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for function in _functions(tree):
            found += self._mixed(function, source)
        return base.Outcome(True, tuple(found))

    def _mixed(
        self, function: ast.AST, source: Source
    ) -> list[base.Finding]:
        # Report the bare returns of a function that returns values too.
        if _yields(function):
            return []
        returns = _return_nodes(function)
        bare = [item for item in returns if item.value is None]
        if bare and len(bare) < len(returns):
            return [base.at_node(source, item, "a return with no value in "
                                 "a function that returns values")
                    for item in bare]
        return []


RULES = (
    ComplexityLimit,
    LengthLimit,
    ParameterLimit,
    NestingLimit,
    NoMutableDefaults,
    NestedFunctionUsesLocals,
    NoLambdaNames,
    ReturnLimit,
    BooleanKeywordOnly,
    NoReduce,
    ConsistentReturns,
)
