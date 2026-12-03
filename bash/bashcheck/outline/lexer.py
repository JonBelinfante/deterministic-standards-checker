# python-kind: library
"""The lexer: cuts the text into tokens, one at a time, with one token of
look-ahead.

One job: skip blanks, line continuations and comments (comments are
recorded), recognise operators and redirections with a file descriptor,
hand words to the word reader, and tell the here-document reader when a
newline is reached.
"""
from __future__ import annotations

from typing import Callable, Optional

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.heredocs import HeredocReader
from bashcheck.outline.tokens import OPS, Tok
from bashcheck.outline.words import WordReader


class Lexer:
    def __init__(
        self,
        cursor: Cursor,
        words: WordReader,
        heredocs: HeredocReader,
        checkpoint: Optional[Callable[[], None]] = None,
    ) -> None:
        self.checkpoint = checkpoint  # called between tokens; may raise to stop the parse (the time limit)
        self.cur = cursor
        self.words = words
        self.heredocs = heredocs
        self.buf: Optional[Tok] = None
        self.last_end = 0

    def peek(self) -> Tok:
        if self.buf is None:
            if self.checkpoint is not None:
                self.checkpoint()
            self.buf = self._lex()
        return self.buf

    def next(self) -> Tok:
        t = self.peek()
        self.buf = None
        self.last_end = t.end
        return t

    def jump(self, end: int) -> None:
        """Continue from offset `end`, as if everything before it had been read (the look-ahead is dropped)."""
        self.buf = None
        self.cur.i = end
        self.last_end = end

    def drop_lookahead(self) -> None:
        self.buf = None

    def word_token(self, mode: str = "word") -> Tok:
        w = self.words.read_word(mode)
        self.cur.record("word", w.start, w.end, w.text)
        return Tok("word", w.text, w.start, w.end, word=w)

    def _lex(self) -> Tok:
        """Return the next token. Blanks, line continuations and comments
        are skipped (comments are recorded), and a newline also reads
        the here-document bodies waiting for it."""
        token = self._skip_blanks()
        if token is not None:
            return token
        cur = self.cur
        s = cur.s
        i = cur.i
        token = self._fd_redirect(i)
        if token is not None:
            return token
        if s[i] in "<>" and s.startswith("(", i + 1):
            return self.word_token()
        op = self._match_op(i)
        if op:
            cur.i = i + len(op)
            if op == ";":
                cur.semis.append(cur.pos(i))
            cur.record("op", i, cur.i, op)
            return Tok("op", op, i, cur.i)
        return self.word_token()

    def _skip_blanks(self) -> Optional[Tok]:
        """Skip blanks, line continuations and comments. Returns the
        end-of-file or newline token, or None when a token starts at the
        cursor."""
        cur = self.cur
        s, n = cur.s, cur.n
        skipping = True
        while skipping:
            i = cur.i
            if i >= n:
                return Tok("eof", "", n, n)
            c = s[i]
            if c in " \t":
                cur.i += 1
                continue
            if c == "\\" and s.startswith("\n", i + 1):
                cur.i += 2
                continue
            if c == "#":
                cur.i = cur.take_comment(i)
                continue
            if c == "\n":
                cur.i += 1
                self.heredocs.read_bodies()
                return Tok("nl", "\n", i, i + 1)
            skipping = False
        return None

    def _fd_redirect(self, i: int) -> Optional[Tok]:
        """A redirection with a file descriptor prefix: `2>&1`, `3<file`; None when there is none at `i`."""
        cur = self.cur
        s, n = cur.s, cur.n
        j = i
        while j < n and s[j].isdigit():
            j += 1
        if j > i and j < n and s[j] in "<>" and not s.startswith("(", j + 1):
            op = self._match_op(
                j
            )  # always a redirection: `<(` and `>(` were left out above
            cur.i = j + len(op)
            cur.record("op", i, cur.i, s[i : cur.i])
            return Tok("op", op, i, cur.i, fd=s[i:j])
        return None

    def _match_op(self, i: int) -> Optional[str]:
        for op in OPS:
            if self.cur.s.startswith(op, i):
                return op
        return None
