# python-kind: library
"""The data rules (DATA).

They judge the shapes that hold data: named tuples, data classes and the
tuples that a function returns.
"""

__all__ = [
    "DataClassDefaults",
    "NamedTupleForm",
    "PlainDataClass",
    "RULES",
    "ShortReturnedTuples",
]

import ast
import itertools
from typing import override

from pythoncheck import nodes
from pythoncheck.rules import base
from pythoncheck.sources import Source

MAX_TUPLE = 3
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


class NamedTupleForm(base.TreeRule):
    """DATA-001: `typing.NamedTuple`, not `collections.namedtuple`."""

    rule_id = "PYT-DATA-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a call of `namedtuple`")
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and nodes.call_name(node) == "namedtuple"
        ))


def _init_of(node: ast.ClassDef) -> ast.AST | None:
    # Give the `__init__` of a class that has no other member.
    body = [item for item in node.body if not nodes.is_docstring(item)]
    if len(body) == 1 and isinstance(body[0], FUNCTIONS):
        return body[0] if body[0].name == "__init__" else None
    return None


def _only_stores_parameters(node: ast.ClassDef) -> bool:
    # Is the only method of a class an `__init__` that only assigns its
    # parameters to `self`?
    init = _init_of(node)
    if init is None:
        return False
    parameters = {item.arg for item in init.args.args[1:]}
    steps = [item for item in init.body if not nodes.is_docstring(item)]
    return bool(steps) and all(_stores(item, parameters) for item in steps)


def _stores(statement: ast.AST, parameters: set[str]) -> bool:
    # Is a statement `self.name = parameter`?
    if not (isinstance(statement, ast.Assign)
            and len(statement.targets) == 1):
        return False
    target = statement.targets[0]
    return (isinstance(target, ast.Attribute)
            and nodes.is_name(target.value, "self")
            and isinstance(statement.value, ast.Name)
            and statement.value.id in parameters)


class PlainDataClass(base.TreeRule):
    """DATA-002: a class that only stores parameters is a data class."""

    rule_id = "PYT-DATA-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a class that only stores its "
                         "parameters")
            for node in ast.walk(tree)
            if isinstance(node, ast.ClassDef) and _only_stores_parameters(node)
        ))


def _mutable_fields(node: ast.ClassDef) -> list[ast.AST]:
    # List the values of the fields of a class that are mutable.
    return [
        item.value for item in node.body
        if isinstance(item, (ast.Assign, ast.AnnAssign))
        and item.value is not None and nodes.is_mutable(item.value)
    ]


class ShortReturnedTuples(base.TreeRule):
    """DATA-003: a function returns a tuple of at most 3 elements."""

    rule_id = "PYT-DATA-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a returned tuple of more than three "
                         "elements")
            for node in ast.walk(tree)
            if isinstance(node, ast.Return)
            and isinstance(node.value, ast.Tuple)
            and len(node.value.elts) > MAX_TUPLE
        ))


def _is_data_class(node: ast.ClassDef) -> bool:
    # Is a class decorated with `dataclass`?
    return any(nodes.call_name(item) == "dataclass"
               for item in node.decorator_list)


class DataClassDefaults(base.TreeRule):
    """DATA-006: no mutable default of a data class field."""

    rule_id = "PYT-DATA-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        classes = [node for node in ast.walk(tree)
                   if isinstance(node, ast.ClassDef) and _is_data_class(node)]
        values = itertools.chain.from_iterable(
            _mutable_fields(node) for node in classes
        )
        return base.Outcome(True, tuple(
            base.at_node(source, value, "a mutable default of a field")
            for value in values
        ))


RULES = (
    NamedTupleForm,
    PlainDataClass,
    ShortReturnedTuples,
    DataClassDefaults,
)
