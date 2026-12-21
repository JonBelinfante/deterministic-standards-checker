# python-kind: library
"""Fixes that write the cells of a table row in one column style.

BODY-006 names the style in its finding. The fixer writes the row in
the compact or the tight style and leaves the aligned style to a person,
because aligning one row means changing every row of the table.
"""

from __future__ import annotations

__all__ = [
    "COMPACT_DETAIL",
    "TIGHT_DETAIL",
    "fix_compact",
    "fix_tight",
]

BLANK = " \t"
EMPTY = ""
SPACE = " "
PIPE = "|"
BACKSLASH = "\\"
COMPACT_DETAIL = "the table row does not follow the compact style"
TIGHT_DETAIL = "the table row does not follow the tight style"


def _split(row: str) -> list[str]:
    """Split a row at the pipes that no backslash escapes.

    Args:
        row: The row, with no blanks at its end.

    Returns:
        The parts between the pipes, the empty ones included.
    """
    parts: list[str] = []
    current: list[str] = []
    escaped = False
    for character in row:
        if character == PIPE and not escaped:
            parts.append(EMPTY.join(current))
            current = []
        else:
            current.append(character)
        escaped = character == BACKSLASH and not escaped
    parts.append(EMPTY.join(current))
    return parts


def _padded(
    cell: str, *, compact: bool, free_left: bool, free_right: bool
) -> str:
    text = cell.strip(BLANK)
    if not compact:
        return text
    if not text:
        return EMPTY if free_left or free_right else SPACE
    return (EMPTY if free_left else SPACE) + text + (
        EMPTY if free_right else SPACE
    )


def _write(row: str, *, compact: bool) -> str:
    """Write the cells of a row in a style.

    Args:
        row: The row, with no blanks at its end.
        compact: True for the compact style, False for the tight one.

    Returns:
        The row, with its pipes at the edges kept as they were.
    """
    parts = _split(row)
    leading = row.startswith(PIPE)
    trailing = row.endswith(PIPE) and len(parts) > 1 and not parts[-1]
    cells = parts[int(leading):len(parts) - int(trailing)]
    last = len(cells) - 1
    done = PIPE.join(
        _padded(
            cell,
            compact=compact,
            free_left=at == 0 and not leading,
            free_right=at == last and not trailing,
        )
        for at, cell in enumerate(cells)
    )
    return (PIPE if leading else EMPTY) + done + (
        PIPE if trailing else EMPTY
    )


def _fix_row(
    lines: list[str], line: int, column: int, *, compact: bool
) -> int:
    text = lines[line - 1]
    prefix, row = text[:column - 1], text[column - 1:].rstrip(BLANK)
    fixed = prefix + _write(row, compact=compact)
    changed = fixed != text.rstrip(BLANK)
    lines[line - 1] = fixed if changed else text
    return int(changed)


def fix_compact(lines: list[str], line: int, column: int) -> int:
    """Write a table row with one space around each cell.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the row, from 1.
        column: The column of the row, from 1.

    Returns:
        1 when the line was changed, otherwise 0.
    """
    return _fix_row(lines, line, column, compact=True)


def fix_tight(lines: list[str], line: int, column: int) -> int:
    """Write a table row with no space around its cells.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the row, from 1.
        column: The column of the row, from 1.

    Returns:
        1 when the line was changed, otherwise 0.
    """
    return _fix_row(lines, line, column, compact=False)
