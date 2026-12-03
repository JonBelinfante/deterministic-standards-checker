# python-kind: library
"""The token stream that every grammar parser reads.

One job: give the parsers the same few operations (peek, next, keyword
test, expect a keyword, build and close a node) so that none of them
touches the lexer or the cursor in its own way.
"""
from __future__ import annotations

__all__ = ["Stream"]


from bashcheck.outline.cursor import Cursor
from bashcheck.outline.lexer import Lexer
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import ParseError
from bashcheck.outline.tokens import RESERVED, Tok


class Stream:
    """The few operations every grammar parser uses.

    Attributes:
        cursor: The cursor.
        lexer: The lexer.
    """

    def __init__(self, cursor: Cursor, lexer: Lexer) -> None:
        self.cursor = cursor
        self.lexer = lexer

    def peek(self) -> Tok:
        """Look at the next token without taking it.

        Returns:
            The token.
        """
        return self.lexer.peek()

    def take(self) -> Tok:
        """Take the next token.

        Returns:
            The token.
        """
        return self.lexer.take()

    def pos(self, offset: int) -> tuple[int, int]:
        """Give the line and column of a character.

        Args:
            offset: The offset in this text.

        Returns:
            The line and the column.
        """
        return self.cursor.pos(offset)

    def err(self, offset: int, message: str) -> ParseError:
        """Make a parse error at a character.

        Args:
            offset: The offset in this text.
            message: What is wrong.

        Returns:
            The error, for the caller to raise.
        """
        return self.cursor.err(offset, message)

    def node(self, kind: str, offset: int) -> Node:
        """Make a node that starts at a character.

        Args:
            kind: The kind of node.
            offset: The offset in this text.

        Returns:
            The new node.
        """
        return self.cursor.node(kind, offset)

    def finish(self, node: Node) -> Node:
        """Set the end line of a node from the last token.

        Args:
            node: The node.

        Returns:
            The same node.
        """
        node.end_line = self.cursor.pos(max(self.lexer.last_end - 1, 0))[0]
        return node

    def kw(self, token: Tok) -> str | None:
        """Give the reserved word a token is, if it is one.

        Args:
            token: The token.

        Returns:
            The word, or None.
        """
        if (
            token.kind == "word"
            and token.word.is_plain()
            and token.value in RESERVED
        ):
            return token.value
        return None

    def skip_newlines(self) -> None:
        """Take any newline tokens."""
        while self.peek().kind == "nl":
            self.take()

    def is_op(self, token: Tok, *values: str) -> bool:
        """Say whether a token is one of some operators.

        Args:
            token: The token.
            *values: The operators.

        Returns:
            True if it is.
        """
        return token.kind == "op" and token.value in values

    def expect_kw(self, name: str, opener: Tok | None = None) -> Tok:
        """Take a keyword that must come next.

        If the file ends first, the error is at the opener.

        Args:
            name: The keyword.
            opener: The token the construct was opened by.

        Returns:
            The token taken.

        Raises:
            ParseError: If something else comes next.
        """
        token = self.peek()
        if self.kw(token) != name:
            if token.kind == "eof" and opener is not None:
                raise self.err(
                    opener.start, f"`{opener.value}` must end with `{name}`"
                )
            found = token.value if token.kind != "eof" else "end of file"
            raise self.err(token.start, f"expected {name!r}, found {found!r}")
        return self.take()
