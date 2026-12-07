# python-kind: library
"""The cursor: where we are, and what has been seen.

One job: hold the text, the read position, and turn offsets into line
and column. The things that are collected on the way (comments, `;`
positions, tokens) are kept here too, because every reader adds to them.
Nothing here knows what Bash means.
"""
from __future__ import annotations

__all__ = ["Cursor", "MAX_NESTING", "Shifted"]

from bashcheck.outline.document import Source
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Comment, ParseError, Part


class Shifted:
    """Finds positions in text taken from inside another file.

    Backticks and here-document bodies are parsed this way.

    Attributes:
        outer: The source of the surrounding text.
        base: Where this text starts in the surrounding text.
    """

    def __init__(self, outer: Source | Shifted, base: int) -> None:
        self.outer, self.base = outer, base

    def pos(self, offset: int) -> tuple[int, int]:
        """Give the line and column of a character.

        Args:
            offset: The offset in this text.

        Returns:
            The line and the column in the file.
        """
        return self.outer.pos(self.base + offset)

    def file_offset(self, offset: int) -> int:
        """Give where a character is in the whole file.

        Args:
            offset: The offset in this text.

        Returns:
            The offset in the whole file.
        """
        return self.outer.file_offset(self.base + offset)


# The most levels of nesting the parser reads (statement lists and word
# parts inside one another). A fixed number, not Python's recursion
# limit, so that every machine accepts and refuses the same files.
# Python fails at about 150 levels; real scripts use fewer than 20.
MAX_NESTING = 64


class Cursor:
    """The text being read and the record of what was seen.

    Attributes:
        depth: How many levels deep the text is read.
        s: The text.
        n: The length of the text.
        i: The read position.
        src: Turns offsets into positions.
        semis: The positions of the `;` separators.
        tokens: The kind, start, end and text of each token.
        comments: The comments seen.
    """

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
        # How many levels deep this text is read, counting the text it
        # sits inside.
        self.depth = depth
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
        """Give the line and column of a character.

        Args:
            offset: The offset in this text.

        Returns:
            The line and the column in the file.
        """
        return self.src.pos(offset)

    def err(self, offset: int, message: str) -> ParseError:
        """Make a parse error at a character.

        Args:
            offset: The offset in this text.
            message: What is wrong.

        Returns:
            The error, for the caller to raise.
        """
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
        """Make a word part with its place in the file.

        Args:
            kind: The kind of part.
            start: Where it starts in this text.
            end: Where it ends in this text.
            text: The text of the part.
            inner: What the part holds.

        Returns:
            The new part.
        """
        line, col = self.pos(start)
        part = Part(kind, start, end, text, inner, line=line, col=col)
        part.file_start, part.file_end = self.src.file_offset(
            start
        ), self.src.file_offset(end)
        return part

    def node(self, kind: str, offset: int) -> Node:
        """Make a node that starts at a character.

        Args:
            kind: The kind of node.
            offset: The offset in this text.

        Returns:
            The new node.
        """
        line, col = self.pos(offset)
        return Node(kind, line, col)

    def enter(self, offset: int) -> None:
        """Go one level deeper.

        Every read that can contain another (a statement list, a quoted
        or braced word part) calls this first and `leave` last. A read
        that fails ends the whole parse, so `leave` need not run then.

        Args:
            offset: Where the nested read starts.

        Raises:
            ParseError: If the nesting passes the limit.
        """
        self.depth += 1
        if self.depth > MAX_NESTING:
            raise self.err(
                offset, f"nested more than {MAX_NESTING} levels deep"
            )

    def leave(self) -> None:
        """Come back up one level."""
        self.depth -= 1

    def record(self, kind: str, start: int, end: int, text: str) -> None:
        """Note a token, with offsets in the whole file.

        Args:
            kind: The kind of token.
            start: Where it starts in this text.
            end: Where it ends in this text.
            text: The text of the token.
        """
        self.tokens.append(
            (
                kind,
                self.src.file_offset(start),
                self.src.file_offset(end),
                text,
            )
        )

    def take_comment(self, offset: int) -> int:
        """Record the comment that starts at an offset.

        Args:
            offset: Where the comment starts.

        Returns:
            The offset of its end: the newline or the end of the text.
        """
        text = self.s
        end = text.find("\n", offset)
        end = self.n if end < 0 else end
        line, col = self.pos(offset)
        before = text[text.rfind("\n", 0, offset) + 1 : offset]
        self.comments.append(
            Comment(line, col, text[offset:end], own_line=before.strip() == "")
        )
        return end
