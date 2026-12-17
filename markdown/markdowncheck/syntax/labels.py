# python-kind: library
"""Link labels, and how a label is matched (Markdown decision 009).

Two labels match when they are the same after each run of spaces, tabs
and line endings is made one space, those at the ends are taken away and
the letters A to Z are folded to a to z. Every other character is
compared as written.
"""

__all__ = ["closing", "key"]

import re

from markdowncheck.syntax import ascii as chars
from markdowncheck.syntax import scan

# CommonMark 0.31.2: at most this many characters between the brackets.
_LIMIT = 999

_STEP = re.compile(r"\\.|[^\\\[\]]++", re.ASCII | re.DOTALL)
_SPACES = re.compile(r"[ \t\n]++", re.ASCII)


def closing(text: str, at: int) -> int | None:
    """Find the `]` of a pair of brackets that could hold a label.

    Args:
        text: The text to read.
        at: Where the `[` would stand.

    Returns:
        The index of the `]`, or None when no `[` stands here or the
        next bracket that is not escaped is no `]`. What is between the
        two may still be too long or too empty for a label.
    """
    if not text.startswith("[", at):
        return None
    close = scan.run_end(_STEP, text, at + 1)
    return close if text.startswith("]", close) else None


def key(text: str, start: int, end: int) -> str | None:
    """Give what a label is matched by.

    Args:
        text: The text that holds the label.
        start: The index of the label's first character, after its `[`.
        end: The index of the label's `]`.

    Returns:
        The label, collapsed, trimmed and folded. None when it is longer
        than a label may be, or holds only spaces, tabs and line
        endings.
    """
    if end - start > _LIMIT:
        return None
    collapsed = _SPACES.sub(" ", text[start:end]).strip(" ")
    return chars.fold(collapsed) if collapsed else None
