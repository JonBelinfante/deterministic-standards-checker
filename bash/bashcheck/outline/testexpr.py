"""The test command `[[ ... ]]`.

One job: read the items of a `[[ ]]`: words, the operators `&& || < > ( )`, and the expression after `=~`, which is
read as one word. The inside of `[[ ]]` is not ordinary command syntax, so this parser reads the text itself instead
of asking the lexer for tokens.
"""
from __future__ import annotations

from .nodes import Node
from .stream import Stream
from .words import WordReader


class DoubleBracketParser:
    keywords = ("[[",)

    def __init__(self, stream: Stream, words: WordReader) -> None:
        self.st = stream
        self.words = words

    def parse(self, keyword: str) -> Node:
        """A test not closed by `]]` is an error."""
        st = self.st
        cur = st.cursor
        t0 = st.next()  # the [[ word
        node = st.node("test", t0.start)
        node.items = []
        s, n = cur.s, cur.n
        regex_next = False
        while True:
            while cur.i < n and (s[cur.i] in " \t\n" or (s[cur.i] == "\\" and s.startswith("\n", cur.i + 1))):
                cur.i += 2 if s[cur.i] == "\\" else 1
            if cur.i >= n:
                raise st.err(t0.start, "[[ is not closed")
            c = s[cur.i]
            start = cur.i
            if regex_next:
                w = self.words.read_word("regex")
                cur.record("word", w.start, w.end, w.text)
                node.items.append(w)
                regex_next = False
                continue
            if c in "()":
                node.items.append(c)
                cur.i += 1
                cur.record("op", start, cur.i, c)
                continue
            two = s[cur.i:cur.i + 2]
            if two in ("&&", "||"):
                node.items.append(two)
                cur.i += 2
                cur.record("op", start, cur.i, two)
                continue
            if c in "<>" and not s.startswith("(", cur.i + 1):
                node.items.append(c)
                cur.i += 1
                cur.record("op", start, cur.i, c)
                continue
            w = self.words.read_word("test")
            cur.record("word", w.start, w.end, w.text)
            if w.is_plain() and w.text == "]]":
                if not node.items:
                    raise st.err(t0.start, "`[[` must contain an expression")
                node.close = st.pos(w.start)
                st.lexer.jump(cur.i)
                break
            node.items.append(w)
            if w.is_plain() and w.text == "=~":
                regex_next = True
        st.lexer.drop_lookahead()
        return node
