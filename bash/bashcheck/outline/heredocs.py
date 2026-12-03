# python-kind: library
"""Here-documents: bodies that follow the line asking.

One job: remember which here-documents are waiting, and read each body
when the lexer reaches the newline.
"""
from __future__ import annotations

__all__ = ["BodyParts", "HeredocReader"]

from typing import Protocol

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.kinds import BODY, NEWLINE
from bashcheck.outline.pieces import ParseError, Part, Redirect


class BodyParts(Protocol):
    """What the reader asks for the parts of a body."""

    def heredoc_parts(self, text: str, base: int) -> list[Part]:
        """Give the expansions in an unquoted body.

        Args:
            text: The body.
            base: Where the body starts.

        Returns:
            The parts.
        """


class HeredocReader:
    """Holds the waiting here-documents and reads them.

    Attributes:
        cur: The cursor.
        bodies: Reads the expansions in a body.
        pending: The redirections whose body is due.
    """

    def __init__(self, cursor: Cursor, bodies: BodyParts) -> None:
        self.cur = cursor
        self.bodies = bodies
        self.pending: list[Redirect] = []

    def add(self, redirect: Redirect) -> None:
        """Note a `<<`, whose body is due after this line.

        Args:
            redirect: The redirection.
        """
        self.pending.append(redirect)

    def suspend(self) -> list[Redirect]:
        """Set the waiting here-documents aside.

        Inside `$(..)` they belong to the inner text.

        Returns:
            The redirections set aside.
        """
        saved, self.pending = self.pending, []
        return saved

    def restore(self, saved: list[Redirect]) -> None:
        """Put back the here-documents set aside.

        Args:
            saved: What `suspend` returned.
        """
        self.pending = saved

    def first_unclosed(self) -> Redirect | None:
        """Give the first here-document still waiting.

        Returns:
            Its redirection, or None.
        """
        return self.pending[0] if self.pending else None

    def read_bodies(self) -> None:
        """Read the body of each waiting here-document.

        A body starts on the line after its command and ends at the
        delimiter line. An unquoted delimiter means the body is read for
        expansions, like a double-quoted string.
        """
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
        """Read the lines of one body.

        With no closer at column 1, an indented line that is the
        delimiter is read as the closer, so that HDC-002 can say so.

        Args:
            redirect: The redirection.
            heredoc: What is known of the here-document.

        Returns:
            The lines, and where the delimiter line starts.

        Raises:
            ParseError: If the here-document is never closed.
        """
        cur = self.cur
        lines = []
        # The first line that is the delimiter with blanks before it:
        # (lines before, start, end).
        indented = None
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
        """Take the line at the cursor and move past it.

        Returns:
            Where the line starts, and its text.
        """
        cur = self.cur
        line_start = cur.i
        newline = cur.s.find(NEWLINE, cur.i)
        end = cur.n if newline < 0 else newline
        line = cur.s[cur.i : end]
        cur.i = min(end + 1, cur.n)
        return line_start, line
