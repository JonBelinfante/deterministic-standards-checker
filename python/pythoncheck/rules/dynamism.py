# python-kind: library
"""The dynamism rules (DYN): code and names built at run time."""

__all__ = [
    "AttributeByName",
    "DescriptorMethods",
    "Evaluation",
    "ImportByName",
    "Metaclasses",
    "Monkeypatching",
    "RULES",
    "SystemState",
    "Variables",
]

import ast
from typing import override

from pythoncheck import imports, nodes
from pythoncheck.rules import base
from pythoncheck.sources import Source

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
EVALUATORS = frozenset({"eval", "exec", "compile"})
IMPORTERS = frozenset({"__import__", "importlib.import_module"})
ATTRIBUTE_CALLS = frozenset({"getattr", "setattr", "hasattr", "delattr"})
VARIABLES = frozenset({"globals", "locals", "vars"})
DESCRIPTORS = frozenset({"__get__", "__set__", "__delete__", "__set_name__"})
ABC_METAS = frozenset({"abc.ABCMeta", "ABCMeta"})
WATCHED = frozenset({"sys.path", "sys.meta_path", "sys.modules"})
FRAME = frozenset({"sys._getframe"})
MUTATORS = frozenset(
    {"append", "insert", "extend", "remove", "pop", "clear", "reverse",
     "sort", "update", "setdefault", "popitem"})


class Evaluation(base.TreeRule):
    """DYN-001: no `eval`, `exec` or `compile`."""

    rule_id = "PYT-DYN-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(imports.called(tree, EVALUATORS), source,
                           "code built and run at run time")


class ImportByName(base.TreeRule):
    """DYN-002: no `__import__` and no `importlib.import_module`."""

    rule_id = "PYT-DYN-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(imports.called(tree, IMPORTERS), source,
                           "a module imported by a name at run time")


def _name_is_dynamic(call: ast.Call) -> bool:
    # Does a call give an attribute name that is not a string literal?
    return len(call.args) >= 2 and not nodes.is_text_constant(call.args[1])


class AttributeByName(base.TreeRule):
    """DYN-003: `getattr` and the like only with a literal name."""

    rule_id = "PYT-DYN-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in imports.called(tree, ATTRIBUTE_CALLS)
             if _name_is_dynamic(node)],
            source, "an attribute chosen by a name at run time")


def _root(node: ast.AST) -> ast.AST:
    # Give the name at the start of an attribute chain.
    while isinstance(node, ast.Attribute):
        node = node.value
    return node


def _patches(target: ast.AST, known: dict[str, str]) -> bool:
    # Is a target an attribute of something that an import bound?
    root = _root(target)
    return (isinstance(target, ast.Attribute) and isinstance(root, ast.Name)
            and root.id in known)


class Monkeypatching(base.TreeRule):
    """DYN-004: no assignment to an attribute of an imported name."""

    rule_id = "PYT-DYN-004"
    profiles = base.NOT_TESTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        found: list[ast.AST] = []
        for node in ast.walk(tree):
            found.extend(item for item in nodes.assignment_targets(node)
                         if _patches(item, known))
        return base.report(found, source,
                           "an attribute of an imported name is assigned")


class Variables(base.TreeRule):
    """DYN-005: no `globals()`, `locals()` or `vars()`."""

    rule_id = "PYT-DYN-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(imports.called(tree, VARIABLES), source,
                           "the variables of a scope read as a dict")


def _uses_metaclass(node: ast.ClassDef, known: dict[str, str]) -> bool:
    # Does a class name a metaclass other than `ABCMeta`, or derive from
    # `type`?
    named = [item.value for item in node.keywords
             if item.arg == "metaclass"]
    bad = [item for item in named
           if imports.dotted(item, known) not in ABC_METAS]
    return bool(bad) or any(imports.dotted(item, known) == "type"
                            for item in node.bases)


def _metaclass_faults(node: ast.ClassDef,
                      known: dict[str, str]) -> list[ast.AST]:
    # List what makes a class use or make a metaclass.
    hooks = [item for item in node.body
             if isinstance(item, FUNCTIONS)
             and item.name == "__init_subclass__"]
    return ([node] if _uses_metaclass(node, known) else []) + hooks


class Metaclasses(base.TreeRule):
    """DYN-006: no metaclass but `ABCMeta`, no `__init_subclass__`."""

    rule_id = "PYT-DYN-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        found: list[ast.AST] = []
        for node in base.find(tree, (ast.ClassDef,)):
            found.extend(_metaclass_faults(node, known))
        return base.report(found, source,
                           "a metaclass or a hook that runs at class time")


def _is_watched(node: ast.AST, known: dict[str, str]) -> bool:
    # Is a node a watched part of `sys`, or an item of one?
    if isinstance(node, ast.Subscript):
        node = node.value
    return imports.dotted(node, known) in WATCHED


def _changes_state(call: ast.Call, known: dict[str, str]) -> bool:
    # Is a call a change to the watched state, or `sys._getframe`?
    func = call.func
    if imports.dotted(func, known) in FRAME:
        return True
    return (isinstance(func, ast.Attribute) and func.attr in MUTATORS
            and _is_watched(func.value, known))


def _targets_of(node: ast.AST) -> list[ast.AST]:
    # List what a statement assigns to or deletes.
    if isinstance(node, ast.Delete):
        return list(node.targets)
    return nodes.assignment_targets(node)


class SystemState(base.TreeRule):
    """DYN-007: no change to `sys.path`, `sys.modules` or the like."""

    rule_id = "PYT-DYN-007"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        found: list[ast.AST] = []
        for node in ast.walk(tree):
            found.extend(item for item in _targets_of(node)
                         if _is_watched(item, known))
            if isinstance(node, ast.Call) and _changes_state(node, known):
                found.append(node)
        return base.report(found, source,
                           "a change to the state of the interpreter")


class DescriptorMethods(base.TreeRule):
    """DYN-008: no `__get__`, `__set__` and the like."""

    rule_id = "PYT-DYN-008"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found: list[ast.AST] = []
        for node in base.find(tree, (ast.ClassDef,)):
            found.extend(item for item in node.body
                         if isinstance(item, FUNCTIONS)
                         and item.name in DESCRIPTORS)
        return base.report(found, source, "a descriptor method")


RULES = (
    Evaluation,
    ImportByName,
    AttributeByName,
    Monkeypatching,
    Variables,
    Metaclasses,
    SystemState,
    DescriptorMethods,
)
