# python-kind: library
"""The layout rules (LAY) about the length of a line and what it holds.

They judge the length of code, comment and docstring lines, the
characters that change how text reads, and the characters that look like
another one.
"""

__all__ = [
    "CommentAndDocstringLength",
    "ConfusableCharacters",
    "LineLength",
    "RULES",
    "TextDirection",
]

import unicodedata

from pythoncheck import literals, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

STRING_KINDS = ("STRING", "FSTRING_MIDDLE")


class LineLength(base.Rule):
    """LAY-005: no line is longer than 79 characters."""

    rule_id = "PYT-LAY-005"

    def check_source(self, source: Source) -> base.Outcome:
        """Report each line over the limit.

        A line that holds only a URL, or only a string with no white
        space, is not reported.

        Args:
            source: The file being judged.

        Returns:
            The outcome, with a finding for each character.
        """
        if not source.parsed.decoded.valid:
            return base.Outcome()
        limit = standard.THRESHOLDS["code line"]
        found = tuple(
            base.Finding(
                number, limit + 1, f"the line is longer than {limit} "
                "characters")
            for number, line in enumerate(source.lines, 1)
            if len(line) > limit and not literals.is_unbreakable(line)
        )
        return base.Outcome(True, found)


def comment_only_lines(source: Source) -> set[object]:
    """Give the numbers of the lines that hold only a comment.

    Args:
        source: The file being judged.

    Returns:
        The numbers of the lines that hold only a comment.
    """
    split = source.parsed.tokens
    if split is None:
        return set()
    return {
        token.start[0]
        for token in split.tokens
        if token.kind == "COMMENT"
        and not source.lines[token.start[0] - 1][:token.start[1]].strip()
    }


def docstring_lines(source: Source) -> set[object]:
    """Give the numbers of the lines that a docstring covers.

    Args:
        source: The file being judged.

    Returns:
        The numbers of the lines that a docstring covers.
    """
    module = source.parsed.module
    if module is None:
        return set()
    found: set[object] = set()
    for node in literals.docstrings(module):
        found.update(range(node.lineno, node.end_lineno + 1))
    return found


class CommentAndDocstringLength(base.Rule):
    """LAY-006: comment and docstring lines have at most 72 wide."""

    rule_id = "PYT-LAY-006"

    def check_source(self, source: Source) -> base.Outcome:
        """Report each comment line and docstring line over the limit.

        A line that holds only a URL is not reported.

        Args:
            source: The file being judged.

        Returns:
            The outcome, with a finding for each character.
        """
        if not source.parsed.decoded.valid:
            return base.Outcome()
        limit = standard.THRESHOLDS["comment line"]
        judged = comment_only_lines(source) | docstring_lines(source)
        found = tuple(
            base.Finding(
                number, limit + 1, f"the comment or docstring line is "
                f"longer than {limit} characters")
            for number in sorted(judged)
            if len(source.lines[number - 1]) > limit
            and not literals.is_unbreakable(source.lines[number - 1])
        )
        return base.Outcome(True, found)


def control_characters(source: Source) -> list[tuple[int, int]]:
    """Find the control characters written inside string literals.

    A tab and a newline are not counted.

    Args:
        source: The file being judged.

    Returns:
        The line and column of each one, counted from 1.
    """
    split = source.parsed.tokens
    found = []
    for token in split.tokens if split is not None else ():
        if token.kind not in STRING_KINDS:
            continue
        line, column = token.start[0], token.start[1] + 1
        for char in token.text:
            if char == "\n":
                line, column = line + 1, 1
                continue
            if char != "\t" and unicodedata.category(char) == "Cc":
                found.append((line, column))
            column += 1
    return found


class TextDirection(base.Rule):
    """LAY-007: no bidirectional control character."""

    rule_id = "PYT-LAY-007"

    def check_source(self, source: Source) -> base.Outcome:
        """Report direction characters and control characters.

        Args:
            source: The file being judged.

        Returns:
            The outcome, with a finding for each character.
        """
        if not source.parsed.decoded.valid:
            return base.Outcome()
        found = bidi_findings(source)
        found += [
            base.Finding(line, column, "a control character inside a string")
            for line, column in control_characters(source)
        ]
        found.sort(key=lambda item: (item.line, item.column))
        return base.Outcome(True, tuple(found))


def bidi_findings(source: Source) -> list[base.Finding]:
    """Find the characters that change the direction of text.

    Args:
        source: The file being judged.

    Returns:
        A finding for each such character.
    """
    found: list[base.Finding] = []
    for number, line in enumerate(source.lines, 1):
        found.extend(
            base.Finding(
                number, column, "a character that changes the direction "
                "of text")
            for column, char in enumerate(line, 1)
            if char in standard.BIDI_CONTROLS
        )
    return found


class ConfusableCharacters(base.Rule):
    """LAY-008: no character that looks like an ASCII one."""

    rule_id = "PYT-LAY-008"

    def check_source(self, source: Source) -> base.Outcome:
        """Report the first confusable character of each line.

        Args:
            source: The file being judged.

        Returns:
            The outcome, with a finding for each character.
        """
        if not source.parsed.decoded.valid:
            return base.Outcome()
        found = []
        for number, line in enumerate(source.lines, 1):
            column = next(
                (i for i, char in enumerate(line, 1)
                 if char in standard.CONFUSABLES), 0)
            if column:
                found.append(base.Finding(
                    number, column, "a character that looks like an ASCII "
                    "character"))
        return base.Outcome(True, tuple(found))


RULES = (
    LineLength,
    CommentAndDocstringLength,
    TextDirection,
    ConfusableCharacters,
)
