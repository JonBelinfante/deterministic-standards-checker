# python-kind: library
"""LAY: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = ["_FUNCTION", "_CASE", "_IF", "_end_line"]

from bashcheck.outline.nodes import Node


_FUNCTION = "function"

_CASE = "case"

_IF = "if"


def _end_line(node: Node) -> int:
    """The last line of a statement, here-documents included.

    The last line of a statement, counting the body of a here-document.

    Args:
        node: The statement.

    Returns:
        The line number.
    """
    last = node.end_line
    for inner in node.walk():
        for redirect in inner.redirs:
            if redirect.heredoc is not None:
                last = max(last, redirect.heredoc["end_line"])
    return last
