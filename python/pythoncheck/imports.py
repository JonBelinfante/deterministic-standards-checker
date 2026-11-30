# python-kind: library
"""Facts about imports: which group a module is in, and its sort key.

The standard-library list is the checker's own pinned list of Python 3.12,
never the running interpreter's (Python decision 003), so every interpreter
gives the same answer.
"""

__all__ = [
    "GROUPS",
    "group",
    "is_banned",
    "is_standard",
    "sort_key",
    "top",
]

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
    """Is the module in the pinned standard-library list?

    Args:
        module: A module path. A submodule is judged by its top-level name.

    Returns:
        True for a module of Python 3.12's standard library.
    """
    return top(module) in standard.STANDARD_LIBRARY


def is_banned(module: str) -> bool:
    """Is the module one of the banned modules (IMP-006)?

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
