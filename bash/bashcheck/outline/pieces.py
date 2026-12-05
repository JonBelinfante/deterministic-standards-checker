# python-kind: library
"""The pieces of a file: words, parts, redirects and comments."""

from __future__ import annotations

__all__ = [
    "Comment",
    "ESCAPED",
    "ParseError",
    "Part",
    "Position",
    "Redirect",
    "Word",
]

import re
from typing import NamedTuple

from bashcheck.outline.kinds import COL, LINE, LITERAL, PARTS, TEXT


ESCAPED = re.compile(r"\\(.)", flags=re.S)


class ParseError(Exception):
    """The file is not well formed.

    Attributes:
        line: The line of the fault.
        col: The column of the fault.
        message: What is wrong.
    """

    def __init__(self, line: int, col: int, message: str) -> None:
        super().__init__(f"{line}:{col}: {message}")
        self.line, self.col, self.message = line, col, message


class Position(NamedTuple):
    """A place in the file.

    Attributes:
        line: The line.
        col: The column, in bytes.
    """

    line: int
    col: int


class Part:
    """One piece of a word.

    The kind is lit, sq, dq, param, cmdsub, arith, backtick, ansic,
    procsub or array. What `inner` holds depends on it: parts for dq and
    param, nodes for cmdsub, procsub and backtick, and words for array.

    Attributes:
        kind: The kind of part.
        start: Where it starts in the text read.
        end: Where it ends in the text read.
        text: The text of the part.
        inner: What the part holds.
        line: The line it starts on.
        col: The column it starts at, in bytes.
        last: Where its last character is (set for arrays).
        file_start: Where it starts in the whole file.
        file_end: Where it ends in the whole file.
    """

    __slots__ = (
        "kind",
        "start",
        "end",
        TEXT,
        "inner",
        LINE,
        COL,
        "last",
        "file_start",
        "file_end",
    )

    def __init__(
        self,
        kind: str,
        start: int,
        end: int,
        text: str,
        inner: list[object] | None = None,
        *,
        line: int = 0,
        col: int = 0,
    ) -> None:
        self.kind, self.start, self.end, self.text, self.inner = (
            kind,
            start,
            end,
            text,
            inner,
        )
        self.line, self.col = line, col  # position in the file, in bytes
        self.last = Position(line, col)  # set again for arrays
        self.file_start, self.file_end = (
            start,
            end,
        )  # character offsets in the whole file

    def __repr__(self) -> str:
        return f"Part({self.kind},{self.text!r})"


class Word:
    """A word of the file, made of parts.

    Attributes:
        parts: The parts.
        start: Where it starts in the text read.
        end: Where it ends in the text read.
        text: The text of the word.
        line: The line it starts on.
        col: The column it starts at, in bytes.
    """

    __slots__ = (PARTS, "start", "end", TEXT, LINE, COL)

    def __init__(
        self,
        parts: list[Part],
        start: int,
        end: int,
        text: str,
        *,
        line: int,
        col: int,
    ) -> None:
        self.parts, self.start, self.end, self.text, self.line, self.col = (
            parts,
            start,
            end,
            text,
            line,
            col,
        )

    def is_plain(self) -> bool:
        """Say whether the word is one unquoted literal.

        Only such a word can be a reserved word.

        Returns:
            True if it is.
        """
        return len(self.parts) == 1 and self.parts[0].kind == LITERAL

    def static_value(self) -> str | None:
        """Give the value of a word that has no expansions.

        Returns:
            The value, or None if the word has an expansion.
        """
        out = []
        for part in self.parts:
            text = _plain_text(part)
            if text is None:
                return None
            out.append(text)
        return "".join(out)

    def __repr__(self) -> str:
        return f"Word({self.text!r})"


def _plain_text(part: Part) -> str | None:
    """Give the unescaped text of one plain part.

    Args:
        part: The part.

    Returns:
        The text of a literal or quoted literal, or None if it has an
        expansion.
    """
    if part.kind == LITERAL:
        return _unescape(part.text)
    if part.kind == "sq":
        return part.text[1:-1]
    if part.kind == "dq" and all(
        inner.kind == LITERAL for inner in part.inner
    ):
        return "".join(_unescape(inner.text) for inner in part.inner)
    return None


def _unescape(text: str) -> str:
    return ESCAPED.sub(r"\1", text)


class Redirect:
    """One redirection.

    Attributes:
        op: The operator.
        fd: The file descriptor prefix, if any.
        line: The line it is on.
        col: The column it starts at.
        target: The word after the operator.
        heredoc: What is known of the here-document, if it is one.
    """

    __slots__ = ("op", "fd", "target", LINE, COL, "heredoc")

    def __init__(self, op: str, fd: str | None, line: int, col: int) -> None:
        self.op, self.fd, self.line, self.col = op, fd, line, col
        self.target: Word | None = None
        # delimiter, quoted, strip_tabs, body, body_line, end_line,
        # parts
        self.heredoc: dict[str, object] | None = None


class Comment:
    """One comment.

    Attributes:
        line: The line it is on.
        col: The column it starts at.
        text: The text, from the `#`.
        own_line: Whether only blanks come before it.
    """

    __slots__ = (LINE, COL, TEXT, "own_line")

    def __init__(
        self, line: int, col: int, text: str, *, own_line: bool
    ) -> None:
        self.line, self.col, self.text, self.own_line = (
            line,
            col,
            text,
            own_line,
        )
