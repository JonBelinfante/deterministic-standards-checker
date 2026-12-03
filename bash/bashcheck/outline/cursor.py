# python-kind: library
"""The cursor: where we are in the text, and the record of what has been
seen.

One job: hold the text, the read position, and turn offsets into line
and column. The things that are collected on the way (comments, `;`
positions, tokens) are kept here too, because every reader adds to them.
Nothing here knows what Bash means.
"""
from __future__ import annotations

__all__ = ["Cursor", "MAX_NESTING", "Shifted"]

from bashcheck.outline.document import Source
from bashcheck.outline.nodes import Comment, Node, ParseError, Part


class Shifted:
    """Position lookup for text parsed from inside another file (backticks, here-document bodies)."""

    def __init__(self, outer: Source | Shifted, base: int) -> None:
        self.outer, self.base = outer, base

    def pos(self, offset: int) -> tuple[int, int]:
        return self.outer.pos(self.base + offset)

    def file_offset(self, offset: int) -> int:
        return self.outer.file_offset(self.base + offset)


# The most levels of nesting the parser reads (statement lists and word
# parts inside one another). A fixed number, not Python's recursion
# limit, so that every machine accepts and refuses the same files.
# Python fails at about 150 levels; real scripts use fewer than 20.
MAX_NESTING = 64


class Cursor:
    def __init__(
        self,
        text: str,
        outer: Source | Shifted | None = None,
        base: int = 0,
        *,
        semis: list[tuple[int, int]] | None = None,
        tokens: list[tuple[str, int, int, str]] | None = None,
        depth: int = 0,
    ) -> None:
        self.depth = depth  # how many levels deep this text is read, counting the text it sits inside
        self.s = text
        self.n = len(text)
        self.i = 0
        self.src = Shifted(outer, base) if outer is not None else Source(text)
        self.semis: list[tuple[int, int]] = semis if semis is not None else []
        self.tokens: list[tuple[str, int, int, str]] = (
            tokens if tokens is not None else []
        )  # kind, start, end, text
        self.comments: list[Comment] = []

    def pos(self, offset: int) -> tuple[int, int]:
        return self.src.pos(offset)

    def err(self, offset: int, message: str) -> ParseError:
        line, col = self.src.pos(offset)
        return ParseError(line, col, message)

    def part(
        self,
        kind: str,
        start: int,
        end: int,
        text: str,
        inner: list[object] | None = None,
    ) -> Part:
        line, col = self.pos(start)
        part = Part(kind, start, end, text, inner, line=line, col=col)
        part.file_start, part.file_end = self.src.file_offset(
            start
        ), self.src.file_offset(end)
        return part

    def node(self, kind: str, offset: int) -> Node:
        line, col = self.pos(offset)
        return Node(kind, line, col)

    def enter(self, offset: int) -> None:
        """One level deeper. Every read that can contain another (a
        statement list, a quoted or braced word part) calls this first
        and `leave` last. A read that fails ends the whole parse, so
        `leave` need not run then.
        """
        self.depth += 1
        if self.depth > MAX_NESTING:
            raise self.err(
                offset, f"nested more than {MAX_NESTING} levels deep"
            )

    def leave(self) -> None:
        self.depth -= 1

    def record(self, kind: str, start: int, end: int, text: str) -> None:
        self.tokens.append(
            (
                kind,
                self.src.file_offset(start),
                self.src.file_offset(end),
                text,
            )
        )

    def take_comment(self, offset: int) -> int:
        """Record the comment that starts at i and return the offset of its end (the newline or the end of text)."""
        text = self.s
        end = text.find("\n", offset)
        end = self.n if end < 0 else end
        line, col = self.pos(offset)
        before = text[text.rfind("\n", 0, offset) + 1 : offset]
        self.comments.append(
            Comment(line, col, text[offset:end], own_line=before.strip() == "")
        )
        return end
