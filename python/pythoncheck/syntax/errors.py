# python-kind: library
"""The named errors of the syntax module, each with a line and a column."""

from dataclasses import dataclass

__all__ = ["KINDS", "ParseError", "describe"]

# Why a file could not be read as Python. Each kind has one fixed message,
# so that no message ever quotes the file (design, section 6).
KINDS = {
    "syntax": "Python does not accept this syntax",
    "tokens": "the text cannot be split into tokens",
    "nesting": "the nesting is deeper than the checker reads",
    "integer": "an integer literal has too many digits",
    "memory": "the file is too large to read",
}


@dataclass(frozen=True)
class ParseError:
    """A file that cannot be read as Python.

    Attributes:
        line: The line of the fault, counted from 1. It is 1 when the
            fault has no line.
        column: The character column of the fault, counted from 0.
        kind: One of the keys of KINDS.
    """

    line: int
    column: int
    kind: str


def describe(error: ParseError) -> str:
    """Give the fixed message for a kind of error.

    Args:
        error: The error to describe.

    Returns:
        The message, which never contains any text of the file.
    """
    return KINDS[error.kind]
