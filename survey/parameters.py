# python-kind: library
"""Find the parameters their function never reads.

The first parameter of a method, names that start with `_`, stubs,
functions passed as a value (a callback or an entry of a table) and
methods that share their name with a method of another class (an
interface) are left out, since the caller fixes their parameters.
"""

__all__ = ["Parameter", "unused_parameters"]

import ast
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

from survey.definitions import (
    FUNCTIONS,
    Site,
    defined_classes,
    is_dunder,
    outside_base,
)
from survey.files import Module
from survey.names import names_as_values, names_read

STUB_DECORATORS = frozenset({"abstractmethod", "override", "overload"})


@dataclass(frozen=True)
class Parameter:
    """A parameter its function never reads.

    Attributes:
        function: The name of the function.
        name: The name of the parameter.
        path: The path of the file.
        line: The line of the parameter.
    """

    function: str
    name: str
    path: str
    line: int


def is_stub(node: ast.AST) -> bool:
    """Say whether a function only says it is not written here.

    Args:
        node: The function.

    Returns:
        True when the body is only a docstring, `pass`, `...` or a
        `raise`, or a decorator marks it abstract or an override.
    """
    if decorator_names(node) & STUB_DECORATORS:
        return True
    return all(is_placeholder(item) for item in node.body)


def decorator_names(node: ast.AST) -> set[str]:
    """Give the last part of the name of each decorator of a function.

    Args:
        node: The function.

    Returns:
        The names, such as `abstractmethod` for `abc.abstractmethod`.
    """
    return {
        item.id if isinstance(item, ast.Name) else getattr(item, "attr", "")
        for item in node.decorator_list
    }


def is_placeholder(statement: ast.stmt) -> bool:
    """Say whether a statement only stands in for code not written.

    Args:
        statement: The statement.

    Returns:
        True for `pass`, `raise`, `...` and a bare string.
    """
    if isinstance(statement, (ast.Pass, ast.Raise)):
        return True
    return isinstance(statement, ast.Expr) and isinstance(
        statement.value, ast.Constant
    )


def method_counts(found: list[Site]) -> dict[str, int]:
    """Count the classes that define each method name.

    Args:
        found: The definitions.

    Returns:
        The number of methods with each name.
    """
    counts: dict[str, int] = defaultdict(int)
    for site in found:
        if site.definition.kind == "method":
            counts[site.definition.name] += 1
    return counts


def parameters_of(site: Site) -> list[ast.arg]:
    """Give the parameters of a function that are judged.

    Args:
        site: The function.

    Returns:
        Its parameters, without the first one of a method and without
        names that start with `_`.
    """
    arguments = site.node.args
    found = [
        *arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs,
        *(item for item in (arguments.vararg, arguments.kwarg) if item),
    ]
    static = "staticmethod" in decorator_names(site.node)
    if site.owner is not None and not static:
        found = found[1:]
    return [item for item in found if not item.arg.startswith("_")]


def judged_function(
    site: Site, counts: dict[str, int], classes: frozenset[str]
) -> bool:
    """Say whether a function's parameters are judged.

    Args:
        site: The definition.
        counts: The number of methods with each name.
        classes: The classes defined in the measured files.

    Returns:
        False for classes, stubs, double-underscore methods, methods of
        a class with an outside base, and methods whose name another
        class defines too.
    """
    if not isinstance(site.node, FUNCTIONS) or is_stub(site.node):
        return False
    name = site.definition.name
    if site.owner is None:
        return True
    shared = counts[name] > 1 or outside_base(site.owner, classes)
    return not shared and not is_dunder(name)


def unused_parameters(
    found: list[Site], modules: Sequence[Module]
) -> tuple[Parameter, ...]:
    """Find the parameters their function never reads.

    A function passed as a value is left out, since its caller fixes
    its parameters.

    Args:
        found: The definitions.
        modules: The files of the survey.

    Returns:
        The unused parameters, in file and line order.
    """
    counts = method_counts(found)
    classes = defined_classes(found)
    values = names_as_values(modules)
    unused = []
    for site in found:
        passed = site.definition.name in values
        if not passed and judged_function(site, counts, classes):
            read = {name for name, _ in names_read(site.node)}
            if "locals" not in read:
                unused.extend(
                    Parameter(site.definition.name, item.arg,
                              site.module.path, item.lineno)
                    for item in parameters_of(site) if item.arg not in read
                )
    return tuple(unused)
