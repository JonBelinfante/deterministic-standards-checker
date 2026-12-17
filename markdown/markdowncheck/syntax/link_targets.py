# python-kind: library
"""Link destinations and titles, and the `(...)` of an inline link.

A link reference definition and an inline link write their destination
and their title in the same way, so both read them here.
"""

__all__ = ["destination_end", "gap_end", "inline_end", "title_end"]

import re

from markdowncheck.syntax import scan

# Spaces and tabs, with up to one line ending among them.
_GAP = re.compile(r"[ \t]*+(?:\n[ \t]*+)?+", re.ASCII)
_ANGLED_STEP = re.compile(r"\\[^\n]|[^<>\n\\]++", re.ASCII)
# The controls start at U+0001: CommonMark reads U+0000 as U+FFFD
# (section 2.3), which is no control.
_BARE_STEP = re.compile(
    r"""
      \\ [!-/:-@\[-`{-~]        # an escaped punctuation character
    | [^\x01-\x20\x7f()\\]++    # a run of plain characters
    | [()\\]                    # a parenthesis, or a lone backslash
    """,
    re.ASCII | re.VERBOSE,
)
_OPEN = "("
_CLOSE = ")"
# How deep parentheses may nest in a destination without angle brackets.
# CommonMark 0.31.2 allows a limit of three or more. Without one, every
# `](` of a paragraph can read to the paragraph's end.
_PARENTHESES = 32
# What closes a title, and one step of its inside, by what opens it.
_TITLES = {
    '"': ('"', re.compile(r'\\.|[^"\\]++', re.ASCII | re.DOTALL)),
    "'": ("'", re.compile(r"\\.|[^'\\]++", re.ASCII | re.DOTALL)),
    _OPEN: (_CLOSE, re.compile(r"\\.|[^()\\]++", re.ASCII | re.DOTALL)),
}
_DEPTH = {_OPEN: 1, _CLOSE: -1}


def gap_end(text: str, at: int) -> int:
    """Read over spaces and tabs, with up to one line ending among them.

    Args:
        text: The text to read.
        at: Where the white space would start.

    Returns:
        The index after it, or `at` when there is none.
    """
    return _GAP.match(text, at).end()


def _bare_end(text: str, at: int) -> int | None:
    """Find the end of a destination without angle brackets.

    Args:
        text: The text to read.
        at: Where the destination would start.

    Returns:
        The index after it, or None when it is empty, or its parentheses
        do not balance or nest too deeply.
    """
    depth, end = 0, at
    while depth <= _PARENTHESES and (step := _BARE_STEP.match(text, end)):
        if depth == 0 and step[0] == _CLOSE:
            break
        depth += _DEPTH.get(step[0], 0)
        end = step.end()
    return end if end > at and depth == 0 else None


def destination_end(text: str, at: int) -> int | None:
    """Find the end of a destination, with or without angle brackets.

    Args:
        text: The text to read.
        at: Where the destination would start.

    Returns:
        The index after it, or None when no destination is here. An
        empty destination is one only between angle brackets.
    """
    if not text.startswith("<", at):
        return _bare_end(text, at)
    close = scan.run_end(_ANGLED_STEP, text, at + 1)
    return close + 1 if text.startswith(">", close) else None


def title_end(text: str, at: int) -> int | None:
    """Find the end of a title.

    Args:
        text: The text to read.
        at: Where the title would start.

    Returns:
        The index after what closes it, or None when no title is here.
    """
    kind = _TITLES.get(text[at : at + 1])
    if kind is None:
        return None
    closer, step = kind
    close = scan.run_end(step, text, at + 1)
    return close + 1 if text.startswith(closer, close) else None


def _after_destination(text: str, at: int) -> int:
    """Read over the title of an inline link, if it has one.

    Args:
        text: The text to read.
        at: The index after the destination.

    Returns:
        The index at which the closing `)` must stand. A title counts
        only after white space.
    """
    start = gap_end(text, at)
    end = title_end(text, start) if start > at else None
    return start if end is None else gap_end(text, end)


def inline_end(text: str, at: int) -> int | None:
    """Find the end of the destination and title of an inline link.

    Args:
        text: The content of a paragraph or a heading.
        at: The index after the `]` of the link's text.

    Returns:
        The index after the closing `)`, or None when no `(`, an
        optional destination, an optional title and a `)` follow.
    """
    if not text.startswith(_OPEN, at):
        return None
    close = gap_end(text, at + 1)
    if not text.startswith(_CLOSE, close):
        end = destination_end(text, close)
        if end is None:
            return None
        close = _after_destination(text, end)
    return close + 1 if text.startswith(_CLOSE, close) else None
