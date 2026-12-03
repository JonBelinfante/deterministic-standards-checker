# python-kind: library
"""The result of parsing one file: its text, tokens and tree."""
from __future__ import annotations

__all__ = ["Outline", "Source"]

import bisect
from typing import Callable, Iterator

from bashcheck.outline.kinds import DOUBLE_QUOTED
from bashcheck.outline.nodes import Comment, Node, Part


class Source:
    def __init__(self, text: str) -> None:
        self.text = text
        self.line_starts = [0] + [
            index + 1
            for index, character in enumerate(text)
            if character == "\n"
        ]

    def file_offset(self, offset: int) -> int:
        """Offset in the whole file of character i of this text (the same, for the file itself)."""
        return offset

    def pos(self, offset: int) -> tuple[int, int]:
        line = bisect.bisect_right(self.line_starts, offset) - 1
        start = self.line_starts[line]
        return line + 1, len(self.text[start:offset].encode("utf-8")) + 1


class Outline:
    """The result of parsing one file."""

    def __init__(
        self,
        script: Node,
        comments: list[Comment],
        source: Source,
        semicolons: list[tuple[int, int]] | None = None,
        tokens: list[tuple[str, int, int, str]] | None = None,
    ) -> None:
        self.script, self.comments, self.source = script, comments, source
        self.tokens: list[tuple[str, int, int, str]] = (
            tokens or []
        )  # kind, start, end, text; offsets in the file
        self.semicolons: list[tuple[int, int]] = (
            semicolons or []
        )  # line, col of every ';' separator
        self._data_index: tuple[list[int], list[int]] | None = (
            None  # starts and ends of the data spans, merged
        )
        self._nodes: list[Node] | None = None
        self._memo: dict[str, object] = {}

    def walk(self) -> Iterator[Node]:
        """Every node of the file in source order. The tree is not changed
        once it is parsed, so it is walked once and the list is kept for
        every rule that asks."""
        if self._nodes is None:
            self._nodes = list(self.script.walk())
        return iter(self._nodes)

    def memo(self, key: str, build: Callable[[], object]) -> object:
        """A fact about this file that several rules need, worked out once: `build()` runs the first time `key` is asked for."""
        if key not in self._memo:
            self._memo[key] = build()
        return self._memo[key]

    def token_rows(self) -> list[list[tuple[str, int, int, str]]]:
        """The tokens in lists of siblings. A token inside another (a
        command inside `$( )` or backticks) is in a list of its own, so
        whitespace is only ever compared between tokens at the same
        level.
        """
        rows: dict[int, list[tuple[str, int, int, str]]] = {}
        open_tokens: list[tuple[str, int, int, str]] = []
        for token in sorted(
            self.tokens, key=lambda entry: (entry[1], -entry[2])
        ):
            while open_tokens and open_tokens[-1][2] <= token[1]:
                open_tokens.pop()
            rows.setdefault(
                id(open_tokens[-1]) if open_tokens else 0, []
            ).append(token)
            open_tokens.append(token)
        return list(rows.values())

    def parts(self) -> Iterator[tuple[Part, bool]]:
        """Every word part anywhere in the file, with whether it is inside
        double quotes. A command substitution starts a new context, so
        quotes around it do not reach what it holds. The body of a
        here-document is not counted as quoted."""

        def walk(
            parts: list[Part], *, quoted: bool
        ) -> Iterator[tuple[Part, bool]]:
            for part in parts:
                yield part, quoted
                if part.kind == DOUBLE_QUOTED:
                    yield from walk(part.inner, quoted=True)
                elif part.kind in ("param", "arith"):
                    yield from walk(part.inner or [], quoted=quoted)
                elif part.kind == "array":
                    for element in part.inner:
                        yield from walk(element.parts, quoted=False)

        for node in self.walk():
            for word in node.words():
                yield from walk(word.parts, quoted=False)
            for redirect in node.redirs:
                if redirect.heredoc is not None and redirect.heredoc.get(
                    "parts"
                ):
                    yield from walk(redirect.heredoc["parts"], quoted=False)

    def in_data(self, offset: int) -> bool:
        """True if the character at this file offset is inside a quoted
        string or a here-document body: text that is data, not
        layout."""
        if self._data_index is None:
            self._data_index = _merged(sorted(_data_spans(self)))
        starts, ends = self._data_index
        index = (
            bisect.bisect_right(starts, offset) - 1
        )  # the last span that starts at or before the offset
        return index >= 0 and offset < ends[index]


def _merged(spans: list[tuple[int, int]]) -> tuple[list[int], list[int]]:
    """Sorted spans joined into separate ones, as two lists (starts, ends),
    so that a point can be found by search. A point is inside the merged
    spans exactly when it is inside one of the originals.
    """
    starts: list[int] = []
    ends: list[int] = []
    for start, end in spans:
        if ends and start <= ends[-1]:
            ends[-1] = max(ends[-1], end)
        else:
            starts.append(start)
            ends.append(end)
    return starts, ends


def _data_spans(tree: Outline) -> Iterator[tuple[int, int]]:
    def walk_parts(parts: list[Part]) -> Iterator[tuple[int, int]]:
        for part in parts:
            if part.kind in ("sq", DOUBLE_QUOTED):
                yield part.file_start, part.file_end
            elif part.kind in (DOUBLE_QUOTED, "param"):
                yield from walk_parts(part.inner)
            elif part.kind == "array":
                for element in part.inner:
                    yield from walk_parts(element.parts)

    for node in tree.walk():
        for word in node.words():
            yield from walk_parts(word.parts)
        for redirect in node.redirs:
            if redirect.heredoc is not None:
                yield redirect.heredoc["file_start"], redirect.heredoc[
                    "file_end"
                ]
