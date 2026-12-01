# python-kind: library
"""The logging rules (LOG): the logger, its calls and `print`."""

__all__ = [
    "LazyArguments",
    "LoggerForm",
    "NoPrintInLibraries",
    "NoRootLogger",
    "RULES",
    "SetupInMain",
    "UseException",
]

import ast
from typing import override

from pythoncheck import entrypoint, nodes, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

LOGGER = "logger"
ROOT = "logging"
SETUP = frozenset({"basicConfig", "addHandler", "dictConfig", "fileConfig"})
HANDLERS = (ast.ExceptHandler,)
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
               ast.Lambda)


def _is_logger_name(name: str) -> bool:
    # Is a name one that a logger or the `logging` module has?
    lower = name.lower()
    return lower in ("log", ROOT) or lower.endswith(LOGGER)


def _is_log_call(node: ast.Call) -> bool:
    # Is a node a call of a logging method on a logger?
    func = node.func
    return (isinstance(func, ast.Attribute)
            and func.attr in standard.LOG_METHODS
            and _is_logger_name(nodes.call_name(func.value)))


def _log_calls(tree: ast.Module) -> list[ast.AST]:
    # List the calls that write a log record.
    return [node for node in base.find(tree, (ast.Call,))
            if _is_log_call(node)]


def _is_get_logger(call: ast.AST | None) -> bool:
    # Is a node `logging.getLogger(__name__)`?
    return (isinstance(call, ast.Call)
            and isinstance(call.func, ast.Attribute)
            and call.func.attr == "getLogger"
            and nodes.is_name(call.func.value, ROOT)
            and len(call.args) == 1 and not call.keywords
            and nodes.is_name(call.args[0], "__name__"))


def _is_logger_definition(statement: ast.AST) -> bool:
    # Is a statement `logger = logging.getLogger(__name__)`?
    if isinstance(statement, ast.Assign):
        targets = statement.targets
    elif isinstance(statement, ast.AnnAssign):
        targets = [statement.target]
    else:
        return False
    return (len(targets) == 1 and nodes.is_name(targets[0], LOGGER)
            and _is_get_logger(statement.value))


class LoggerForm(base.TreeRule):
    """LOG-001: a module that logs has a module logger."""

    rule_id = "PYT-LOG-001"
    profiles = base.NOT_TESTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        calls = [node for node in _log_calls(tree)
                 if nodes.is_name(node.func.value, LOGGER)]
        if not calls or any(_is_logger_definition(item)
                            for item in tree.body):
            return base.Outcome(True)
        return base.report(calls[:1], source,
                           "a module that logs has no module logger")


class NoRootLogger(base.TreeRule):
    """LOG-002: no calls on the root logger."""

    rule_id = "PYT-LOG-002"
    profiles = base.NOT_TESTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in _log_calls(tree)
             if nodes.is_name(node.func.value, ROOT)],
            source, "a call on the root logger")


def _message(node: ast.Call) -> ast.AST | None:
    # Give the argument of a log call that holds the message.
    place = 1 if node.func.attr == "log" else 0
    return node.args[place] if len(node.args) > place else None


def _is_eager(message: ast.AST | None) -> bool:
    # Is a message an f-string or a concatenation?
    if isinstance(message, ast.BinOp):
        return isinstance(message.op, ast.Add)
    return isinstance(message, ast.JoinedStr)


class LazyArguments(base.TreeRule):
    """LOG-003: log calls pass their arguments lazily."""

    rule_id = "PYT-LOG-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in _log_calls(tree)
             if _is_eager(_message(node))],
            source, "a log message built before the call")


class SetupInMain(base.TreeRule):
    """LOG-004: set up logging only in `main()`."""

    rule_id = "PYT-LOG-004"
    profiles = base.ONLY_SCRIPTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        allowed = entrypoint.inside_main(tree, guarded=False)
        return base.report(
            [node for node in base.find(tree, (ast.Call,))
             if nodes.call_name(node) in SETUP
             and id(node) not in allowed],
            source, "logging set up outside `main()`")


class NoPrintInLibraries(base.TreeRule):
    """LOG-005: no `print` in a library."""

    rule_id = "PYT-LOG-005"
    profiles = base.ONLY_LIBRARIES

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.Call,))
             if nodes.is_name(node.func, "print")],
            source, "a call of `print` in a library")


def _is_exception_call(node: ast.AST) -> bool:
    # Is a node a call of a logging method called `exception`?
    return (isinstance(node, ast.Call) and _is_log_call(node)
            and node.func.attr == "exception")


def _handled(tree: ast.Module) -> set[int]:
    # Collect the identity of every node inside a handler.
    found: set[int] = set()
    for handler in base.find(tree, HANDLERS):
        found.update(id(part) for part in ast.walk(handler))
    return found


def _quiet_logs(handler: ast.ExceptHandler) -> list[ast.AST]:
    # List the log calls of a handler that is not `exception`, when the
    # handler does not raise again and does not call `exception`.
    own = nodes.walk_outside(handler, (*DEFINITIONS, *HANDLERS))
    if any(isinstance(item, ast.Raise) or _is_exception_call(item)
           for item in own):
        return []
    calls = [item for item in own
             if isinstance(item, ast.Call) and _is_log_call(item)]
    return sorted(calls, key=lambda node: (node.lineno, node.col_offset))


class UseException(base.TreeRule):
    """LOG-006: `logger.exception` in a handler, and only there."""

    rule_id = "PYT-LOG-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        inside = _handled(tree)
        found = [node for node in base.find(tree, (ast.Call,))
                 if _is_exception_call(node) and id(node) not in inside]
        for handler in base.find(tree, HANDLERS):
            found.extend(_quiet_logs(handler)[:1])
        return base.report(found, source,
                           "a log call that does not match its place")


RULES = (
    LoggerForm,
    NoRootLogger,
    LazyArguments,
    SetupInMain,
    NoPrintInLibraries,
    UseException,
)
