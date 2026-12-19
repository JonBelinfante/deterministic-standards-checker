# python-kind: library
"""HTML blocks, by the seven start and end conditions of CommonMark.

Tag names are matched in any case of the letters A to Z, folded with
`ascii.fold`.
"""

__all__ = ["OpenHtml", "opening"]

from dataclasses import dataclass
import re

from markdowncheck.syntax import ascii as chars
from markdowncheck.syntax import scan, tree
from markdowncheck.syntax.cursor import Cursor

# The tags whose content is not Markdown. They start condition 1, and
# an open tag of one of them never starts condition 7.
_LITERAL = frozenset({"pre", "script", "style", "textarea"})

# The tag names of condition 6.
_BLOCK_TAGS = frozenset(
    "address article aside base basefont blockquote body caption center "
    "col colgroup dd details dialog dir div dl dt fieldset figcaption "
    "figure footer form frame frameset h1 h2 h3 h4 h5 h6 head header hr "
    "html iframe legend li link main menu menuitem nav noframes ol "
    "optgroup option p param search section summary table tbody td tfoot "
    "th thead title tr track ul".split(" ")
)

# Enough characters for `</`, the longest tag name and what follows it.
_TAG_WINDOW = 16


@dataclass(frozen=True)
class _Condition:
    """One of the seven conditions under which an HTML block starts.

    Attributes:
        start: What the line must start with, after its indentation.
        end: What the last line of the block holds. None when the block
            ends before a blank line.
        names: The tag names that the group `name` of `start` may hold,
            folded to lower case. Empty when the condition is not about
            a tag name. Such a condition also folds the text it
            searches for its end.
    """

    start: re.Pattern[str]
    end: re.Pattern[str] | None
    names: frozenset[str] = frozenset()

    def opens(self, text: str, at: int) -> bool:
        if not self.names:
            return self.start.match(text, at) is not None
        tag = self.start.match(chars.fold(text[at : at + _TAG_WINDOW]))
        return tag is not None and tag["name"] in self.names

    def ends(self, text: str, at: int) -> bool:
        if self.end is None:
            return False
        searched = chars.fold(text) if self.names else text
        return self.end.search(searched, at) is not None


_CONDITIONS = (
    _Condition(
        re.compile(r"<(?P<name>[a-z]++)(?:[ \t>]|\Z)", re.ASCII),
        re.compile(r"</(?:pre|script|style|textarea)>", re.ASCII),
        _LITERAL,
    ),
    _Condition(re.compile(r"<!--", re.ASCII), re.compile(r"-->", re.ASCII)),
    _Condition(re.compile(r"<\?", re.ASCII), re.compile(r"\?>", re.ASCII)),
    _Condition(
        re.compile(r"<![A-Za-z]", re.ASCII), re.compile(r">", re.ASCII)
    ),
    _Condition(
        re.compile(r"<!\[CDATA\[", re.ASCII), re.compile(r"\]\]>", re.ASCII)
    ),
    _Condition(
        re.compile(
            r"""
            </? (?P<name>[a-z0-9]++)   # the tag name, opening or closing
            (?: [ \t] | /?> | \Z )     # and what may follow it
            """,
            re.ASCII | re.VERBOSE,
        ),
        None,
        _BLOCK_TAGS,
    ),
)

_TAG_NAME = re.compile(r"<(?P<name>[A-Za-z][A-Za-z0-9-]*+)", re.ASCII)
_ATTRIBUTE = re.compile(
    r"""
    [ \t]++ [A-Za-z_:] [A-Za-z0-9_.:-]*+   # the name, after white space
    (?:
        [ \t]*+ = [ \t]*+                  # the value, if there is one
        (?: [^ \t"'=<>`]++ | '[^']*+' | "[^"]*+" )
    )?+
    """,
    re.ASCII | re.VERBOSE,
)
_TAG_END = re.compile(r"[ \t]*+/?>[ \t]*+\Z", re.ASCII)
_CLOSING_TAG = re.compile(
    r"""
    </ [A-Za-z] [A-Za-z0-9-]*+     # the tag name
    [ \t]*+ > [ \t]*+ \Z           # and nothing after the tag
    """,
    re.ASCII | re.VERBOSE,
)
# Condition 7: one complete tag, alone on its line.
_ANY_TAG = _Condition(_CLOSING_TAG, None)


def _complete_tag(text: str, at: int) -> bool:
    tag = _TAG_NAME.match(text, at)
    if tag is None:
        return _ANY_TAG.opens(text, at)
    end = scan.run_end(_ATTRIBUTE, text, tag.end())
    if not _TAG_END.match(text, end):
        return False
    return chars.fold(tag["name"]) not in _LITERAL


def _condition(text: str, at: int, *, in_paragraph: bool) -> _Condition | None:
    """Find the condition under which a line starts an HTML block.

    Args:
        text: The whole line.
        at: The index of the line's first character after indentation.
        in_paragraph: True when a paragraph is open, which condition 7
            cannot interrupt.

    Returns:
        The first condition the line meets, or None.
    """
    if not text.startswith("<", at):
        return None
    for condition in _CONDITIONS:
        if condition.opens(text, at):
            return condition
    if in_paragraph or not _complete_tag(text, at):
        return None
    return _ANY_TAG


class OpenHtml:
    """An HTML block that is still taking lines.

    Attributes:
        done: True once a line has met the end condition. A block that
            never meets it runs to the end of its container.
    """

    def __init__(self, cursor: Cursor, condition: _Condition) -> None:
        """Open the block at its first line, which may also end it.

        Args:
            cursor: The first line of the block.
            condition: The condition that the line meets.
        """
        self._line = cursor.line
        self._column = cursor.indent()[1] + 1
        self._condition = condition
        self._lines: list[tree.Line] = []
        self.done = False
        self._take(cursor)

    def _take(self, cursor: Cursor) -> None:
        self._lines.append(cursor.remainder())
        self.done = self._condition.ends(cursor.text, cursor.offset)

    def feed(self, cursor: Cursor) -> bool:
        """Take the next line, unless it is a blank line that ends it.

        Args:
            cursor: The line, read as far as the block's container.

        Returns:
            True when the line was taken. False ends the block.
        """
        if self._condition.end is None and cursor.blank:
            return False
        self._take(cursor)
        return True

    def finish(self) -> tree.HtmlBlock:
        """Give the block as it stands.

        Returns:
            The HTML block, with the lines it has taken.
        """
        return tree.HtmlBlock(self._line, self._column, tuple(self._lines))


def opening(cursor: Cursor, *, in_paragraph: bool) -> OpenHtml | None:
    """Read the first line of an HTML block.

    Args:
        cursor: The line, read as far as the start of the block.
        in_paragraph: True when a paragraph is open.

    Returns:
        The open block, or None when the line starts none.
    """
    at = cursor.block_start()
    if at is None:
        return None
    condition = _condition(cursor.text, at, in_paragraph=in_paragraph)
    if condition is None:
        return None
    return OpenHtml(cursor, condition)
