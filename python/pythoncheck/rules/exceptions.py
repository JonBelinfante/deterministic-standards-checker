# python-kind: library
"""The exception rules (ERR): catching, raising, `finally` and exit."""

__all__ = [
    "AssertOutsideTests",
    "BareExcept",
    "BroadExcept",
    "CauseOfRaise",
    "CompareErrno",
    "EmptyHandler",
    "ExceptionNotRaised",
    "ExitOutsideMain",
    "JumpInFinally",
    "LongTry",
    "RULES",
    "RaiseBroadException",
    "RootException",
]

import ast
from typing import override

from pythoncheck import entrypoint, nodes, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

TRIES = (ast.Try, ast.TryStar)
LOOPS = (ast.For, ast.AsyncFor, ast.While)
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
               ast.Lambda)
BROAD = frozenset({"Exception", "BaseException"})
HANDLERS = (ast.ExceptHandler,)


def _handlers(tree: ast.Module) -> list[ast.AST]:
    # List the `except` clauses of a file.
    return base.find(tree, HANDLERS)


def _inside(handler: ast.ExceptHandler) -> list[ast.AST]:
    # List what a handler holds, but not what inner handlers hold.
    return nodes.walk_outside(handler, (*DEFINITIONS, *HANDLERS))


class BareExcept(base.TreeRule):
    """ERR-001: no bare `except:`."""

    rule_id = "PYT-ERR-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [item for item in _handlers(tree) if item.type is None],
            source, "a bare `except:`")


def _is_broad(handler: ast.ExceptHandler) -> bool:
    # Does a handler catch `Exception` or `BaseException`?
    caught = handler.type
    parts = caught.elts if isinstance(caught, ast.Tuple) else [caught]
    return any(nodes.call_name(item) in BROAD for item in parts)


def _reraises(handler: ast.ExceptHandler) -> bool:
    # Does a handler raise again, or raise another exception?
    return any(isinstance(item, ast.Raise) for item in _inside(handler))


class BroadExcept(base.TreeRule):
    """ERR-002: `except Exception` only if the handler raises again."""

    rule_id = "PYT-ERR-002"
    profiles = base.ONLY_LIBRARIES

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [item for item in _handlers(tree)
             if item.type is not None and _is_broad(item)
             and not _reraises(item)],
            source, "a broad `except` that does not raise again")


def _does_nothing(statement: ast.AST) -> bool:
    # Is a statement `pass`, `continue` or `...`?
    if isinstance(statement, (ast.Pass, ast.Continue)):
        return True
    return (isinstance(statement, ast.Expr)
            and isinstance(statement.value, ast.Constant)
            and statement.value.value is Ellipsis)


class EmptyHandler(base.TreeRule):
    """ERR-003: no handler that only passes, continues or has `...`."""

    rule_id = "PYT-ERR-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [item for item in _handlers(tree)
             if all(_does_nothing(part) for part in item.body)],
            source, "a handler that does nothing")


def _names_cause(cause: ast.AST | None, name: str | None) -> bool:
    # Is a cause `None`, or the name that the handler binds?
    if isinstance(cause, ast.Constant):
        return cause.value is None
    return name is not None and nodes.is_name(cause, name)


def _lacks_cause(item: ast.Raise, name: str | None) -> bool:
    # Is a `raise` one that has no `from` as the rule asks?
    if item.exc is None or (name and nodes.is_name(item.exc, name)):
        return False
    return not _names_cause(item.cause, name)


class CauseOfRaise(base.TreeRule):
    """ERR-004: a `raise` in a handler has `from`."""

    rule_id = "PYT-ERR-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(_causeless(tree), source,
                           "a `raise` in a handler with no `from`")


def _causeless(tree: ast.Module) -> list[ast.AST]:
    # List the `raise` statements of handlers that need a `from`.
    found: dict[int, ast.AST] = {}
    for handler in _handlers(tree):
        for part in _inside(handler):
            if isinstance(part, ast.Raise) and _lacks_cause(
                    part, handler.name):
                found[id(part)] = part
    return list(found.values())


