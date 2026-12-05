# python-kind: library
"""WSP: line continuations and runs of spaces (WSP-003 and WSP-007)."""
from __future__ import annotations

__all__ = ["Wsp003", "Wsp007"]

import re
from typing import Iterator

from bashcheck.config import Thresholds
from bashcheck.cstylefor import header_faults
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.wsp_shared import (
    LIST_OPERATORS,
    OWNED_ELSEWHERE,
    SPACED_REDIRECTS,
    TIGHT_REDIRECTS,
    _BLANKS,
    _CLOSE,
    _ENCODING,
    _NEWLINE,
    _OP,
    _OPEN,
    _SPACE,
    _TEST_OPEN,
    _TEXT,
    _Gaps,
    _arithmetic_regions,
    _fault_offset,
    _mask_expansions,
    _operator,
)
from bashcheck.sources import SourceFile
from bashcheck.spacing import pairs


# Places counted back from the backslash that ends a line.
_BEFORE = -2

_SECOND_BEFORE = -3

_AFTER_OPEN = re.compile(r"\(([ \t]+)\S")

_BEFORE_CLOSE = re.compile(r"\S([ \t]+)\)")


def _continues(line: str) -> bool:
    """Whether the line ends in an unescaped backslash.

    Args:
        line: The line number.

    Returns:
        True if it continues. A blank line or a comment continues
        nothing.
    """
    stripped = line.lstrip(_BLANKS)
    if not stripped or stripped[0] == "#":
        return False
    trimmed = line.rstrip(_BLANKS)
    return (len(trimmed) - len(trimmed.rstrip("\\"))) % 2 == 1


def _spacing_fault(line: str) -> str | None:
    if len(line.rstrip(_BLANKS)) != len(line):
        return (
            "the backslash is followed by whitespace, which stops it "
            "continuing the line"
        )
    if (
        len(line) < 2
        or line[_BEFORE] != _SPACE
        or (len(line) >= -_SECOND_BEFORE and line[_SECOND_BEFORE] == _SPACE)
    ):
        return "a continuation backslash needs exactly one space before it"
    return None


class Wsp007(Rule):
    """A continuation backslash has one space before, none after."""

    rule_id = "BSH-WSP-007"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge each continuation backslash.

        It has exactly one space before it and nothing after it. A
        backslash in a comment or here-document body continues nothing
        and is skipped.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        outcome = Outcome()
        for number, line in source.real_lines:
            if tree is not None and tree.in_data(
                source.line_starts[number - 1]
            ):
                continue
            if not _continues(line):
                continue
            outcome.applicable = True
            detail = _spacing_fault(line)
            if detail is not None:
                outcome.findings.append(
                    Finding(
                        number,
                        len(line.rstrip(_BLANKS).encode(_ENCODING)),
                        detail,
                    )
                )
        return outcome


def _neighbours(
    source: SourceFile,
) -> Iterator[
    tuple[tuple[str, int, int, str], tuple[str, int, int, str], str]
]:
    """Each pair of tokens next to each other on one line.

    Args:
        source: The file being judged.

    Yields:
        Each pair, with the whitespace between them.
    """
    text = source.text
    for tokens in source.outline.token_rows():
        for left, right in pairs(tokens):
            gap = text[left[2] : right[1]]
            # the first token ended at a line continuation: the gap is
            # indentation
            continued = left[2] > 0 and text[left[2] - 1] == _NEWLINE
            if _NEWLINE not in gap and left[2] <= right[1] and not continued:
                yield left, right, gap


def _belongs_elsewhere(
    left: tuple[str, int, int, str], right: tuple[str, int, int, str]
) -> bool:
    """Whether a gap is judged by another rule.

    Args:
        left: The first token.
        right: The second token.

    Returns:
        True for a gap next to an operator, a bracket or a comment.
    """
    return (
        left[_TEXT] in OWNED_ELSEWHERE
        or right[_TEXT] in OWNED_ELSEWHERE
        or left[_TEXT] in (_TEST_OPEN, "{")
        or right[_TEXT] in ("]]", "}")
        or _is_operator(left)
        or _is_operator(right)
        or left[_TEXT].endswith("=")
    )


