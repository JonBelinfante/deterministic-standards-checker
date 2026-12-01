# python-kind: library
"""Helpers of the scope tests: read a source and name its findings."""

__all__ = ["facts", "names"]

import ast

from pythoncheck import scope_model, scopes


def facts(source: str) -> scope_model.Analysis:
    """Read a source and analyse its scopes.

    Args:
        source: The text of a file.

    Returns:
        The scopes, bindings and reads of the source.
    """
    return scopes.analyse(ast.parse(source))


def names(found: list[object]) -> list[str]:
    """List the names of bindings or reads, in order.

    Args:
        found: The bindings or reads.

    Returns:
        The names, in order.
    """
    return [item.name for item in found]
