# python-kind: library
"""List the functions, classes and methods of the measured files.

Each definition keeps its syntax node, the class it is a method of and
its file, so the finders of unused names and parameters can judge it.
"""

__all__ = [
    "FUNCTIONS",
    "Definition",
    "Site",
    "defined_classes",
    "is_dunder",
    "outside_base",
    "sites",
]

import ast
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from survey.files import Module

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
DEFINITIONS = (*FUNCTIONS, ast.ClassDef)
DUNDER = "__"


@dataclass(frozen=True)
class Definition:
    """A function, class or method defined in a measured file.

    Attributes:
        kind: `function`, `class`, `method` or `nested`.
        name: The name it is defined with.
        path: The path of the file.
        line: The line of the definition.
    """

    kind: str
    name: str
    path: str
    line: int


@dataclass(frozen=True)
class Site:
    """A definition with what is needed to judge it.

    Attributes:
        definition: The definition.
        node: Its syntax node.
        owner: The class it is a method of, or None.
        module: The file it is in.
    """

    definition: Definition
    node: ast.AST
    owner: ast.ClassDef | None
    module: Module


def definitions_in(
    module: Module,
    node: ast.AST,
    owner: ast.ClassDef | None,
    *,
    nested: bool,
) -> Iterator[Site]:
    """Give every definition under a node.

    Args:
        module: The file.
        node: The node whose children are read.
        owner: The class the node is the body of, or None.
        nested: True when the node is inside a function.

    Yields:
        Each definition, outer before inner.
    """
    for child in ast.iter_child_nodes(node):
        if isinstance(child, DEFINITIONS):
            yield Site(
                Definition(
                    kind_of(child, owner, nested=nested),
                    child.name,
                    module.path,
                    child.lineno,
                ),
                child,
                owner,
                module,
            )
        inner = child if isinstance(child, ast.ClassDef) else None
        in_function = nested or isinstance(child, FUNCTIONS)
        yield from definitions_in(
            module, child, inner, nested=in_function
        )


def kind_of(
    node: ast.AST, owner: ast.ClassDef | None, *, nested: bool
) -> str:
    """Say what kind of definition a node is.

    Args:
        node: The definition.
        owner: The class it is directly in, or None.
        nested: True when it is inside a function.

    Returns:
        `class`, `method`, `nested` or `function`.
    """
    if isinstance(node, ast.ClassDef):
        return "class"
    if owner is not None:
        return "method"
    return "nested" if nested else "function"


def sites(modules: Sequence[Module]) -> list[Site]:
    """Give every definition in the measured files.

    Args:
        modules: The files of the survey.

    Returns:
        The definitions, in file and line order.
    """
    found = []
    for module in modules:
        if module.measured and module.tree is not None:
            found.extend(
                definitions_in(module, module.tree, None, nested=False)
            )
    return found


def defined_classes(found: list[Site]) -> frozenset[str]:
    """Give the names of the classes defined in the measured files.

    Args:
        found: The definitions.

    Returns:
        The class names.
    """
    return frozenset(
        site.definition.name for site in found
        if isinstance(site.node, ast.ClassDef)
    )


def base_names(node: ast.ClassDef) -> list[str]:
    """Give the last part of the name of each base of a class.

    Args:
        node: The class.

    Returns:
        The names, such as `TestCase` for `unittest.TestCase`.
    """
    names = []
    for base in node.bases:
        target = base.value if isinstance(base, ast.Subscript) else base
        if isinstance(target, ast.Name):
            names.append(target.id)
        elif isinstance(target, ast.Attribute):
            names.append(target.attr)
    return names


def outside_base(owner: ast.ClassDef | None, classes: frozenset[str]) -> bool:
    """Say whether a class has a base not defined in the files.

    Args:
        owner: The class, or None.
        classes: The classes defined in the measured files.

    Returns:
        True when any base is from elsewhere.
    """
    if owner is None:
        return False
    return any(name not in classes for name in base_names(owner))


def is_dunder(name: str) -> bool:
    """Say whether a name is in double underscores, like `__init__`.

    Args:
        name: The name.

    Returns:
        True for a name that starts and ends with `__`.
    """
    return name.startswith(DUNDER) and name.endswith(DUNDER)
