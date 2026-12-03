# python-kind: library
"""Here-documents: the bodies that follow the line of the command that
asked for them.

One job: remember which here-documents are waiting, and read each body
when the lexer reaches the newline.
"""
from __future__ import annotations

__all__ = ["BodyParts", "HeredocReader"]

from typing import Protocol

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.kinds import BODY, NEWLINE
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

    def first_unclosed(self) -> Redirect | None:
        return self.pending[0] if self.pending else None

    def read_bodies(self) -> None:
        """Read the body of each pending here-document, which starts on the
        line after its command and ends at the delimiter line. An
        unquoted delimiter means the body is read for expansions, like a
        double-quoted string."""
        for redirect in self.pending:
            self._read_body(redirect)
        self.pending = []

    def _read_body(self, redirect: Redirect) -> None:
        cur = self.cur
        text = cur.s
        heredoc = redirect.heredoc
        body_start = cur.i
        lines, line_start = self._read_lines(redirect, heredoc)
        heredoc[BODY] = NEWLINE.join(lines) + (NEWLINE if lines else "")
        tabs = (
            len(text[line_start : cur.i])
            - len(text[line_start : cur.i].lstrip("\t"))
            if heredoc["strip_tabs"]
            else 0
        )
        heredoc["file_start"], heredoc["file_end"] = cur.src.file_offset(
            body_start
        ), cur.src.file_offset(line_start + tabs)
        heredoc["parts"] = None
        if not heredoc["quoted"] and heredoc[BODY]:
            heredoc["parts"] = self.bodies.heredoc_parts(
                heredoc[BODY], body_start
            )
        heredoc["body_line"] = cur.pos(body_start)[0]
        heredoc["end_line"] = cur.pos(max(cur.i - 1, 0))[0]

    def _read_lines(
        self, redirect: Redirect, heredoc: dict[str, object]
    ) -> tuple[list[str], int]:
        """The lines of one body and where its delimiter line starts. With
        no closer at column 1, an indented line that is the delimiter is
        read as the closer, so that HDC-002 can say so."""
        cur = self.cur
        lines = []
        indented = None  # the first line that is the delimiter with spaces or tabs before it: (lines before, start, end)
        while cur.i < cur.n:
            line_start, line = self._take_line()
            check = line.lstrip("\t") if heredoc["strip_tabs"] else line
            if check == heredoc["delimiter"]:
                return lines, line_start
            if indented is None and line.lstrip(" \t") == heredoc["delimiter"]:
                indented = (len(lines), line_start, cur.i)
            lines.append(line)
        if indented is None:
            raise ParseError(
                redirect.line,
                redirect.col,
                f"unclosed here-document `{heredoc['delimiter']}`",
            )
        del lines[indented[0] :]
        cur.i = indented[2]
        return lines, indented[1]

    def _take_line(self) -> tuple[int, str]:
        """(where the line starts, its text) for the line at the cursor, and move past it."""
        cur = self.cur
        line_start = cur.i
        newline = cur.s.find(NEWLINE, cur.i)
        end = cur.n if newline < 0 else newline
        line = cur.s[cur.i : end]
        cur.i = min(end + 1, cur.n)
        return line_start, line
