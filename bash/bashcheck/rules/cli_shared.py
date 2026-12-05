# python-kind: library
"""CLI: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = [
    "_MAIN",
    "_END",
    "_OPTIONS",
    "_OTHERS",
    "_LONG_HELP",
    "_SHORT_HELP",
    "_USAGE_STATUS",
    "_DIE",
    "_SIMPLE",
    "_USAGE",
    "_argument_case_of",
]

from bashcheck.blocks import functions
from bashcheck.options import argument_case
from bashcheck.outline.nodes import Node
from bashcheck.sources import SourceFile


_MAIN = "main"

_END = "--"

_OPTIONS = "-*"

_OTHERS = "*"

_LONG_HELP = "--help"

_SHORT_HELP = "-h"

_USAGE_STATUS = "2"

_DIE = "die"

_SIMPLE = "simple"

_USAGE = "usage"


def _argument_case_of(source: SourceFile) -> Node | None:
    """The argument `case` of `main`.

    The argument `case` of `main`, or None when there is no `main` or no
    such `case`.

    Args:
        source: The file being judged.

    Returns:
        The `case`, or None when there is no `main` or no such `case`.
    """
    main = functions(source).get(_MAIN)
    return argument_case(main) if main is not None else None
