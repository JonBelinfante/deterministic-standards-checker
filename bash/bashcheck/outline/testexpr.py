# python-kind: library
"""The test command, written between double brackets.

One job: read the items of a `[[ ]]`: words, the operators `&& || < > (
)`, and the expression after `=~`, which is read as one word. The inside
of `[[ ]]` is not ordinary command syntax, so this parser reads the text
itself instead of asking the lexer for tokens.
"""
from __future__ import annotations

__all__ = ["DoubleBracketParser"]

from bashcheck.outline.nodes import Node
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import Tok
from bashcheck.outline.words import WordReader


class DoubleBracketParser:
    """Parses the test command.

    Attributes:
        st: The token stream.
        words: The word reader.
    """

    keywords = ("[[",)

    def __init__(self, stream: Stream, words: WordReader) -> None:
        self.st = stream
        self.words = words

    def parse(self, keyword: str) -> Node:
        """Parse a test command.

        A test not closed by `]]` is an error.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the construct.
        """
        st = self.st
        cur = st.cursor
        t0 = st.take()  # the [[ word
        node = st.node("test", t0.start)
        node.items = []
        text, length = cur.s, cur.n
        regex_next = False
        while True:
            self._skip_blank_text()
            if cur.i >= length:
                raise st.err(t0.start, "[[ is not closed")
            if regex_next:
                self._read_regex(node)
                regex_next = False
                continue
            if self._read_operator(node, text[cur.i], cur.i):
                continue
            done, regex_next = self._read_test_word(node, t0)
            if done:
                break
        st.lexer.drop_lookahead()
        return node

    def _skip_blank_text(self) -> None:
        """Skip spaces, tabs, newlines and line continuations."""
        cur = self.st.cursor
        text, length = cur.s, cur.n
        while cur.i < length and (
            text[cur.i] in " \t\n"
            or (text[cur.i] == "\\" and text.startswith("\n", cur.i + 1))
        ):
            cur.i += 2 if text[cur.i] == "\\" else 1

    def _read_regex(self, node: Node) -> None:
        """Read the word after `=~` as a regular expression.

        Args:
            node: The test node.
        """
        cur = self.st.cursor
        word = self.words.read_word("regex")
        cur.record("word", word.start, word.end, word.text)
        node.items.append(word)

    def _read_operator(self, node: Node, character: str, start: int) -> bool:
        """Read an operator inside the test as one item.

        The operators are `(`, `)`, `&&`, `||`, `<` and `>`.

        Args:
            node: The test node.
            character: The character at the cursor.
            start: Where it is.

        Returns:
            True if an operator was read.
        """
        cur = self.st.cursor
        source = cur.s
        two = source[cur.i : cur.i + 2]
        if character in "()":
            text = character
        elif two in ("&&", "||"):
            text = two
        elif character in "<>" and not source.startswith("(", cur.i + 1):
            text = character
        else:
            return False
        node.items.append(text)
        cur.i += len(text)
        cur.record("op", start, cur.i, text)
        return True

    def _read_test_word(self, node: Node, t0: Tok) -> tuple[bool, bool]:
        """Read one word of the test.

        Args:
            node: The test node.
            t0: The token of `[[`.

        Returns:
            Whether `]]` closed the test, and whether the next word is a
            `=~` pattern.
        """
        st = self.st
        cur = st.cursor
        word = self.words.read_word("test")
        cur.record("word", word.start, word.end, word.text)
        if word.is_plain() and word.text == "]]":
            if not node.items:
                raise st.err(t0.start, "`[[` must contain an expression")
            node.close = st.pos(word.start)
            st.lexer.jump(cur.i)
            return True, False
        node.items.append(word)
        return False, word.is_plain() and word.text == "=~"
