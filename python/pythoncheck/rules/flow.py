# python-kind: library
"""The control-flow rules (FLOW).

They judge comprehensions, loops, branches, `match`, `global` and
statements that do nothing.
"""

__all__ = [
    "BoundedComprehensions",
    "ComprehensionNotForEffects",
    "ForeverLoopsBreak",
    "JoinedConditions",
    "JoinedContexts",
    "LoopBecomesComprehension",
    "MatchEndsWithWildcard",
    "NoElseAfterExit",
    "NoGlobals",
    "NoLoopElse",
    "NoPointlessReturn",
    "NoUselessStatements",
    "RULES",
    "ReturnTheCondition",
    "StrictZip",
    "SwitchBecomesMatch",
]

import ast
from typing import override

from pythoncheck import nodes
from pythoncheck.rules import base
from pythoncheck.sources import Source

COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
EXITS = (ast.Return, ast.Raise, ast.Break, ast.Continue)
LOOPS = (ast.For, ast.AsyncFor, ast.While)
WITHS = (ast.With, ast.AsyncWith)
USELESS = (ast.Name, ast.Attribute, ast.Compare, ast.BinOp, ast.BoolOp,
           ast.Tuple, ast.List, ast.Set, ast.Dict)


def _find(
    tree: ast.Module, kinds: tuple[type[ast.AST], ...]
) -> list[ast.AST]:
    # List the nodes of the given kinds, in the order of the tree.
    found = [node for node in ast.walk(tree) if isinstance(node, kinds)]
    return sorted(found, key=lambda node: (node.lineno, node.col_offset))


def _report(
    nodes_: list[ast.AST], source: Source, detail: str
) -> base.Outcome:
    # Make an outcome that has a finding at each node.
    return base.Outcome(True, tuple(
        base.at_node(source, node, detail) for node in nodes_))


class BoundedComprehensions(base.TreeRule):
    """FLOW-001: one `for` and at most one `if` in a comprehension."""

    rule_id = "PYT-FLOW-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, COMPREHENSIONS)
             if len(node.generators) > 1
             or sum(len(item.ifs) for item in node.generators) > 1],
            source, "a comprehension with more than one `for` or `if`")


class ComprehensionNotForEffects(base.TreeRule):
    """FLOW-002: no comprehension that is a statement."""

    rule_id = "PYT-FLOW-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Expr,))
             if isinstance(node.value, COMPREHENSIONS)],
            source, "a comprehension used for its side effects")


def _is_append(statement: ast.AST) -> bool:
    # Is a statement a call of `.append(...)`?
    return (isinstance(statement, ast.Expr)
            and isinstance(statement.value, ast.Call)
            and isinstance(statement.value.func, ast.Attribute)
            and statement.value.func.attr == "append")


def _only_appends(loop: ast.AST) -> bool:
    # Does a loop body only append, perhaps under one `if`?
    body = loop.body
    if len(body) != 1:
        return False
    inner = body[0]
    if isinstance(inner, ast.If) and not inner.orelse:
        return len(inner.body) == 1 and _is_append(inner.body[0])
    return _is_append(inner)


class LoopBecomesComprehension(base.TreeRule):
    """FLOW-003: a loop that only appends is a comprehension."""

    rule_id = "PYT-FLOW-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.For, ast.AsyncFor))
             if not node.orelse and _only_appends(node)],
            source, "a loop that only appends to a list")


def _literal_comparison(test: ast.AST) -> str:
    # Give the name of a test such as `name == 1`, or an empty string.
    if not (isinstance(test, ast.Compare) and len(test.ops) == 1):
        return ""
    left = test.left
    if isinstance(left, ast.Name) and isinstance(test.ops[0], ast.Eq):
        return left.id if nodes.is_literal(test.comparators[0]) else ""
    return ""


def _isinstance_name(test: ast.AST) -> str:
    # Give the name of a test such as `isinstance(name, int)`.
    if (isinstance(test, ast.Call) and nodes.is_name(test.func, "isinstance")
            and test.args and isinstance(test.args[0], ast.Name)):
        return test.args[0].id
    return ""


