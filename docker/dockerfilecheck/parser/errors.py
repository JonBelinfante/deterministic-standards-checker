"""The one error the parser raises (design 4.8). Any bytes give a tree or a ParseError, never another exception."""


class ParseError(Exception):
    """The file cannot be read as a Dockerfile. `line` and `column` are 1-based; the message names the problem, never a value."""

    def __init__(self, message: str, line: int, column: int) -> None:
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column
