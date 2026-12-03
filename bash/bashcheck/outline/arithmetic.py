# python-kind: library
"""Arithmetic commands: `(( ... ))`.

One job: when the next token is the first `(` of `((`, take the whole
expression as text and as parts.
"""
from __future__ import annotations

__all__ = ["ArithmeticReader"]

from bashcheck.outline.nodes import Part
from bashcheck.outline.scanning import arith_end
from bashcheck.outline.stream import Stream
from bashcheck.outline.wordbase import Nesting


class ArithmeticReader:
    def __init__(self, stream: Stream, nesting: Nesting) -> None:
        self.st = stream
        self.nesting = nesting

    def take(self) -> tuple[str, list[Part]] | None:
        """If the peeked '(' starts '(( ... ))', consume it and return (the text between, its parts); else None."""
        st = self.st
        cur = st.cursor
        token = st.peek()
        if not cur.s.startswith("(", token.end):
            return None
        end = arith_end(cur.s, token.start)
        if end is None:
            return None
        text = cur.s[token.start + 2 : end - 2]
        cur.tokens.pop()  # the "(" that was peeked is part of "((", not a token of its own
        parts = self.nesting.fragment_parts(text, token.start + 2)
        st.lexer.jump(end)
        return text, parts
