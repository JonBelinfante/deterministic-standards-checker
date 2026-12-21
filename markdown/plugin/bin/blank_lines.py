# python-kind: library
"""Fixes that write or delete blank lines, for `fix.py`.

FILE-005 deletes the extra blank lines of a run. BODY-005 writes the
blank line that a table lacks, above or below it.
"""

from __future__ import annotations

__all__ = [
    "TABLE_AFTER",
    "TABLE_BEFORE",
    "fix_blank_run",
    "fix_table_after",
    "fix_table_before",
]

BLANK = " \t"
TABLE_BEFORE = "the table has no blank line before it"
TABLE_AFTER = "the table has no blank line after it"


def fix_blank_run(lines: list[str], line: int, column: int) -> int:
    """Delete the blank lines that follow the first of a run.

    The finding sits at the second blank line of the run, so the line
    before it stays as the one blank line.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the finding, from 1.
        column: The column of the finding, from 1.

    Returns:
        1 when lines were deleted, otherwise 0.
    """
    end = line - 1
    while end < len(lines) and not lines[end].strip(BLANK):
        end += 1
    del lines[line - 1:end]
    return 1


def fix_table_before(lines: list[str], line: int, column: int) -> int:
    """Write a blank line above a table.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the header row, from 1.
        column: The column of the header row, from 1.

    Returns:
        1 when a line was added, otherwise 0. A table in a list item or
        a block quote starts after its marker, and is left alone.
    """
    lines[line - 1:line - 1] = [""] * (column == 1)
    return int(column == 1)


def fix_table_after(lines: list[str], line: int, column: int) -> int:
    """Write a blank line under a table.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the last row, from 1.
        column: The column of the last row, from 1.

    Returns:
        1 when a line was added, otherwise 0.
    """
    lines[line:line] = [""] * (column == 1)
    return int(column == 1)
