# python-kind: library
"""The test command `[[ ... ]]`.

One job: read the items of a `[[ ]]`: words, the operators `&& || < > (
)`, and the expression after `=~`, which is read as one word. The inside
of `[[ ]]` is not ordinary command syntax, so this parser reads the text
itself instead of asking the lexer for tokens.
"""
from __future__ import annotations

from bashcheck.outline.nodes import Node
from bashcheck.outline.stream import Stream
from bashcheck.outline.words import WordReader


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
            self._skip_blank_text()
            if cur.i >= n:
                raise st.err(t0.start, "[[ is not closed")
            if regex_next:
                self._read_regex(node)
                regex_next = False
                continue
            if self._read_operator(node, s[cur.i], cur.i):
                continue
            done, regex_next = self._read_test_word(node, t0)
            if done:
                break
        st.lexer.drop_lookahead()
        return node

    def _skip_blank_text(self) -> None:
        """Skip spaces, tabs, newlines and line continuations."""
        cur = self.st.cursor
        s, n = cur.s, cur.n
        while cur.i < n and (
            s[cur.i] in " \t\n"
            or (s[cur.i] == "\\" and s.startswith("\n", cur.i + 1))
        ):
            cur.i += 2 if s[cur.i] == "\\" else 1

    def _read_regex(self, node: Node) -> None:
        """The word after `=~` is read as a regular expression."""
        cur = self.st.cursor
        w = self.words.read_word("regex")
        cur.record("word", w.start, w.end, w.text)
        node.items.append(w)

    def _read_operator(self, node: Node, c: str, start: int) -> bool:
        """`(`, `)`, `&&`, `||`, `<` and `>` inside the test: one item. Returns whether one was read."""
        cur = self.st.cursor
        s = cur.s
        two = s[cur.i : cur.i + 2]
        if c in "()":
            text = c
        elif two in ("&&", "||"):
            text = two
        elif c in "<>" and not s.startswith("(", cur.i + 1):
            text = c
        else:
            return False
        node.items.append(text)
        cur.i += len(text)
        cur.record("op", start, cur.i, text)
        return True

    def _read_test_word(self, node: Node, t0) -> tuple:
        """Read one word of the test. Returns (whether `]]` closed the test, whether the next word is a `=~` pattern)."""
        st = self.st
        cur = st.cursor
        w = self.words.read_word("test")
        cur.record("word", w.start, w.end, w.text)
        if w.is_plain() and w.text == "]]":
            if not node.items:
                raise st.err(t0.start, "`[[` must contain an expression")
            node.close = st.pos(w.start)
            st.lexer.jump(cur.i)
            return True, False
        node.items.append(w)
        return False, w.is_plain() and w.text == "=~"
