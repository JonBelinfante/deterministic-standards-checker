# python-kind: library
"""The one error the parser raises (design 4.8).

Any bytes give a tree or a `ParseError`, never another exception.
"""

__all__ = ["ParseError"]


class ParseError(Exception):
    """The file cannot be read as a Dockerfile.

    Attributes:
        message: What is wrong. It never names a value.
        line: The line, counted from 1.
        column: The column, counted from 1.
    """

    def __init__(self, message: str, line: int, column: int) -> None:
        """Keep the message and the place.

        Args:
            message: What is wrong. It never names a value.
            line: The line, counted from 1.
            column: The column, counted from 1.
        """
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column
