# python-kind: library
"""The token stream: what every grammar parser uses to look at tokens and
report errors.

One job: give the parsers the same few operations (peek, next, keyword
test, expect a keyword, build and close a node) so that none of them
touches the lexer or the cursor in its own way.
"""
from __future__ import annotations

from typing import Optional

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.lexer import Lexer
from bashcheck.outline.nodes import Node, ParseError
from bashcheck.outline.tokens import RESERVED, Tok


class Stream:
    def __init__(self, cursor: Cursor, lexer: Lexer) -> None:
        self.cursor = cursor
        self.lexer = lexer

    def peek(self) -> Tok:
        return self.lexer.peek()

    def next(self) -> Tok:
        return self.lexer.next()

    def pos(self, offset: int) -> tuple[int, int]:
        return self.cursor.pos(offset)

    def err(self, offset: int, message: str) -> ParseError:
        return self.cursor.err(offset, message)

    def node(self, kind: str, offset: int) -> Node:
        return self.cursor.node(kind, offset)

    def finish(self, node: Node) -> Node:
        node.end_line = self.cursor.pos(max(self.lexer.last_end - 1, 0))[0]
        return node

    def kw(self, token: Tok) -> Optional[str]:
        """The reserved word the token is, if it is one."""
        if (
            token.kind == "word"
            and token.word.is_plain()
            and token.value in RESERVED
        ):
            return token.value
        return None

    def skip_newlines(self) -> None:
        while self.peek().kind == "nl":
            self.next()

    def is_op(self, token: Tok, *values: str) -> bool:
        return token.kind == "op" and token.value in values

    def expect_kw(self, name: str, opener: Optional[Tok] = None) -> Tok:
        """Take the keyword `name`. If the file ends first, the error is at `opener`, where it was opened."""
        token = self.peek()
        if self.kw(token) != name:
            if token.kind == "eof" and opener is not None:
                raise self.err(
                    opener.start, f"`{opener.value}` must end with `{name}`"
                )
            found = token.value if token.kind != "eof" else "end of file"
            raise self.err(token.start, f"expected {name!r}, found {found!r}")
        return self.next()
