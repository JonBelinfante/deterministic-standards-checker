# python-kind: library
"""The error the parser raises: one plain message at one line and column (PRD section 11, STRUCT-001)."""

from __future__ import annotations

class ParseError(Exception):
    def __init__(self, message: str, line: int, column: int) -> None:
        super().__init__(f"line {line}, column {column}: {message}")
        self.message = message
        self.line = line  # 1-based
        self.column = column  # 1-based, in bytes
