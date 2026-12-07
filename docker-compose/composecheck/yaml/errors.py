# python-kind: library
"""The error the parser raises.

It is one plain message at one line and column (PRD section 11,
STRUCT-001).
"""

from __future__ import annotations

__all__ = ["ParseError"]


class ParseError(Exception):
    """A file leaves the supported subset of YAML.

    Attributes:
        message: What is wrong.
        line: The line, counted from 1.
        column: The column, counted from 1, in bytes.
    """

    def __init__(self, message: str, line: int, column: int) -> None:
        """Keep the message and the place.

        Args:
            message: What is wrong.
            line: The line, counted from 1.
            column: The column, counted from 1, in bytes.
        """
        super().__init__(f"line {line}, column {column}: {message}")
        self.message = message
        self.line = line
        self.column = column
