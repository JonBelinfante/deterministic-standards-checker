# python-kind: library
"""The class rules (CLS).

They judge the size of a class, its inheritance, its mutable attributes,
`super()`, equality and ordering, accessors, static methods, finalisers
and abstract bases.
"""

__all__ = [
    "AbstractBases",
    "ClassSize",
    "EqualityHash",
    "InheritanceDepth",
    "NoAccessors",
    "NoFinalisers",
    "NoMultipleInheritance",
    "NoMutableClassAttributes",
    "NoStaticMethods",
    "OrderingMethods",
    "RULES",
    "ZeroArgumentSuper",
]

import ast
import itertools
from typing import override

from pythoncheck import nodes, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

UNDERSCORE = "_"

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
ORDERING = ("__lt__", "__le__", "__gt__", "__ge__")
ALLOWED_EXTRA_BASES = ("Protocol", "ABC")


def _classes(tree: ast.Module) -> list[ast.ClassDef]:
    # List every class of a module, nested ones included.
    return [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]


def _methods(node: ast.ClassDef) -> list[ast.AST]:
    # List the functions that a class body defines.
    return [item for item in node.body if isinstance(item, FUNCTIONS)]


def _class_level_names(node: ast.ClassDef) -> set[str]:
    # Collect the names that a class body assigns.
    found: set[str] = set()
    for item in node.body:
        targets = []
        if isinstance(item, ast.Assign):
            targets = item.targets
        elif isinstance(item, ast.AnnAssign):
            targets = [item.target]
        found.update(
            target.id for target in targets if isinstance(target, ast.Name))
    return found


def _all_methods(tree: ast.Module) -> list[ast.AST]:
    # List the methods of every class of a file.
    return list(itertools.chain.from_iterable(
        _methods(node) for node in _classes(tree)
    ))


def _self_attributes(node: ast.ClassDef) -> set[str]:
    # Collect the attributes that the methods of a class set on `self`.
    parts = itertools.chain.from_iterable(
        ast.walk(method) for method in _methods(node)
    )
    return {
        part.attr
        for part in parts
        if isinstance(part, ast.Attribute)
        and isinstance(part.ctx, ast.Store)
        and nodes.is_name(part.value, "self")
    }


def _public_names(node: ast.ClassDef) -> set[str]:
    # Collect the public attributes of a class.
    names = _class_level_names(node) | _self_attributes(node)
    return {name for name in names if not name.startswith(UNDERSCORE)}


class ClassSize(base.TreeRule):
    """CLS-001: at most 15 methods and 10 public attributes."""

    rule_id = "PYT-CLS-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for node in _classes(tree):
            too_many_methods = len(_methods(node)) > standard.THRESHOLDS[
                "class methods"]
            too_many_attributes = len(_public_names(node)) > (
                standard.THRESHOLDS["class attributes"])
            if too_many_methods:
                found.append(base.at_node(
                    source, node, "a class with more methods than the limit"))
            if too_many_attributes:
                found.append(base.at_node(
                    source, node, "a class with more public attributes "
                    "than the limit"))
        return base.Outcome(True, tuple(found))


def _depths(classes: list[ast.ClassDef]) -> dict[str, int]:
    # Give the depth of each class of the file: the longest chain of
    # bases that the file defines.
    by_name = {node.name: node for node in classes}
    depths: dict[str, int] = {}

    def depth(name: str, seen: frozenset[str]) -> int:
        if name in depths:
            return depths[name]
        parents = [
            nodes.call_name(parent) for parent in by_name[name].bases
            if nodes.call_name(parent) in by_name
            and nodes.call_name(parent) not in seen
        ]
        value = 1 + max(
            (depth(parent, seen | {name}) for parent in parents), default=-1
        )
        depths[name] = value
        return value

    for name in by_name:
        depth(name, frozenset())
    return depths


class InheritanceDepth(base.TreeRule):
    """CLS-002: inheritance within the file is at most 2 deep."""

    rule_id = "PYT-CLS-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        classes = _classes(tree)
        depths = _depths(classes)
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a class deeper than two levels of "
                         "inheritance")
            for node in classes if depths[node.name] > 2
        ))


def _class_values(node: ast.ClassDef) -> list[ast.AST]:
    # List the values assigned at the level of a class body.
    return [
        item.value for item in node.body
        if isinstance(item, (ast.Assign, ast.AnnAssign))
        and item.value is not None
    ]


class NoMutableClassAttributes(base.TreeRule):
    """CLS-003: no mutable class attribute."""

    rule_id = "PYT-CLS-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        values = itertools.chain.from_iterable(
            _class_values(node) for node in _classes(tree)
        )
        return base.Outcome(True, tuple(
            base.at_node(source, value, "a mutable class attribute")
            for value in values
            if nodes.is_mutable(value)
        ))


