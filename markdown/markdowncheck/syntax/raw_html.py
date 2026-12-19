# python-kind: library
"""Raw inline HTML, as section 6.6 of CommonMark 0.31.2 defines it.

One element is an open tag, a closing tag, a comment, a processing
instruction, a declaration or a CDATA section. White space inside a tag
may hold one line ending. Tag names are matched as written, in either
case, and no name is special.
"""

__all__ = ["RawHtml"]

import re

from markdowncheck.syntax import scan

_OPEN_NAME = re.compile(r"<[A-Za-z][A-Za-z0-9-]*+", re.ASCII)
_ATTRIBUTE = re.compile(
    r"""
    (?: [ \t]++ (?: \n [ \t]*+ )?+ | \n [ \t]*+ )   # white space
    [A-Za-z_:] [A-Za-z0-9_.:-]*+                    # the name
    (?:                                             # a value, if any
        [ \t]*+ (?: \n [ \t]*+ )?+ = [ \t]*+ (?: \n [ \t]*+ )?+
        (?: [^ \t\n"'=<>`]++ | '[^']*+' | "[^"]*+" )
    )?+
    """,
    re.ASCII | re.VERBOSE,
)
_OPEN_END = re.compile(r"[ \t]*+(?:\n[ \t]*+)?+/?+>", re.ASCII)
_CLOSING_TAG = re.compile(
    r"""
    </ [A-Za-z] [A-Za-z0-9-]*+            # the tag name
    [ \t]*+ (?: \n [ \t]*+ )?+ >         # white space, then the end
    """,
    re.ASCII | re.VERBOSE,
)
# The two comments that are closed by their own opening dashes.
_SHORT_COMMENT = re.compile(r"<!---?+>", re.ASCII)
# The elements that run to a closing string: what each starts with, and
# what closes it. The closing string is looked for after the start.
_ENCLOSED = (
    (re.compile(r"<!--", re.ASCII), "-->"),
    (re.compile(r"<!\[CDATA\[", re.ASCII), "]]>"),
    (re.compile(r"<![A-Za-z]", re.ASCII), ">"),
    (re.compile(r"<\?", re.ASCII), "?>"),
)


def _open_tag_end(text: str, at: int) -> int | None:
    name = _OPEN_NAME.match(text, at)
    if name is None:
        return None
    close = _OPEN_END.match(text, scan.run_end(_ATTRIBUTE, text, name.end()))
    return close.end() if close else None


class RawHtml:
    """The raw HTML of one text.

    It remembers each closing string that the text no longer holds, so
    that many elements that are never closed do not each search the rest
    of the text.
    """

    def __init__(self, text: str) -> None:
        """Start reading a text.

        Args:
            text: The content of a paragraph or a heading.
        """
        self._text = text
        self._missing: dict[str, int] = {}

    def _closed_end(self, closer: str, at: int) -> int | None:
        if at >= self._missing.get(closer, len(self._text) + 1):
            return None
        found = self._text.find(closer, at)
        if found < 0:
            self._missing[closer] = at
            return None
        return found + len(closer)

    def _enclosed_end(self, at: int) -> int | None:
        for start, closer in _ENCLOSED:
            opening = start.match(self._text, at)
            if opening is not None:
                return self._closed_end(closer, opening.end())
        return None

    def end(self, at: int) -> int | None:
        """Find the end of the element that starts at a `<`.

        Args:
            at: The index of a `<`. The indexes of one text are asked
                about in rising order.

        Returns:
            The index after the element, or None when none starts here.
        """
        whole = _SHORT_COMMENT.match(self._text, at) or _CLOSING_TAG.match(
            self._text, at
        )
        if whole is not None:
            return whole.end()
        return _open_tag_end(self._text, at) or self._enclosed_end(at)
