# python-kind: library
"""OBS: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = [
    "_LOG_WORDS",
    "_MAIN",
    "_START_RUN_LOG",
    "_LOG",
    "_command",
    "_first_statement",
]

from bashcheck.commands import literal
from bashcheck.statements import after_locals, function_body


_LOG_WORDS = 3  # `log`, the level and the message

_MAIN = "main"

_START_RUN_LOG = "start_run_log"

_LOG = "log"


def _command(node, name):
    return (
        node is not None
        and node.kind == "simple"
        and not node.assigns
        and bool(node.words_)
        and literal(node.words_[0]) == name
    )


def _first_statement(fn):
    """The first statement of a function after its `local` lines.

    Args:
        fn: The function node.

    Returns:
        The statement, or None.
    """
    statements = after_locals(function_body(fn))
    return statements[0] if statements else None