class ZeroArgumentSuper(base.TreeRule):
    """CLS-004: `super()` takes no argument."""

    rule_id = "PYT-CLS-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a call of `super` with arguments")
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and nodes.is_name(node.func, "super")
            and (node.args or node.keywords)
        ))


def _defines(node: ast.ClassDef, name: str) -> bool:
    # Does a class define a method, or assign a name, of this name?
    for item in node.body:
        if isinstance(item, FUNCTIONS) and item.name == name:
            return True
        if isinstance(item, ast.Assign) and any(
            nodes.is_name(target, name) for target in item.targets
        ):
            return True
    return False


class EqualityHash(base.TreeRule):
    """CLS-005: a class with `__eq__` has a `__hash__`."""

    rule_id = "PYT-CLS-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a class that defines `__eq__` and "
                         "not `__hash__`")
            for node in _classes(tree)
            if _defines(node, "__eq__") and not _defines(node, "__hash__")
        ))


def _is_getter(statement: ast.AST, wanted: str) -> bool:
    # Is a statement `return self.wanted`?
    return isinstance(statement, ast.Return) and _is_self_attribute(
        statement.value, wanted)


def _is_setter(statement: ast.AST, wanted: str) -> bool:
    # Is a statement `self.wanted = value`?
    return isinstance(statement, ast.Assign) and any(
        _is_self_attribute(target, wanted) for target in statement.targets)


def _accessor_fault(method: ast.AST) -> bool:
    # Is a method `get_x` that only returns `self._x`, or `set_x` that
    # only assigns it?
    body = [item for item in method.body if not nodes.is_docstring(item)]
    kind, _, rest = method.name.partition(UNDERSCORE)
    check = {"get": _is_getter, "set": _is_setter}.get(kind)
    if len(body) != 1 or not rest or check is None:
        return False
    return check(body[0], UNDERSCORE + rest)


def _is_self_attribute(node: ast.AST | None, name: str) -> bool:
    # Is a node `self.name`?
    return (isinstance(node, ast.Attribute) and node.attr == name
            and nodes.is_name(node.value, "self"))


class NoAccessors(base.TreeRule):
    """CLS-006: no Java-style accessors."""

    rule_id = "PYT-CLS-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, method, "a getter or setter that only moves "
                         "a value")
            for method in _all_methods(tree)
            if _accessor_fault(method)
        ))


class NoStaticMethods(base.TreeRule):
    """CLS-007: no `@staticmethod`."""

    rule_id = "PYT-CLS-007"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, method, "a static method")
            for method in _all_methods(tree)
            if any(nodes.call_name(item) == "staticmethod"
                   for item in method.decorator_list)
        ))


class NoFinalisers(base.TreeRule):
    """CLS-008: no `__del__`."""

    rule_id = "PYT-CLS-008"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, method, "a `__del__` method")
            for method in _all_methods(tree)
            if method.name == "__del__"
        ))


class AbstractBases(base.TreeRule):
    """CLS-009: no `raise NotImplementedError` as a signal."""

    rule_id = "PYT-CLS-009"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a `NotImplementedError` raised as "
                         "a signal")
            for node in ast.walk(tree)
            if isinstance(node, ast.Raise) and node.exc is not None
            and nodes.call_name(node.exc) == "NotImplementedError"
        ))


class NoMultipleInheritance(base.TreeRule):
    """CLS-010: no multiple inheritance but of a protocol or mixin."""

    rule_id = "PYT-CLS-010"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for node in _classes(tree):
            names = [nodes.call_name(item) for item in node.bases]
            others = [
                name for name in names
                if name not in ALLOWED_EXTRA_BASES
                and not name.endswith("Mixin")
            ]
            if len(others) > 1:
                found.append(base.at_node(
                    source, node, "a class with more than one base"))
        return base.Outcome(True, tuple(found))


class OrderingMethods(base.TreeRule):
    """CLS-011: a class that orders defines all four methods."""

    rule_id = "PYT-CLS-011"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for node in _classes(tree):
            defined = [name for name in ORDERING if _defines(node, name)]
            ordered = any(nodes.call_name(item) == "total_ordering"
                          for item in node.decorator_list)
            if defined and len(defined) < len(ORDERING) and not ordered:
                found.append(base.at_node(
                    source, node, "a class that orders with some of the "
                    "four methods"))
        return base.Outcome(True, tuple(found))


RULES = (
    ClassSize,
    InheritanceDepth,
    NoMutableClassAttributes,
    ZeroArgumentSuper,
    EqualityHash,
    NoAccessors,
    NoStaticMethods,
    NoFinalisers,
    AbstractBases,
    NoMultipleInheritance,
    OrderingMethods,
)
