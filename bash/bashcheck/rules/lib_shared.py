# python-kind: library
"""LIB: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = ["_at"]

from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding


def _at(node: Node, message: str) -> Finding:
    """A finding at the start of a node.

    Args:
        node: The syntax node.
        message: The finding message.

    Returns:
        The finding.
    """
    return Finding(node.line, node.col, message)
