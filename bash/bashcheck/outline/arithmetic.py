# python-kind: library
"""Arithmetic commands, written between double parentheses.

One job: when the next token is the first `(` of `((`, take the whole
expression as text and as parts.
"""
from __future__ import annotations

__all__ = ["ArithmeticReader"]

from bashcheck.outline.pieces import Part
from bashcheck.outline.scanning import arith_end
from bashcheck.outline.stream import Stream
from bashcheck.outline.wordbase import Nesting


class ArithmeticReader:
    """Reads an arithmetic command from the token stream.

    Attributes:
        st: The token stream.
        nesting: Reads the parts of the expression.
    """

    def __init__(self, stream: Stream, nesting: Nesting) -> None:
        self.st = stream
        self.nesting = nesting

    def take(self) -> tuple[str, list[Part]] | None:
        """Consume an arithmetic command if the next `(` starts one.

        Returns:
            The text between and its parts, or None when this is not
            arithmetic.
        """
        st = self.st
        cur = st.cursor
        token = st.peek()
        if not cur.s.startswith("(", token.end):
            return None
        end = arith_end(cur.s, token.start)
        if end is None:
            return None
        text = cur.s[token.start + 2 : end - 2]
        # The "(" that was peeked is part of "((", so it is not a token
        # of its own.
        cur.tokens.pop()
        parts = self.nesting.fragment_parts(text, token.start + 2)
        st.lexer.jump(end)
        return text, parts