def _spaces_in_tests(source):
    """Spaces just inside a parenthesis within a `[[ ]]` test.

    Args:
        source: The file being judged.

    Yields:
        The offsets, read from the tokens.
    """
    text = source.text
    for tokens in source.outline.token_rows():
        inside = False
        for left, right in pairs(tokens):
            inside = _inside_test(left, inside=inside)
            if inside and _space_by_parenthesis(text, left, right):
                yield left[2]


def _inside_test(left: tuple[str, int, int, str], *, inside: bool) -> bool:
    """Whether the tokens after this one are inside a `[[ ]]` test.

    Args:
        left: The first token.
        inside: Whether the tokens before it were inside.

    Returns:
        True if they are.
    """
    if left[0] == "word" and left[_TEXT] == _TEST_OPEN:
        return True
    if left[0] == "word" and left[_TEXT] == "]]":
        return False
    return inside


def _space_by_parenthesis(
    text: str,
    left: tuple[str, int, int, str],
    right: tuple[str, int, int, str],
) -> bool:
    """Whether a gap sits just inside a `(` or just before a `)`.

    Args:
        text: The text.
        left: The first token.
        right: The second token.

    Returns:
        True for such a gap on one line.
    """
    gap = text[left[2] : right[1]]
    if _NEWLINE in gap:
        return False
    return bool(gap) and (
        (left[0] == _OP and left[_TEXT] == _OPEN)
        or (right[0] == _OP and right[_TEXT] == _CLOSE and right[1] > left[2])
    )


def _is_operator(token: tuple[str, int, int, str]) -> bool:
    return token[0] == _OP and (
        token[_TEXT] in LIST_OPERATORS
        or _operator(token[_TEXT]) in SPACED_REDIRECTS | TIGHT_REDIRECTS
    )


class Wsp003(_Gaps):
    """No run of two or more spaces between tokens, bar indentation.

    No column alignment. Whitespace next to an operator, a bracket or a
    comment belongs to the rule for that (WSP-004 to WSP-006).
    """

    rule_id = "BSH-WSP-003"

    def faults(self, source: SourceFile) -> Iterator[tuple[int, str]]:
        """Report padding and spaces inside grouping parentheses.

        Padding between words (more than one space) comes first, then
        spaces just inside the grouping parentheses of a test or
        arithmetic, then the C-style `for` header faults that belong to
        this rule.

        Args:
            source: The file being judged.

        Yields:
            The offset and detail of each fault.
        """
        yield from self._padding(source)
        yield from self._grouping_parentheses(source)
        yield from (
            (offset, detail)
            for rule, offset, detail in header_faults(source)
            if rule == "WSP-003"
        )

    def _padding(self, source):
        for left, right, gap in _neighbours(source):
            if gap not in ("", _SPACE) and not _belongs_elsewhere(left, right):
                yield _fault_offset(
                    left[2], gap, _SPACE
                ), "use a single space between words; do not pad or align"

    GROUPING_DETAIL = "no space just inside a grouping parenthesis"

    def _grouping_parentheses(self, source):
        """Spaces inside parentheses that group a test or sum.

        As in `[[ ( a == b ) ]]` or `(( ( a + b ) * c ))`. They are
        reported as WSP-003.

        Args:
            source: The file being judged.

        Yields:
            The offset and detail of each.
        """
        yield from (
            (offset, self.GROUPING_DETAIL)
            for offset in _spaces_in_tests(source)
        )
        for start, inner, parts in _arithmetic_regions(source):
            masked = _mask_expansions(start, inner, parts)
            for match in _AFTER_OPEN.finditer(masked):
                yield start + match.start(1), self.GROUPING_DETAIL
            for match in _BEFORE_CLOSE.finditer(masked):
                yield start + match.start(1), self.GROUPING_DETAIL