def _jumps(node: ast.AST) -> list[ast.AST]:
    # List the `return`, `break` and `continue` of a `finally` block.
    wrapper = ast.Module(body=node.finalbody, type_ignores=[])
    found = [part for part in nodes.walk_outside(wrapper, DEFINITIONS)
             if isinstance(part, ast.Return)]
    loops = (*DEFINITIONS, *LOOPS)
    found += [part for part in nodes.walk_outside(wrapper, loops)
              if isinstance(part, (ast.Break, ast.Continue))]
    return found


class JumpInFinally(base.TreeRule):
    """ERR-005: no `return`, `break` or `continue` in `finally`."""

    rule_id = "PYT-ERR-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found: dict[int, ast.AST] = {}
        for node in base.find(tree, TRIES):
            found.update({id(part): part for part in _jumps(node)})
        return base.report(list(found.values()), source,
                           "a jump out of a `finally` block")


class LongTry(base.TreeRule):
    """ERR-006: a `try` body has at most 5 statements."""

    rule_id = "PYT-ERR-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        limit = standard.THRESHOLDS["try body"]
        return base.report(
            [node for node in base.find(tree, TRIES)
             if len(node.body) > limit],
            source, "a `try` body that is too long")


class RootException(base.TreeRule):
    """ERR-007: a custom exception is not a `BaseException`."""

    rule_id = "PYT-ERR-007"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.ClassDef,))
             if any(nodes.call_name(item) == "BaseException"
                    for item in node.bases)],
            source, "a class that derives from `BaseException`")


def _is_exit(node: ast.AST) -> bool:
    # Is a node `sys.exit(...)` or a `raise` of `SystemExit`?
    if isinstance(node, ast.Raise):
        target = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
        return nodes.is_name(target, "SystemExit")
    return (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "exit"
            and nodes.is_name(node.func.value, "sys"))


class ExitOutsideMain(base.TreeRule):
    """ERR-008: `sys.exit` and `raise SystemExit` only in `main()`."""

    rule_id = "PYT-ERR-008"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        allowed = entrypoint.inside_main(tree, guarded=True)
        return base.report(
            [node for node in ast.walk(tree)
             if _is_exit(node) and id(node) not in allowed],
            source, "an exit outside `main()`")


class AssertOutsideTests(base.TreeRule):
    """ERR-009: no `assert` outside tests."""

    rule_id = "PYT-ERR-009"
    profiles = base.NOT_TESTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(base.find(tree, (ast.Assert,)), source,
                           "an `assert` that `python -O` removes")


def _raised_name(item: ast.Raise) -> str:
    # Give the builtin name that a `raise` raises, or an empty string.
    target = item.exc.func if isinstance(item.exc, ast.Call) else item.exc
    if isinstance(target, ast.Name):
        return target.id
    if isinstance(target, ast.Attribute) and nodes.is_name(
            target.value, "builtins"):
        return target.attr
    return ""


class RaiseBroadException(base.TreeRule):
    """ERR-010: never raise `Exception` or `BaseException` itself."""

    rule_id = "PYT-ERR-010"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.Raise,))
             if node.exc is not None and _raised_name(node) in BROAD],
            source, "a raise of a class that is too broad")


def _is_exception_name(name: str) -> bool:
    # Is a name one that an exception class has?
    return (name.endswith(("Error", "Exception", "Warning"))
            or name in standard.OTHER_EXCEPTIONS)


class ExceptionNotRaised(base.TreeRule):
    """ERR-011: no exception that is built and not raised."""

    rule_id = "PYT-ERR-011"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.Expr,))
             if isinstance(node.value, ast.Call)
             and _is_exception_name(nodes.call_name(node.value))],
            source, "an exception that is built and not raised")


def _has_errno(node: ast.Compare) -> bool:
    # Does a comparison have an `.errno` attribute on either side?
    return any(isinstance(item, ast.Attribute) and item.attr == "errno"
               for item in [node.left, *node.comparators])


class CompareErrno(base.TreeRule):
    """ERR-012: no comparison of `.errno`."""

    rule_id = "PYT-ERR-012"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.Compare,))
             if _has_errno(node)],
            source, "a comparison of `.errno`")


RULES = (
    BareExcept,
    BroadExcept,
    EmptyHandler,
    CauseOfRaise,
    JumpInFinally,
    LongTry,
    RootException,
    ExitOutsideMain,
    AssertOutsideTests,
    RaiseBroadException,
    ExceptionNotRaised,
    CompareErrno,
)
