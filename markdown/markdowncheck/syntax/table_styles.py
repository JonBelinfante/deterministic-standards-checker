# python-kind: library
"""The column styles of a table (Markdown decision 019).

A table is written in one of three styles, as markdownlint MD060 names
them, and every row of it, the delimiter row included, follows that
style:

- `compact`: one space between each pipe and the text of a cell, or one
  space in all for a cell with no text.
- `tight`: no space between a pipe and the text of a cell.
- `aligned`: the pipes stand in the same columns on every row, where a
  wide character counts for two columns.

A table that fits none of them is judged by the style that fewer of its
rows break, and a tie goes to the first of `compact`, `tight` and
`aligned`.
"""

__all__ = ["COMPACT", "closest"]

from collections.abc import Sequence

from markdowncheck.syntax import tables

COMPACT = "compact"
TIGHT = "tight"
ALIGNED = "aligned"
STYLES = (COMPACT, TIGHT, ALIGNED)
BLANKS = " \t"
PIPE = "|"
BACKSLASH = "\\"
WIDE_COLUMNS = 2
NARROW_COLUMNS = 1

# The characters that take two columns: the East Asian wide and
# fullwidth blocks, and the emoji that are shown wide. The list is the
# standard's own, not the interpreter's, so every interpreter agrees.
WIDE = (
    (0x1100, 0x115F), (0x231A, 0x231B), (0x23E9, 0x23EC), (0x23F0, 0x23F0),
    (0x23F3, 0x23F3), (0x25FD, 0x25FE), (0x2614, 0x2615), (0x2648, 0x2653),
    (0x267F, 0x267F), (0x2693, 0x2693), (0x26A1, 0x26A1), (0x26AA, 0x26AB),
    (0x26BD, 0x26BE), (0x26C4, 0x26C5), (0x26CE, 0x26CE), (0x26D4, 0x26D4),
    (0x26EA, 0x26EA), (0x26F2, 0x26F3), (0x26F5, 0x26F5), (0x26FA, 0x26FA),
    (0x26FD, 0x26FD), (0x2705, 0x2705), (0x270A, 0x270B), (0x2728, 0x2728),
    (0x274C, 0x274C), (0x274E, 0x274E), (0x2753, 0x2755), (0x2757, 0x2757),
    (0x2795, 0x2797), (0x27B0, 0x27B0), (0x27BF, 0x27BF), (0x2B1B, 0x2B1C),
    (0x2B50, 0x2B50), (0x2B55, 0x2B55), (0x2E80, 0x303E), (0x3041, 0x33FF),
    (0x3400, 0x4DBF), (0x4E00, 0xA4CF), (0xA960, 0xA97F), (0xAC00, 0xD7A3),
    (0xF900, 0xFAFF), (0xFE10, 0xFE19), (0xFE30, 0xFE6F), (0xFF00, 0xFF60),
    (0xFFE0, 0xFFE6), (0x1F300, 0x1F64F), (0x1F680, 0x1F6FF),
    (0x1F900, 0x1F9FF), (0x1FA70, 0x1FAFF), (0x20000, 0x3FFFD),
)


def _columns(character: str) -> int:
    code = ord(character)
    wide = any(first <= code <= last for first, last in WIDE)
    return WIDE_COLUMNS if wide else NARROW_COLUMNS


def _cell_fits(
    cell: str, style: str, *, free_left: bool, free_right: bool
) -> bool:
    """Say whether one cell has the padding of a style.

    Args:
        cell: The cell, with the spaces and tabs around it.
        style: `compact` or `tight`.
        free_left: True for a first cell with no pipe before it.
        free_right: True for a last cell with no pipe after it.

    Returns:
        True when the padding fits.
    """
    text = cell.strip(BLANKS)
    left = len(cell) - len(cell.lstrip(BLANKS))
    right = len(cell) - len(cell.rstrip(BLANKS))
    want = int(style == COMPACT)
    if not text:
        return free_left or free_right or len(cell) == want
    return (free_left or left == want) and (free_right or right == want)


def _padded_row_fits(row: str, style: str) -> bool:
    cells, leading, trailing = tables.raw_cells(row)
    last = len(cells) - 1
    return all(
        _cell_fits(
            cell,
            style,
            free_left=at == 0 and not leading,
            free_right=at == last and not trailing,
        )
        for at, cell in enumerate(cells)
    )


def _pipe_columns(row: str) -> list[int]:
    """Find the columns of the pipes that split cells.

    Args:
        row: The row, as written.

    Returns:
        The column of each such pipe, counted from 0.
    """
    found: list[int] = []
    column = 0
    escaped = False
    for character in row.rstrip(BLANKS):
        if character == PIPE and not escaped:
            found.append(column)
        column += _columns(character)
        escaped = character == BACKSLASH and not escaped
    return found


def _misfits(rows: Sequence[str], style: str) -> list[int]:
    if style == ALIGNED:
        wanted = _pipe_columns(rows[0])
        return [
            at for at, row in enumerate(rows) if _pipe_columns(row) != wanted
        ]
    return [
        at
        for at, row in enumerate(rows)
        if not _padded_row_fits(row, style)
    ]


def closest(rows: Sequence[str]) -> tuple[str, list[int]]:
    """Find the style that a table is closest to.

    Args:
        rows: The rows of the table, the header row first and the
            delimiter row second.

    Returns:
        The style, and the index of each row that breaks it. The list
        is empty when the table fits the style.
    """
    best = min(
        ((style, _misfits(rows, style)) for style in STYLES),
        key=lambda found: len(found[1]),
    )
    return best
