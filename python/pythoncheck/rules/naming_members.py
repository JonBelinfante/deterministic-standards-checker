# python-kind: library
"""The naming rules (NAME) about the members of a class.

They judge the first parameter of a method, the names of the form
`__x__` that Python does not define, and the names that Python mangles.
"""

__all__ = [
    "FirstParameter",
    "NoInventedDunders",
    "NoMangledNames",
    "RULES",
]

import ast
import itertools

from pythoncheck import names, scopes, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

CLASS_METHODS = frozenset(
    {"__new__", "__init_subclass__", "__class_getitem__"}
)
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def decorator_names(function: ast.AST) -> set[object]:
    """Give the plain names of the decorators of a function.

    Args:
        function: The function definition.

    Returns:
        The plain names of the decorators of a function.
    """
    found = set()
    for decorator in function.decorator_list:
        target = decorator.func if isinstance(
            decorator, ast.Call) else decorator
        if isinstance(target, ast.Name):
            found.add(target.id)
        elif isinstance(target, ast.Attribute):
            found.add(target.attr)
    return found


def expected_first(function: ast.AST) -> str:
    """Say what the first parameter of a method is called.

    Args:
        function: The function definition.

    Returns:
        `cls` for a class method, `self` for an instance method, and an
        empty string for a static method, which has no such parameter.
    """
    decorated = decorator_names(function)
    if "staticmethod" in decorated:
        return ""
    if "classmethod" in decorated or function.name in CLASS_METHODS:
        return "cls"
    return "self"


def first_parameter(function: ast.AST) -> ast.arg | None:
    """Give the first positional parameter of a function.

    Args:
        function: The function definition.

    Returns:
        The first positional parameter of a function.
    """
    positional = function.args.posonlyargs + function.args.args
    return positional[0] if positional else None


class FirstParameter(base.TreeRule):
    """NAME-008: the first parameter is `self`, or `cls` for a class.

    The `cls` goes with a class method.
    """

    rule_id = "PYT-NAME-008"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each method with a wrongly named first parameter.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each method with a wrongly named first parameter.
        """
        classes = [node for node in ast.walk(tree)
                   if isinstance(node, ast.ClassDef)]
        found = []
        for item in itertools.chain.from_iterable(
            node.body for node in classes
        ):
            if isinstance(item, FUNCTIONS):
                found += self.method_findings(item, source)
        return base.Outcome(True, tuple(found))

    def method_findings(
        self, method: ast.AST, source: Source
    ) -> list[base.Finding]:
        """Judge the first parameter of one method.

        Args:
            method: The method.
            source: The file being judged.

        Returns:
            The first parameter of one method.
        """
        wanted = expected_first(method)
        if not wanted:
            return []
        first = first_parameter(method)
        if first is not None and first.arg == wanted:
            return []
        where = method if first is None else first
        return [base.at_node(
            source, where, f"the first parameter of a method is not `{wanted}`"
        )]


def attribute_stores(tree: ast.Module) -> list[object]:
    """List the attributes that the file assigns to.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The attributes that the file assigns to.
    """
    return [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store)
    ]


class NoInventedDunders(base.TreeRule):
    """NAME-010: no `__x__` name that Python does not define."""

    rule_id = "PYT-NAME-010"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each definition of an invented dunder.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each definition of an invented dunder.
        """
        facts = scopes.analyse(tree)
        found = [
            bound.node for bound in facts.bindings
            if self.invented(bound.name)
        ]
        found += [
            store for store in attribute_stores(tree)
            if self.invented(store.attr)
        ]
        found.sort(key=lambda node: (node.lineno, node.col_offset))
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a name of the form `__x__` that "
                         "Python does not define")
            for node in found
        ))

    def invented(self, name: str) -> bool:
        """Say whether a name is a dunder that Python does not define.

        Args:
            name: The name.

        Returns:
            True when a name is a dunder that Python does not define.
        """
        return names.is_dunder(name) and name not in standard.PYTHON_DUNDERS


class NoMangledNames(base.TreeRule):
    """NAME-011: no member name with a leading double underscore."""

    rule_id = "PYT-NAME-011"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each member of a class that Python mangles.

        An attribute that is assigned and mangled is reported too.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each member of a class that Python mangles.
        """
        facts = scopes.analyse(tree)
        found = [
            bound.node for bound in facts.bindings
            if bound.scope.kind == "class" and names.is_mangled(bound.name)
        ]
        found += [
            store for store in attribute_stores(tree)
            if names.is_mangled(store.attr)
        ]
        found.sort(key=lambda node: (node.lineno, node.col_offset))
        return base.Outcome(True, tuple(
            base.at_node(source, node, "a member name that Python mangles")
            for node in found
        ))


RULES = (FirstParameter, NoInventedDunders, NoMangledNames)
