# python-kind: library
"""Autolinks: a URI or an email address between `<` and `>`."""

__all__ = ["end"]

import re

# The controls start at U+0001: CommonMark reads U+0000 as U+FFFD
# (section 2.3), which is no control.
_URI = re.compile(
    r"""
    < [A-Za-z] [A-Za-z0-9+.-]{1,31}+ :   # a scheme of 2 to 32 characters
    [^\x01-\x20\x7f<>]*+ >               # no control, space, < or >
    """,
    re.ASCII | re.VERBOSE,
)
_EMAIL = re.compile(
    r"""
    < [A-Za-z0-9.!\#$%&'*+/=?^_`{|}~-]++
    @ (?P<domain> [A-Za-z0-9.-]++ ) >
    """,
    re.ASCII | re.VERBOSE,
)
# CommonMark 0.31.2: at most this many characters between two dots.
_PART_LIMIT = 63


def _part(part: str) -> bool:
    if not 0 < len(part) <= _PART_LIMIT:
        return False
    return not part.startswith("-") and not part.endswith("-")


def _email_end(text: str, at: int) -> int | None:
    found = _EMAIL.match(text, at)
    if found is None or not all(map(_part, found["domain"].split("."))):
        return None
    return found.end()


def end(text: str, at: int) -> int | None:
    """Find the end of an autolink.

    Args:
        text: The content of a paragraph or a heading.
        at: The index of a `<`.

    Returns:
        The index after the `>`, or None when no autolink starts here.
    """
    found = _URI.match(text, at)
    return found.end() if found else _email_end(text, at)