def _compared_name(test: ast.AST) -> str:
    # Give the name that a test compares with a literal or `isinstance`.
    return _literal_comparison(test) or _isinstance_name(test)


def _chain(node: ast.If) -> list[ast.If]:
    # List the `if` and the `elif` branches of a chain.
    found = [node]
    while len(found[-1].orelse) == 1 and isinstance(
        found[-1].orelse[0], ast.If
    ):
        found.append(found[-1].orelse[0])
    return found


def _nested_branches(tree: ast.Module) -> set[int]:
    # Collect the identity of the `elif` branches, which are not chains.
    found: set[int] = set()
    for node in _find(tree, (ast.If,)):
        for item in _chain(node)[1:]:
            found.add(id(item))
    return found


def _is_switch(node: ast.If) -> bool:
    # Is a chain of four or more branches on one name?
    chain = _chain(node)
    names = {_compared_name(item.test) for item in chain}
    return len(chain) >= 4 and len(names) == 1 and "" not in names


class SwitchBecomesMatch(base.TreeRule):
    """FLOW-004: four branches on one name are a `match`."""

    rule_id = "PYT-FLOW-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        nested = _nested_branches(tree)
        return _report(
            [node for node in _find(tree, (ast.If,))
             if id(node) not in nested and _is_switch(node)],
            source, "a chain of branches on one name")


def _is_wildcard(case: ast.match_case) -> bool:
    # Is a case `case _:`?
    pattern = case.pattern
    return (isinstance(pattern, ast.MatchAs) and pattern.pattern is None
            and pattern.name is None and case.guard is None)


class MatchEndsWithWildcard(base.TreeRule):
    """FLOW-005: a `match` ends with `case _:`."""

    rule_id = "PYT-FLOW-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Match,))
             if not _is_wildcard(node.cases[-1])],
            source, "a `match` that does not end with `case _:`")


class NoElseAfterExit(base.TreeRule):
    """FLOW-006: no `else` after a branch that leaves."""

    rule_id = "PYT-FLOW-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.If,))
             if node.orelse and isinstance(node.body[-1], EXITS)],
            source, "an `else` after a branch that leaves")


class NoLoopElse(base.TreeRule):
    """FLOW-007: no `else` on a loop."""

    rule_id = "PYT-FLOW-007"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, LOOPS) if node.orelse],
            source, "a loop with an `else`")


def _breaks(loop: ast.AST) -> bool:
    # Does a loop body hold a `break` that leaves this loop?
    pending = list(loop.body)
    while pending:
        node = pending.pop()
        if isinstance(node, ast.Break):
            return True
        if not isinstance(node, (*LOOPS, *FUNCTIONS, ast.ClassDef)):
            pending.extend(ast.iter_child_nodes(node))
    return False


def _is_true(test: ast.AST) -> bool:
    # Is a test the constant `True` or 1?
    return isinstance(test, ast.Constant) and test.value in (True, 1) and (
        test.value is not False)


class ForeverLoopsBreak(base.TreeRule):
    """FLOW-008: a `while True` has a `break`."""

    rule_id = "PYT-FLOW-008"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.While,))
             if _is_true(node.test) and not _breaks(node)],
            source, "a `while True` with no `break`")


class NoGlobals(base.TreeRule):
    """FLOW-009: no `global` and no `nonlocal`."""

    rule_id = "PYT-FLOW-009"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            _find(tree, (ast.Global, ast.Nonlocal)), source,
            "a `global` or `nonlocal` statement")


def _owners(tree: ast.Module) -> set[int]:
    # Collect the identity of the docstring statements.
    return {
        id(node.body[0]) for node in ast.walk(tree)
        if isinstance(node, (ast.Module, ast.ClassDef, *FUNCTIONS))
        and node.body and nodes.is_docstring(node.body[0])
    }


def _does_nothing(value: ast.AST) -> bool:
    # Is an expression one that has no effect, such as a name?
    if isinstance(value, ast.Constant):
        return value.value is not Ellipsis
    return isinstance(value, USELESS)


