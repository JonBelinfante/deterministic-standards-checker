# python-kind: library
"""Which rule names a line whose spacing differs from the print."""

from __future__ import annotations

__all__ = [
    "DETAILS",
    "FUNCTION_HEAD",
    "OPERATOR_PREFIXES",
    "first_difference",
    "inner_rule",
]

import re

_SPACE = " "
_SEMICOLON = ";"
_CLOSE = ")"
_WSP_003 = "WSP-003"
_WSP_005 = "WSP-005"
_WSP_006 = "WSP-006"
_FMT_008 = "FMT-008"
_ARRAY = "=("
OPERATOR_PREFIXES = (
    "<<<",
    "<<-",
    "<<",
    ">>",
    "&&",
    "||",
    "|&",
    "|",
    ">",
    "<",
    "&",
)


FUNCTION_HEAD = re.compile(r"^[A-Za-z_][A-Za-z0-9_:.-]*\(\) \{")


# Where a reading of a `case` pattern may stand: before it, in a word,
# in the spaces after a word, or after a `|` that separates two words.
_START = "start"
_WORD = "word"
_AFTER_WORD = "after word"
_AFTER_BAR = "after bar"
_ENDINGS = frozenset({_WORD, _AFTER_WORD})


def _read_character(states: set[str], char: str) -> set[str]:
    """Take one character of a `case` pattern, before its `)`.

    A word is any run of characters other than white space and brackets,
    so a `|` may be part of a word or separate two; both readings are
    kept.

    Args:
        states: Where the reading may stand.
        char: The next character.

    Returns:
        Where it may stand after it; nowhere if this is no pattern.
    """
    if char == " ":
        spaced = {_AFTER_WORD} if states & _ENDINGS else set()
        return spaced | (states & {_AFTER_BAR})
    if char == "(" or char.isspace():
        return set()
    after = {_WORD} if states & {_START, _WORD, _AFTER_BAR} else set()
    if char == "|" and states & _ENDINGS:
        after.add(_AFTER_BAR)
    return after


def _case_pattern_length(text: str) -> int | None:
    """Measure the `case` pattern that starts a line.

    That is words separated by `|`, with spaces allowed around each `|`
    and before the `)`. It takes time in proportion to the length.

    Args:
        text: The line.

    Returns:
        The length up to and including the `)`, or None.
    """
    states = {_START}
    for index, char in enumerate(text):
        if char == ")":
            return index + 1 if states & _ENDINGS else None
        states = _read_character(states, char)
        if not states:
            break
    return None


def first_difference(first: str, second: str) -> int:
    """Find where two texts first differ.

    Args:
        first: One text.
        second: The other text.

    Returns:
        The index, or the length of the shorter text.
    """
    length = min(len(first), len(second))
    return next(
        (index for index in range(length) if first[index] != second[index]),
        length,
    )


class _Gap:
    """A line whose spacing differs from its printed form.

    Attributes:
        orig: The line as written.
        printed: The line as printed.
        at: The index of the first difference.
        left: The printed text before it.
        right: The printed text after it.
        orig_rest: The written text from it.
    """

    def __init__(self, orig: str, printed: str) -> None:
        self.orig, self.printed = orig, printed
        self.at = first_difference(orig, printed)
        self.left = printed[: min(self.at, len(printed))].rstrip(_SPACE)
        self.right = printed[min(self.at, len(printed)) :].lstrip(_SPACE)
        self.orig_rest = orig[min(self.at, len(orig)) :]


def _line_continuation(gap: _Gap) -> bool:
    """Say whether the gap is before a continuation backslash.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.orig_rest.lstrip(_SPACE) == "\\" and gap.right == "\\"


def _before_comment(gap: _Gap) -> bool:
    """Say whether the gap is before a comment.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.right.startswith("#") and gap.left != ""


def _inside_array_literal(gap: _Gap) -> bool:
    """Say whether the gap is inside an array literal.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return _ARRAY in gap.printed and gap.at >= gap.printed.index(_ARRAY) + 1


def _inside_brackets(gap: _Gap) -> bool:
    """Say whether the gap is just inside `[[` or `((`.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.left.endswith(("[[", "((")) or gap.right.startswith(
        ("]]", "))")
    )


def _inside_substitution(gap: _Gap) -> bool:
    """Say whether the gap is just inside `$(`.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.left.endswith("$(") or (
        gap.right.startswith(_CLOSE)
        and gap.left.count("$(") > gap.left.count(_CLOSE)
    )


def _in_case_pattern(gap: _Gap) -> bool:
    """Say whether the gap is in a `case` pattern.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    length = _case_pattern_length(gap.printed)
    return length is not None and gap.at <= length


def _around_assignment(gap: _Gap) -> bool:
    """Say whether the gap is after an assignment sign.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.left.endswith(("=", "+=")) and not gap.right.startswith("=")


def _around_operator(gap: _Gap) -> bool:
    """Say whether the gap is next to a shell operator.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.left.endswith(OPERATOR_PREFIXES) or gap.right.startswith(
        OPERATOR_PREFIXES
    )


def _extra_space(gap: _Gap) -> bool:
    """Say whether the written line has a space too many.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it has.
    """
    return (
        "  " in gap.orig_rest
        and gap.at < len(gap.orig)
        and gap.orig[gap.at] == _SPACE
        and (gap.at >= len(gap.printed) or gap.printed[gap.at] != _SPACE)
    )


# The first test that holds names the rule, in this order (the first
# fault in a header is the only one reported).
_RULE_TESTS = (
    ("WSP-007", _line_continuation),
    ("WSP-004", _before_comment),
    ("FMT-007", _inside_array_literal),
    (_WSP_005, lambda gap: bool(FUNCTION_HEAD.match(gap.printed))),
    (_WSP_005, _inside_brackets),
    (_WSP_005, _inside_substitution),
    (_FMT_008, lambda gap: gap.right.startswith(_SEMICOLON)),
    (_FMT_008, _in_case_pattern),
    (_WSP_006, _around_assignment),
    (_WSP_006, _around_operator),
    (_WSP_003, _extra_space),
    (_FMT_008, lambda gap: len(gap.orig) < len(gap.printed)),
)


def inner_rule(orig: str, printed: str) -> tuple[str, int]:
    """Name the rule for a line whose spacing differs.

    Args:
        orig: The line as written.
        printed: The line as printed.

    Returns:
        (rule, 0-based index of the first difference).
    """
    gap = _Gap(orig, printed)
    for rule, applies in _RULE_TESTS:
        if applies(gap):
            return rule, gap.at
    return _WSP_003, gap.at


DETAILS = {
    _WSP_003: "use a single space between words; do not pad or align",
    _WSP_005: "wrong spacing inside brackets",
    _WSP_006: "one space either side of this operator",
    _FMT_008: "put one space after `;` and either side of an operator",
    "WSP-004": "an inline comment has one space before `#`",
    "FMT-007": "wrong spacing in an array",
    "WSP-007": "a continuation backslash needs exactly one space before it",
}
