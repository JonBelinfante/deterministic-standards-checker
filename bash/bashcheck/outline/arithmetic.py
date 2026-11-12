"""Arithmetic commands: `(( ... ))`.

One job: when the next token is the first `(` of `((`, take the whole expression as text and as parts.
"""
from __future__ import annotations

from typing import Optional

from .scanning import arith_end
from .stream import Stream
from .words import Nesting


class ArithmeticReader:
    def __init__(self, stream: Stream, nesting: Nesting) -> None:
        self.st = stream
        self.nesting = nesting

    def take(self):
        """If the peeked '(' starts '(( ... ))', consume it and return (the text between, its parts); else None."""
        st = self.st
        cur = st.cursor
        t = st.peek()
        if not cur.s.startswith("(", t.end):
            return None
        end = arith_end(cur.s, t.start)
        if end is None:
            return None
        text = cur.s[t.start + 2:end - 2]
        if cur.tokens and cur.tokens[-1][1] == cur.src.file_offset(t.start):
            cur.tokens.pop()  # the "(" that was peeked is part of "((", not a token of its own
        parts = self.nesting.fragment_parts(text, t.start + 2)
        st.lexer.jump(end)
        return text, parts
