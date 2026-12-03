# python-kind: library
"""Here-documents: the bodies that follow the line of the command that
asked for them.

One job: remember which here-documents are waiting, and read each body
when the lexer reaches the newline.
"""
from __future__ import annotations

from typing import Optional, Protocol

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.nodes import ParseError, Part, Redirect


class BodyParts(Protocol):
    def heredoc_parts(self, text: str, base: int) -> list[Part]:
        """The expansions in an unquoted here-document body."""


class HeredocReader:
    def __init__(self, cursor: Cursor, bodies: BodyParts) -> None:
        self.cur = cursor
        self.bodies = bodies
        self.pending: list[Redirect] = []

    def add(self, redirect: Redirect) -> None:
        """A `<<` was read: its body is due after the end of this line."""
        self.pending.append(redirect)

    def suspend(self) -> list[Redirect]:
        """Set the waiting here-documents aside (inside `$(..)` they belong to the inner text)."""
        saved, self.pending = self.pending, []
        return saved

    def restore(self, saved: list[Redirect]) -> None:
        self.pending = saved

    def first_unclosed(self) -> Optional[Redirect]:
        return self.pending[0] if self.pending else None

    def read_bodies(self) -> None:
        """Read the body of each pending here-document, which starts on the
        line after its command and ends at the delimiter line. An
        unquoted delimiter means the body is read for expansions, like a
        double-quoted string."""
        for r in self.pending:
            self._read_body(r)
        self.pending = []

    def _read_body(self, r) -> None:
        cur = self.cur
        s = cur.s
        h = r.heredoc
        body_start = cur.i
        lines, line_start = self._read_lines(r, h)
        h["body"] = "\n".join(lines) + ("\n" if lines else "")
        tabs = (
            len(s[line_start : cur.i])
            - len(s[line_start : cur.i].lstrip("\t"))
            if h["strip_tabs"]
            else 0
        )
        h["file_start"], h["file_end"] = cur.src.file_offset(
            body_start
        ), cur.src.file_offset(line_start + tabs)
        h["parts"] = None
        if not h["quoted"] and h["body"]:
            h["parts"] = self.bodies.heredoc_parts(h["body"], body_start)
        h["body_line"] = cur.pos(body_start)[0]
        h["end_line"] = cur.pos(max(cur.i - 1, 0))[0]

    def _read_lines(self, r, h) -> tuple:
        """The lines of one body and where its delimiter line starts. With
        no closer at column 1, an indented line that is the delimiter is
        read as the closer, so that HDC-002 can say so."""
        cur = self.cur
        lines = []
        indented = None  # the first line that is the delimiter with spaces or tabs before it: (lines before, start, end)
        while True:
            if cur.i >= cur.n:
                if indented is None:
                    raise ParseError(
                        r.line,
                        r.col,
                        f"unclosed here-document `{h['delimiter']}`",
                    )
                del lines[indented[0] :]
                cur.i = indented[2]
                return lines, indented[1]
            line_start, line = self._take_line()
            check = line.lstrip("\t") if h["strip_tabs"] else line
            if check == h["delimiter"]:
                return lines, line_start
            if indented is None and line.lstrip(" \t") == h["delimiter"]:
                indented = (len(lines), line_start, cur.i)
            lines.append(line)

    def _take_line(self) -> tuple:
        """(where the line starts, its text) for the line at the cursor, and move past it."""
        cur = self.cur
        line_start = cur.i
        j = cur.s.find("\n", cur.i)
        end = cur.n if j < 0 else j
        line = cur.s[cur.i : end]
        cur.i = min(end + 1, cur.n)
        return line_start, line
