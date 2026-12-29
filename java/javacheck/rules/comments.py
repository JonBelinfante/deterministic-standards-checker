# python-kind: library
"""The rules of comments and of the annotations that silence a tool.

CMT-001 finds commented-out code: a `//` comment, a run of them, or a
`/* */` comment that is alone on its line and whose text reads as Java
statements or declarations (Java decision on Q190 to Q192). CMT-002
judges the words `TODO`, `FIXME` and `XXX` in any comment. CMT-003
finds the comments that silence a tool. CMT-004 finds the annotations
`@SuppressWarnings` and `@SuppressFBWarnings`. A finding of CMT-001
and CMT-003 is at the first character of the comment, a finding of
CMT-002 at the word. The details name things and quote no value.
"""

__all__ = ["Cmt001", "Cmt002", "Cmt003", "Cmt004", "RULES"]

from collections.abc import Callable, Iterator
import itertools
from typing import override

from javacheck import nodes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import ascii as ascii_text
from javacheck.syntax import tree
from javacheck.syntax.decode import decode
from javacheck.syntax.snippet import reads_as_code
from javacheck.syntax.tokens import Comment

_NOWHERE = -2

_BLANKS = " \t\f"
_STAR_BLANKS = " \t\f*"
_WORDS = ("TODO", "FIXME", "XXX")
_WORD_CHARS = ascii_text.LETTERS | ascii_text.DIGITS | frozenset("_$")
_MARKERS = (
    "nopmd",
    "nosonar",
    "checkstyle:off",
    "checkstyle:on",
    "noinspection",
    "@formatter:off",
    "@formatter:on",
    "fmt:off",
    "fmt:on",
)
_SUPPRESSIONS = frozenset(("SuppressWarnings", "SuppressFBWarnings"))


def _at_offset(source: Source, offset: int, detail: str) -> base.Finding:
    line, column = source.parsed.decoded.lines.position(offset)
    return base.Finding(line, column, detail)


def _line_of(source: Source, offset: int) -> int:
    return source.parsed.decoded.lines.position(offset)[0]


def _alone(source: Source, comment: Comment) -> bool:
    # True when nothing but white space comes before it on its line.
    decoded = source.parsed.decoded
    line, _ = decoded.lines.position(comment.start)
    before = decoded.text[decoded.lines.starts[line - 1] : comment.start]
    return before.strip(_BLANKS) == ""


def _body_lines(body: str) -> list[str]:
    # The lines of a text, split by the one module that splits lines.
    decoded = decode(body.encode("utf-8"))
    starts = decoded.lines.starts
    ends = decoded.lines.ends
    stops = [
        starts[number + 1] - len(ends[number])
        for number in range(len(starts) - 1)
    ]
    stops.append(len(decoded.text))
    return [
        decoded.text[start:stop]
        for start, stop in zip(starts, stops, strict=False)
    ]


def _block_text(comment: Comment) -> str:
    # The text of a block comment: no markers, no leading stars.
    lines = _body_lines(comment.text[2:-2])
    return "\n".join(line.lstrip(_STAR_BLANKS) for line in lines)


def _is_line_comment(comment: Comment) -> bool:
    return comment.kind == "line" and not comment.text.startswith("///")


def _joined(group: list[Comment]) -> tuple[int, str]:
    text = "\n".join(item.text[2:].rstrip("\r\n") for item in group)
    return group[0].start, text


def _line_runs(source: Source) -> Iterator[tuple[int, str]]:
    # The `//` comments alone on their lines, in runs of adjacent lines.
    group: list[Comment] = []
    last = _NOWHERE
    for comment in source.parsed.comments:
        if not (_is_line_comment(comment) and _alone(source, comment)):
            continue
        line = _line_of(source, comment.start)
        if group and line != last + 1:
            yield _joined(group)
            group = []
        group.append(comment)
        last = line
    if group:
        yield _joined(group)


def _units(source: Source) -> list[tuple[int, str]]:
    # The offset and the text of each unit CMT-001 judges: a run of
    # `//` comments on adjacent lines, or one `/* */` comment.
    blocks = [
        (comment.start, _block_text(comment))
        for comment in source.parsed.comments
        if comment.kind == "block" and _alone(source, comment)
    ]
    return sorted((*_line_runs(source), *blocks))


class Cmt001(base.Rule):
    """JAV-CMT-001: no commented-out code."""

    rule_id = "JAV-CMT-001"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        return base.report(
            _at_offset(source, offset, "A comment is code.")
            for offset, text in _units(source)
            if reads_as_code(text)
        )


def _is_word_char(text: str, index: int) -> bool:
    return 0 <= index < len(text) and text[index] in _WORD_CHARS


def _skip(text: str, index: int, accepts: Callable[[str], bool]) -> int:
    while index < len(text) and accepts(text[index]):
        index += 1
    return index


def _upper_or_digit(char: str) -> bool:
    return ascii_text.is_upper(char) or ascii_text.is_digit(char)


def _ticket_end(text: str, index: int) -> int:
    # The index after `(ABC-123):` that starts at index, or -1.
    first = index + 1
    if not text.startswith("(", index) or not ascii_text.is_upper(
        text[first : first + 1]
    ):
        return -1
    hyphen = _skip(text, first, _upper_or_digit)
    if not text.startswith("-", hyphen):
        return -1
    stop = _skip(text, hyphen + 1, ascii_text.is_digit)
    if stop == hyphen + 1 or not text.startswith("):", stop):
        return -1
    return stop + 2


def _words_in(text: str) -> Iterator[tuple[int, int]]:
    # The index and the end of each whole word TODO, FIXME and XXX.
    for word in _WORDS:
        index = text.find(word)
        while index >= 0:
            end = index + len(word)
            if not _is_word_char(text, index - 1) and not _is_word_char(
                text, end
            ):
                yield index, end
            index = text.find(word, index + 1)


def _unticketed(comment: Comment) -> list[int]:
    # The offsets of the words in a comment that name no ticket.
    return [
        comment.start + index
        for index, end in sorted(_words_in(comment.text))
        if _ticket_end(comment.text, end) < 0
    ]


class Cmt002(base.Rule):
    """JAV-CMT-002: a to-do names a ticket."""

    rule_id = "JAV-CMT-002"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        offsets = itertools.chain.from_iterable(
            _unticketed(comment) for comment in source.parsed.comments
        )
        found = [
            _at_offset(
                source,
                offset,
                "A TODO, FIXME or XXX does not name a ticket.",
            )
            for offset in offsets
        ]
        return base.report(
            sorted(found, key=lambda one: (one.line, one.column))
        )


class Cmt003(base.Rule):
    """JAV-CMT-003: no comment that silences a tool."""

    rule_id = "JAV-CMT-003"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        return base.report(
            _at_offset(source, comment.start, "A comment silences a tool.")
            for comment in source.parsed.comments
            if any(
                marker in ascii_text.fold(comment.text) for marker in _MARKERS
            )
        )


class Cmt004(base.TreeRule):
    """JAV-CMT-004: no `@SuppressWarnings`, no `@SuppressFBWarnings`."""

    rule_id = "JAV-CMT-004"

    @override
    def check_tree(
        self, unit: tree.CompilationUnit, source: Source
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        return base.report(
            base.at_node(source, found, "An annotation silences a tool.")
            for found in nodes.below(unit)
            if isinstance(found, tree.Annotation)
            and tokens[found.name.parts[-1]].text in _SUPPRESSIONS
        )


RULES: tuple[type[base.Rule], ...] = (Cmt001, Cmt002, Cmt003, Cmt004)
