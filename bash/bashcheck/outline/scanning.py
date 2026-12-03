# python-kind: library
"""Pure text scans that find where a bracketed construct ends. They read
text and return an offset; they record nothing and raise nothing."""
from __future__ import annotations

from typing import Optional


def _skip_quoted(s: str, j: int) -> Optional[int]:
    """If a backslash or quote starts at j, the offset after what it covers; otherwise None."""
    n = len(s)
    c = s[j]
    if c == "\\":
        return j + 2
    if c == "'":
        k = s.find("'", j + 1)
        return n if k < 0 else k + 1
    if c == '"':
        j += 1
        while j < n and s[j] != '"':
            j += 2 if s[j] == "\\" else 1
        return j + 1
    return None


def balanced_end(s: str, i: int) -> Optional[int]:
    """Offset just after the ')' matching the '(' at i (quotes respected), or None if there is none."""
    n = len(s)
    depth, j = 0, i
    while j < n:
        skipped = _skip_quoted(s, j)
        if skipped is not None:
            j = skipped
            continue
        c = s[j]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return None


def arith_end(s: str, open_i: int) -> Optional[int]:
    """For '((' at open_i: the offset after the closing '))' if this is arithmetic, else None."""
    n = len(s)
    depth, j = 2, open_i + 2
    while j < n:
        skipped = _skip_quoted(s, j)
        if skipped is not None:
            j = skipped
            continue
        c = s[j]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 1 and s.startswith(")", j + 1):
                return j + 2
            if depth == 0:
                return None
        j += 1
    return None
