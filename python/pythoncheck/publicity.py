# python-kind: library
"""Facts about public names: which definitions are public (design 4.6).

A function, method or class is public when its name does not start with
an underscore and it is not nested in a function. A method is public
when its class is public and its own name does not start with an
underscore, other than `__init__`. This module is the one place that
decides it, so the type rules and the documentation rules cannot
disagree.
"""

__all__ = ["Definition", "definitions"]

import ast
from dataclasses import dataclass

CLASS = "class"
FUNCTION = "function"

DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
CONTAINERS = (ast.stmt, ast.excepthandler, ast.match_case)


@dataclass(frozen=True)
class Definition:
    """A function, method or class.

    Attributes:
        node: The syntax node of the definition.
        name: Its name.
        kind: "function", "method" or "class".
        public: Whether it is public.
    """

    node: ast.AST
    name: str
    kind: str
    public: bool


def definitions(module: ast.Module) -> tuple[Definition, ...]:
    """Find every function, method and class of a module.

    Args:
        module: The syntax tree of a file.

    Returns:
        The definitions in tree order, nested ones included.
    """
    found: list[Definition] = []
    collect(module, "module", owner_public=True, found=found)
    return tuple(found)


def collect(
    node: ast.AST, scope: str, *, owner_public: bool, found: list[object]
) -> None:
    """Add the definitions under a node, without leaving its scope.

    Args:
        node: The syntax node.
        scope: The scope.
        owner_public: The owner public.
        found: The tokens of the file.
    """
    for child in ast.iter_child_nodes(node):
        if isinstance(child, DEFINITIONS):
            current = describe(child, scope, owner_public=owner_public)
            found.append(current)
            inner = CLASS if current.kind == CLASS else FUNCTION
            collect(child, inner, owner_public=current.public, found=found)
        elif isinstance(child, CONTAINERS):
            collect(child, scope, owner_public=owner_public, found=found)


def describe(
    node: ast.AST, scope: str, *, owner_public: bool
) -> Definition:
    """Say what kind of definition a node is and whether it is public.

    Args:
        node: The syntax node.
        scope: The scope.
        owner_public: The owner public.

    Returns:
        The definition: its node, name, kind and whether it is public.
    """
    if isinstance(node, ast.ClassDef):
        kind = CLASS
    else:
        kind = "method" if scope == CLASS else FUNCTION
    # The owner of a definition in a function is never public.
    owner = owner_public and scope != FUNCTION
    public = owner and visible(node.name, kind)
    return Definition(node, node.name, kind, public)


def visible(name: str, kind: str) -> bool:
    """Say whether the name itselfs allow the definition to be public.

    Args:
        name: The name.
        kind: The kind.

    Returns:
        True when the name itselfs allow the definition to be public.
    """
    if kind == "method" and name == "__init__":
        return True
    return not name.startswith("_")
