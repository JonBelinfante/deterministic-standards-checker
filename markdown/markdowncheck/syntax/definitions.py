# python-kind: library
"""Link reference definitions, read from the front of a paragraph.

A definition is a label and a colon, a destination and an optional
title, and it ends at the end of a line. It cannot interrupt a
paragraph, so definitions are found only at the start of one, one after
another.
"""

__all__ = ["take"]

from collections.abc import Sequence
import re

from markdowncheck.syntax import labels, link_targets, tree

_LABEL_END = "]:"
_LINE_END = re.compile(r"[ \t]*+\n", re.ASCII)


def _label(text: str, at: int) -> tuple[str, int] | None:
    """Read a label and the colon after it.

    Args:
        text: The text of the paragraph.
        at: The start of a line.

    Returns:
        The label as written and the index after the colon, or None.
    """
    close = labels.closing(text, at)
    if close is None or not text.startswith(_LABEL_END, close):
        return None
    if labels.key(text, at + 1, close) is None:
        return None
    return text[at + 1 : close], close + len(_LABEL_END)


def _titled_end(text: str, at: int) -> re.Match[str] | None:
    """Find the end of a definition that has a title.

    Args:
        text: The text of the paragraph.
        at: The index after the destination.

    Returns:
        The end of the title's line, or None when no title follows or
        something follows the title.
    """
    start = link_targets.gap_end(text, at)
    end = link_targets.title_end(text, start)
    if start == at or end is None:
        return None
    return _LINE_END.match(text, end)


def _one(text: str, at: int) -> tuple[str, int] | None:
    """Read one definition.

    A definition whose title does not close properly still stands
    without it, if its destination ends a line.

    Args:
        text: The text of the paragraph, each line with its LF.
        at: The start of a line.

    Returns:
        The label as written and the index of the line after the
        definition, or None when no definition starts here.
    """
    read = _label(text, at)
    if read is None:
        return None
    label, colon = read
    end = link_targets.destination_end(
        text, link_targets.gap_end(text, colon)
    )
    if end is None:
        return None
    close = _titled_end(text, end) or _LINE_END.match(text, end)
    return (label, close.end()) if close else None


def take(lines: Sequence[tree.Line]) -> tuple[list[tree.LinkDefinition], int]:
    """Read the definitions at the start of a paragraph.

    Args:
        lines: The lines of the paragraph, each without its indentation.

    Returns:
        The definitions, each at its `[`, and how many of the lines they
        fill.
    """
    found: list[tree.LinkDefinition] = []
    if not lines or not lines[0].text.startswith("["):
        return found, 0
    text = "".join(f"{line.text}\n" for line in lines)
    at = used = 0
    while one := _one(text, at):
        label, end = one
        first = lines[used]
        found.append(tree.LinkDefinition(first.line, first.column, label))
        used += text.count("\n", at, end)
        at = end
    return found, used
