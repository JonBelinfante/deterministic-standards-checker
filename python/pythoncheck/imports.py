# python-kind: library
"""Facts about imports: which group a module is in, and its sort key.

The standard-library list is the checker's own pinned list of Python
3.12, never the running interpreter's (Python decision 003), so every
interpreter gives the same answer.
"""

__all__ = [
    "GROUPS",
    "aliases",
    "called",
    "dotted",
    "group",
    "is_banned",
    "is_standard",
    "sort_key",
    "top",
]

import ast

from pythoncheck import standard

GROUPS = ("standard", "other")


def top(module: str) -> str:
    """Give the first part of a dotted module path.

    Args:
        module: A module path such as `os.path`.

    Returns:
        The top-level name, `os` for `os.path`.
    """
    return module.split(".")[0]


def is_standard(module: str) -> bool:
    """Say whether the module is in the pinned standard-library list.

    Args:
        module: A module path. A submodule is judged by its top-level
            name.

    Returns:
        True for a module of Python 3.12's standard library.
    """
    return top(module) in standard.STANDARD_LIBRARY


def is_banned(module: str) -> bool:
    """Say whether the module is one of the banned modules (IMP-006).

    Args:
        module: A module path.

    Returns:
        True when its top-level name is banned.
    """
    return top(module) in standard.BANNED_MODULES


def group(module: str) -> str:
    """Say which of the two import groups a module belongs to (IMP-004).

    Args:
        module: A module path.

    Returns:
        "standard" for the standard library, and "other" for the rest.
    """
    return GROUPS[0] if is_standard(module) else GROUPS[1]


def sort_key(module: str) -> str:
    """Give the key that orders imports within a group (IMP-004).

    Args:
        module: A module path.

    Returns:
        The path in lower case, so case is ignored.
    """
    return module.lower()


def aliases(tree: ast.Module) -> dict[str, str]:
    """Map each name that an import binds to the path it stands for.

    Args:
        tree: The syntax tree of a file.

    Returns:
        `import os.path as p` gives `p` for `os.path`, `import os.path`
        gives `os` for `os`, and `from a import b as c` gives `c` for
        `a.b`. A relative import and a star import are left out.
    """
    found: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(_bound_by_import(node))
        elif isinstance(node, ast.ImportFrom):
            found.update(_bound_by_from(node))
    return found


def _bound_by_import(node: ast.Import) -> dict[str, str]:
    # Map the names that `import a.b as c` or `import a.b` binds.
    found = {}
    for item in node.names:
        path = item.name if item.asname else top(item.name)
        found[item.asname or path] = path
    return found


def _bound_by_from(node: ast.ImportFrom) -> dict[str, str]:
    # Map the names that `from a import b as c` binds.
    if node.level or not node.module:
        return {}
    return {item.asname or item.name: f"{node.module}.{item.name}"
            for item in node.names if item.name != "*"}


def dotted(node: ast.AST, known: dict[str, str]) -> str:
    """Give the dotted path that a name or a chain of attributes is.

    Args:
        node: A name, or an attribute of a name such as `os.path.join`.
        known: The names that imports bind, from `aliases`.

    Returns:
        The path, with its first name replaced by what an import made it
        stand for. An empty string for any other kind of node.
    """
    if isinstance(node, ast.Name):
        return known.get(node.id, node.id)
    if isinstance(node, ast.Attribute):
        first = dotted(node.value, known)
        return f"{first}.{node.attr}" if first else ""
    return ""


def called(tree: ast.Module, paths: frozenset[str]) -> list[ast.Call]:
    """List the calls whose callee stands for one of the paths.

    Args:
        tree: The syntax tree of a file.
        paths: Dotted paths such as `subprocess.run`.

    Returns:
        The calls, in the order of the file.
    """
    known = aliases(tree)
    found = [node for node in ast.walk(tree)
             if isinstance(node, ast.Call)
             and dotted(node.func, known) in paths]
    return sorted(found, key=lambda node: (node.lineno, node.col_offset))
