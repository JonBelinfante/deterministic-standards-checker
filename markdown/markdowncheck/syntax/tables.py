# python-kind: library
"""Tables, as the GitHub Flavored Markdown spec reads them.

CommonMark has no tables, so the parser reads a table as a paragraph of
pipes (Markdown decision 013). This module finds the table inside such
a paragraph, from the lines of the paragraph alone (Markdown decision
018). A table is a header row followed by a delimiter row, with the
same number of cells. Every later line of the paragraph is a data row:
the spec ends a table at a blank line or at another block, and the
parser has ended the paragraph at both.
"""

__all__ = ["cell_count", "find", "raw_cells"]

from collections.abc import Sequence

from markdowncheck.syntax import tree

PIPE = "|"
BACKSLASH = "\\"
BLANKS = " \t"
HYPHEN = "-"
COLON = ":"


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
            parts.append("".join(current))
            current = []
        else:
            current.append(character)
        escaped = character == BACKSLASH and not escaped
    parts.append("".join(current))
    return parts


def raw_cells(text: str) -> tuple[list[str], bool, bool]:
    """Split a row into its cells, as written.

    A pipe splits cells unless a backslash escapes it. One pipe at the
    start and one at the end are optional and make no cell.

    Args:
        text: The row, as written.

    Returns:
        The cells with the spaces and tabs around each kept, whether the
        row starts with a pipe, and whether it ends with one.
    """
    row = text.rstrip(BLANKS)
    cells = _split(row)
    leading = row.startswith(PIPE)
    trailing = row.endswith(PIPE) and len(cells) > 1 and not cells[-1]
    start = 1 if leading else 0
    return cells[start : len(cells) - int(trailing)], leading, trailing


def _cells(text: str) -> list[str]:
    found = raw_cells(text.strip(BLANKS))
    return [cell.strip(BLANKS) for cell in found[0]]


def cell_count(text: str) -> int:
    """Count the cells of a row.

    Args:
        text: The row, as written.

    Returns:
        The number of cells.
    """
    return len(_cells(text))


def _is_delimiter_cell(cell: str) -> bool:
    inner = cell.removeprefix(COLON).removesuffix(COLON)
    return bool(inner) and not inner.strip(HYPHEN)


def _is_delimiter_row(cells: Sequence[str]) -> bool:
    return bool(cells) and all(_is_delimiter_cell(cell) for cell in cells)


def find(lines: Sequence[tree.Line]) -> int | None:
    """Find the header row of the table in a paragraph.

    Args:
        lines: The lines of a paragraph.

    Returns:
        The index of the header row, or None when the paragraph holds no
        table. The table runs from that line to the end of the
        paragraph.
    """
    for index in range(len(lines) - 1):
        header, delimiter = lines[index].text, lines[index + 1].text
        if PIPE not in header and PIPE not in delimiter:
            continue
        cells = _cells(delimiter)
        if _is_delimiter_row(cells) and len(_cells(header)) == len(cells):
            return index
    return None
