# python-kind: library
"""The lexer: cuts the text into tokens, one at a time.

It keeps one token of look-ahead.

One job: skip blanks, line continuations and comments (comments are
recorded), recognise operators and redirections with a file descriptor,
hand words to the word reader, and tell the here-document reader when a
newline is reached.
"""
from __future__ import annotations

__all__ = ["Lexer"]

from typing import Callable

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.heredocs import HeredocReader
from bashcheck.outline.kinds import NEWLINE, OP, WORD
from bashcheck.outline.tokens import OPS, Tok
from bashcheck.outline.words import WordReader


class Lexer:
    """Cuts the text into tokens, with one of look-ahead.

    Attributes:
        checkpoint: Called between tokens; may raise to stop the parse.
        cur: The cursor.
        words: The word reader.
        heredocs: The here-document reader.
        buf: The token looked at but not taken.
        last_end: Where the last token taken ends.
    """

    def __init__(
        self,
        cursor: Cursor,
        words: WordReader,
        heredocs: HeredocReader,
        checkpoint: Callable[[], None] | None = None,
    ) -> None:
        # Called between tokens; may raise to stop the parse (the time
        # limit).
        self.checkpoint = checkpoint
        self.cur = cursor
        self.words = words
        self.heredocs = heredocs
        self.buf: Tok | None = None
        self.last_end = 0

    def peek(self) -> Tok:
        """Look at the next token without taking it.

        Returns:
            The token.
        """
        if self.buf is None:
            if self.checkpoint is not None:
                self.checkpoint()
            self.buf = self._lex()
        return self.buf

    def take(self) -> Tok:
        """Take the next token.

        Returns:
            The token.
        """
        token = self.peek()
        self.buf = None
        self.last_end = token.end
        return token

    def jump(self, end: int) -> None:
        """Continue from an offset, dropping the look-ahead.

        It is as if everything before the offset had been read.

        Args:
            end: The offset to continue from.
        """
        self.buf = None
        self.cur.i = end
        self.last_end = end

    def drop_lookahead(self) -> None:
        """Forget the token looked at but not taken."""
        self.buf = None

    def word_token(self, mode: str = WORD) -> Tok:
        """Read a word and record it as a token.

        Args:
            mode: How the word is read.

        Returns:
            The token.
        """
        word = self.words.read_word(mode)
        self.cur.record(WORD, word.start, word.end, word.text)
        return Tok(WORD, word.text, word.start, word.end, word=word)

    def _lex(self) -> Tok:
        """Return the next token.

        Blanks, line continuations and comments are skipped (comments
        are recorded), and a newline also reads the here-document bodies
        waiting for it.

        Returns:
            The token.
        """
        token = self._skip_blanks() or self._fd_redirect(self.cur.i)
        if token is None:
            token = self._operator_or_word()
        return token

    def _operator_or_word(self) -> Tok:
        """Read the operator or the word at the cursor.

        Returns:
            The token.
        """
        cur = self.cur
        text = cur.s
        offset = cur.i
        op = None
        if not (text[offset] in "<>" and text.startswith("(", offset + 1)):
            op = self._match_op(offset)
        if not op:
            return self.word_token()
        cur.i = offset + len(op)
        if op == ";":
            cur.semis.append(cur.pos(offset))
        cur.record(OP, offset, cur.i, op)
        return Tok(OP, op, offset, cur.i)

    def _skip_blanks(self) -> Tok | None:
        """Skip blanks, line continuations and comments.

        Returns:
            The end-of-file or newline token, or None when a token
            starts at the cursor.
        """
        cur = self.cur
        text, length = cur.s, cur.n
        skipping = True
        while skipping:
            offset = cur.i
            if offset >= length:
                return Tok("eof", "", length, length)
            character = text[offset]
            if character in " \t":
                cur.i += 1
                continue
            if character == "\\" and text.startswith(NEWLINE, offset + 1):
                cur.i += 2
                continue
            if character == "#":
                cur.i = cur.take_comment(offset)
                continue
            if character == NEWLINE:
                cur.i += 1
                self.heredocs.read_bodies()
                return Tok("nl", NEWLINE, offset, offset + 1)
            skipping = False
        return None

    def _fd_redirect(self, offset: int) -> Tok | None:
        """Read a redirection with a file descriptor prefix.

        Examples are `2>&1` and `3<file`.

        Args:
            offset: Where to look.

        Returns:
            The token, or None when there is none there.
        """
        cur = self.cur
        text, length = cur.s, cur.n
        end = offset
        while end < length and text[end].isdigit():
            end += 1
        if (
            end > offset
            and end < length
            and text[end] in "<>"
            and not text.startswith("(", end + 1)
        ):
            op = self._match_op(
                end
            )  # always a redirection: `<(` and `>(` were left out above
            cur.i = end + len(op)
            cur.record(OP, offset, cur.i, text[offset : cur.i])
            return Tok(OP, op, offset, cur.i, fd=text[offset:end])
        return None

    def _match_op(self, offset: int) -> str | None:
        for op in OPS:
            if self.cur.s.startswith(op, offset):
                return op
        return None