class NoUselessStatements(base.TreeRule):
    """FLOW-010: no expression statement that does nothing."""

    rule_id = "PYT-FLOW-010"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        docstrings = _owners(tree)
        return _report(
            [node for node in _find(tree, (ast.Expr,))
             if id(node) not in docstrings and _does_nothing(node.value)],
            source, "a statement that does nothing")


class JoinedConditions(base.TreeRule):
    """FLOW-011: an `if` that holds only an `if` joins the tests."""

    rule_id = "PYT-FLOW-011"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.If,))
             if not node.orelse and len(node.body) == 1
             and isinstance(node.body[0], ast.If)
             and not node.body[0].orelse],
            source, "an `if` whose only statement is an `if`")


def _bool_value(statement: ast.AST) -> bool | None:
    # Give the boolean that a statement returns, if it returns one.
    if isinstance(statement, ast.Return) and isinstance(
        statement.value, ast.Constant
    ) and isinstance(statement.value.value, bool):
        return statement.value.value
    return None


def _returns_the_test(node: ast.If, following: ast.AST | None) -> bool:
    # Does an `if` return `True` and then `False`, or the reverse?
    if len(node.body) != 1 or _bool_value(node.body[0]) is None:
        return False
    first = _bool_value(node.body[0])
    other = node.orelse[0] if node.orelse else following
    if node.orelse and len(node.orelse) != 1:
        return False
    return other is not None and _bool_value(other) == (not first)


def _blocks(tree: ast.Module) -> list[list[ast.AST]]:
    # List every list of statements of a module.
    found = []
    for node in ast.walk(tree):
        for name in ("body", "orelse", "finalbody"):
            block = getattr(node, name, None)
            if isinstance(block, list) and block and isinstance(
                block[0], ast.stmt
            ):
                found.append(block)
    return found


class ReturnTheCondition(base.TreeRule):
    """FLOW-012: a test that returns `True` or `False` is returned."""

    rule_id = "PYT-FLOW-012"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for block in _blocks(tree):
            for index, statement in enumerate(block):
                after = block[index + 1:index + 2]
                following = after[0] if after else None
                if isinstance(statement, ast.If) and _returns_the_test(
                    statement, following
                ):
                    found.append(statement)
        found.sort(key=lambda node: (node.lineno, node.col_offset))
        return _report(found, source, "a test returned as `True` or `False`")


class JoinedContexts(base.TreeRule):
    """FLOW-013: a `with` that holds only a `with` is one `with`."""

    rule_id = "PYT-FLOW-013"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, WITHS)
             if len(node.body) == 1 and isinstance(node.body[0], WITHS)],
            source, "a `with` whose only statement is a `with`")


def _is_nothing(statement: ast.AST) -> bool:
    # Is a statement `return` or `return None`?
    if not isinstance(statement, ast.Return):
        return False
    value = statement.value
    return value is None or (
        isinstance(value, ast.Constant) and value.value is None)


class NoPointlessReturn(base.TreeRule):
    """FLOW-014: no useless `return` at the end of a function."""

    rule_id = "PYT-FLOW-014"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for function in _find(tree, FUNCTIONS):
            returns = [node for node in nodes.own_nodes(function)
                       if isinstance(node, ast.Return)]
            valued = [node for node in returns if not _is_nothing(node)]
            last = function.body[-1]
            if not valued and _is_nothing(last):
                found.append(last)
        return _report(found, source, "a `return` at the end of a function "
                       "that returns nothing")


class StrictZip(base.TreeRule):
    """FLOW-015: `zip` passes `strict=`."""

    rule_id = "PYT-FLOW-015"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Call,))
             if nodes.is_name(node.func, "zip")
             and all(item.arg != "strict" for item in node.keywords)],
            source, "a `zip` with no `strict=`")


RULES = (
    BoundedComprehensions,
    ComprehensionNotForEffects,
    LoopBecomesComprehension,
    SwitchBecomesMatch,
    MatchEndsWithWildcard,
    NoElseAfterExit,
    NoLoopElse,
    ForeverLoopsBreak,
    NoGlobals,
    NoUselessStatements,
    JoinedConditions,
    ReturnTheCondition,
    JoinedContexts,
    NoPointlessReturn,
    StrictZip,
)
