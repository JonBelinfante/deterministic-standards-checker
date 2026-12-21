# python-kind: library
"""Front matter: the block of settings at the top of a file.

A file opens with front matter when its first line is exactly `---`,
its second line has text and is not `---`, and a later line is exactly
`---`. The lines from the first to that one are not Markdown (Markdown
decision 015): the parser reads them as blank lines, so that every
later line keeps its number. The byte rules still judge them, because
they read the lines of the file as written. An opening with no closing
line is no front matter, and is read as CommonMark reads it.
"""

__all__ = ["length", "mask"]

FENCE = "---"
FIRST_CONTENT_LINE = 1
LINES_NEEDED = 3
CLOSING_SEARCH_FROM = 2
NEWLINE = "\n"
BLANKS = " \t"


def _closing(lines: list[str]) -> int:
    """Find the line that closes front matter.

    Args:
        lines: The lines of the file, with no line endings.

    Returns:
        The number of the closing line counted from 0, or 0 when the
        file does not open with front matter.
    """
    if len(lines) < LINES_NEEDED or lines[0] != FENCE:
        return 0
    first = lines[FIRST_CONTENT_LINE]
    if not first.strip(BLANKS) or first == FENCE:
        return 0
    for number, line in enumerate(
        lines[CLOSING_SEARCH_FROM:], start=CLOSING_SEARCH_FROM
    ):
        if line == FENCE:
            return number
    return 0


def length(text: str) -> int:
    """Count the lines of front matter.

    Args:
        text: The text of the file, with LF line endings.

    Returns:
        The number of lines from the first to the closing `---`, or 0
        when the file does not open with front matter.
    """
    closing = _closing(text.split(NEWLINE))
    return closing + 1 if closing else 0


def mask(text: str) -> str:
    """Blank the lines of front matter, and keep the line count.

    Args:
        text: The text of the file, with LF line endings.

    Returns:
        The text with each line of front matter empty, or the text
        itself when the file does not open with front matter.
    """
    lines = text.split(NEWLINE)
    closing = _closing(lines)
    if not closing:
        return text
    blanks = NEWLINE * (closing + 1)
    return blanks + NEWLINE.join(lines[closing + 1 :])
