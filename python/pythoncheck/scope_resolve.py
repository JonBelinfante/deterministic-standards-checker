# python-kind: library
"""Facts about scopes: the lookup of a read, and the whole analysis.

A read is resolved to the scope that binds it, or to a builtin, or to no
scope at all. `analyse` reads a module with the builder and resolves each
read.
"""

__all__ = ["analyse", "lookup"]

import ast
import sys

from pythoncheck import standard
from pythoncheck.scope_builder import Builder
from pythoncheck.scope_model import (
    Analysis,
    IMPLICIT,
    RECURSION_LIMIT,
    Read,
    Scope,
    place,
)


def lookup(scope: Scope, name: str) -> Scope | None:
    """Find the scope that binds a name for a read in a scope.

    Args:
        scope: The scope.
        name: The name.

    Returns:
        The scope that binds a name for a read in a scope.
    """
    if name in scope.declared_global:
        root = scopes_root(scope)
        return root if name in root.bindings else None
    current = scope.parent if name in scope.declared_nonlocal else scope
    previous = None
    while current is not None:
        if sees(current, scope, previous) and name in current.bindings:
            return current
        previous, current = current, current.parent
    return None


def scopes_root(scope: Scope) -> Scope:
    """Find the module scope.

    Args:
        scope: The scope.

    Returns:
        The module scope.
    """
    while scope.parent is not None:
        scope = scope.parent
    return scope


def sees(current: Scope, start: Scope, previous: Scope | None) -> bool:
    """Can a read that starts in one scope see the names of another?.

    A class scope is seen from its own body, and from the scope of its
    type parameters, and from nowhere else.

    Args:
        current: The current.
        start: The place to start from.
        previous: The previous.

    Returns:
        True when it is, and False when it is not.
    """
    if current.kind != "class" or current is start:
        return True
    return previous is start and start.kind == "type"


def resolve(read: Read) -> None:
    """Find where a read's name is bound.

    Args:
        read: The read.
    """
    read.home = lookup(read.scope, read.name)
    if read.home is not None:
        read.status = "scope"
    elif read.name in standard.BUILTINS_UNION or read.name in IMPLICIT:
        read.status = "builtin"


def exported(module: ast.Module) -> frozenset[object]:
    """Collect the names in the `__all__` of a module.

    Args:
        module: The syntax tree of a file.

    Returns:
        The names in the `__all__` of a module.
    """
    names = set()
    for statement in module.body:
        value = all_value(statement)
        if isinstance(value, (ast.List, ast.Tuple)):
            names.update(strings(value.elts))
    return frozenset(names)


def all_value(statement: ast.AST) -> ast.AST | None:
    """Give the value assigned to `__all__` by a statement, if any.

    Args:
        statement: The statement.

    Returns:
        The value assigned to `__all__` by a statement, if any.
    """
    if isinstance(statement, ast.Assign):
        targets = statement.targets
    elif isinstance(statement, (ast.AugAssign, ast.AnnAssign)):
        targets = [statement.target]
    else:
        return None
    named = any(
        isinstance(target, ast.Name)
        and target.id == "__all__"
        for target in targets
    )
    return statement.value if named else None


def strings(items: list[object]) -> list[object]:
    """List the text of the string constants among some nodes.

    Args:
        items: The items.

    Returns:
        The text of the string constants among some nodes.
    """
    return [
        item.value
        for item in items
        if isinstance(item, ast.Constant) and isinstance(item.value, str)
    ]


def analyse(module: ast.Module) -> Analysis:
    """Read a module and say what each scope binds and reads.

    Args:
        module: The syntax tree of a file.

    Returns:
        The scopes, bindings and reads, with each read resolved.
    """
    limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(limit, RECURSION_LIMIT))
    try:
        builder = Builder(module)
        builder.visit(module)
    finally:
        sys.setrecursionlimit(limit)
    uses: dict[str, object] = {}
    for read in builder.reads:
        resolve(read)
        if read.home is not None:
            uses.setdefault((read.home, read.name), []).append(read)
    return Analysis(
        tuple(builder.scopes), tuple(builder.bindings),
        tuple(builder.reads), uses, exported(module), builder.wildcard,
    )
