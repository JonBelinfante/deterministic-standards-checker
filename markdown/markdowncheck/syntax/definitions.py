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

from markdowncheck.syntax import scan, tree

# CommonMark 0.31.2: at most this many characters between the brackets.
LABEL_LIMIT = 999

_LABEL_END = "]:"
_LABEL_STEP = re.compile(r"\\.|[^\\\[\]]++", re.ASCII | re.DOTALL)
# Spaces and tabs, with up to one line ending among them.
_GAP = re.compile(r"[ \t]*+(?:\n[ \t]*+)?+", re.ASCII)
_LINE_END = re.compile(r"[ \t]*+\n", re.ASCII)
_ANGLED_STEP = re.compile(r"\\[^\n]|[^<>\n\\]++", re.ASCII)
_BARE_STEP = re.compile(
    r"""
      \\ [!-/:-@\[-`{-~]        # an escaped punctuation character
    | [^\x00-\x20\x7f()\\]++    # a run of plain characters
    | [()\\]                    # a parenthesis, or a lone backslash
    """,
    re.ASCII | re.VERBOSE,
)
_OPEN = "("
_CLOSE = ")"
# What closes a title, and one step of its inside, by what opens it.
_TITLES = {
    '"': ('"', re.compile(r'\\.|[^"\\]++', re.ASCII | re.DOTALL)),
    "'": ("'", re.compile(r"\\.|[^'\\]++", re.ASCII | re.DOTALL)),
    _OPEN: (_CLOSE, re.compile(r"\\.|[^()\\]++", re.ASCII | re.DOTALL)),
}
_DEPTH = {_OPEN: 1, _CLOSE: -1}


def _label(text: str, at: int) -> tuple[str, int] | None:
    """Read a label and the colon after it.

    Args:
        text: The text of the paragraph.
        at: The start of a line.

    Returns:
        The label as written and the index after the colon, or None.
    """
    if not text.startswith("[", at):
        return None
    close = scan.run_end(_LABEL_STEP, text, at + 1)
    label = text[at + 1 : close]
    if not text.startswith(_LABEL_END, close) or len(label) > LABEL_LIMIT:
        return None
    if not label.strip(" \t\n"):
        return None
    return label, close + len(_LABEL_END)


def _bare_end(text: str, at: int) -> int | None:
    """Find the end of a destination without angle brackets.

    Args:
        text: The text of the paragraph.
        at: Where the destination would start.

    Returns:
        The index after it, or None when it is empty or its parentheses
        do not balance.
    """
    depth, end = 0, at
    while step := _BARE_STEP.match(text, end):
        if depth == 0 and step[0] == _CLOSE:
            break
        depth += _DEPTH.get(step[0], 0)
        end = step.end()
    return end if end > at and depth == 0 else None


def _destination_end(text: str, at: int) -> int | None:
    if not text.startswith("<", at):
        return _bare_end(text, at)
    close = scan.run_end(_ANGLED_STEP, text, at + 1)
    return close + 1 if text.startswith(">", close) else None


def _title_end(text: str, at: int) -> int | None:
    """Find the end of a title.

    Args:
        text: The text of the paragraph.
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


def _titled_end(text: str, at: int) -> re.Match[str] | None:
    """Find the end of a definition that has a title.

    Args:
        text: The text of the paragraph.
        at: The index after the destination.

    Returns:
        The end of the title's line, or None when no title follows or
        something follows the title.
    """
    start = _GAP.match(text, at).end()
    end = _title_end(text, start)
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
    end = _destination_end(text, _GAP.match(text, colon).end())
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
