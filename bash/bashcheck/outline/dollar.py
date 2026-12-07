# python-kind: library
"""The reader of the expansions that start with `$`."""
from __future__ import annotations

__all__ = ["ARITH_OPENER", "DollarReader"]


from bashcheck.outline.cursor import Cursor
from bashcheck.outline.kinds import PARAM
from bashcheck.outline.pieces import ParseError, Part
from bashcheck.outline.scanning import arith_end
from bashcheck.outline.tokens import SPECIAL_PARAMS
from bashcheck.outline.wordbase import Nesting, PartsReader

ARITH_OPENER = len("$((")


class DollarReader:
    """Reads the expansions that start with `$`.

    Attributes:
        words: The word reader, for the parts inside braces.
        cur: The cursor.
        nesting: Reads text inside text.
    """

    def __init__(
        self, words: PartsReader, cursor: Cursor, nesting: Nesting
    ) -> None:
        self.words = words
        self.cur = cursor
        self.nesting = nesting

    def read(self, offset: int, *, in_dq: bool) -> Part | None:
        """Read the expansion that starts with `$`.

        Args:
            offset: Where the `$` is.
            in_dq: Whether it is inside double quotes or a
                here-document.

        Returns:
            The part, or None when the `$` starts nothing.
        """
        cur = self.cur
        nxt = cur.s[offset + 1] if offset + 1 < cur.n else ""
        readers = {
            "(": self._read_dollar_paren,
            "[": self._read_old_arithmetic,
            "{": self._read_braced,
        }
        part = None
        reader = readers.get(nxt)
        if reader is not None:
            part = reader(offset)
        elif nxt == "'" and not in_dq:
            part = self._read_ansi_quote(offset)
        elif _starts_name(nxt):
            part = self._read_named_parameter(offset)
        elif nxt and nxt in SPECIAL_PARAMS:
            cur.i = offset + 2
            part = cur.part(
                PARAM, offset, offset + 2, cur.s[offset : offset + 2], []
            )
        return part

    def _read_named_parameter(self, offset: int) -> Part:
        """Read `$name`.

        The name is the letters, digits and underscores after the `$`.

        Args:
            offset: Where the `$` is.

        Returns:
            The part.
        """
        cur = self.cur
        text = cur.s
        end = offset + 1
        while end < cur.n and (text[end].isalnum() or text[end] == "_"):
            end += 1
        cur.i = end
        return cur.part(PARAM, offset, end, text[offset:end], [])

    def _read_dollar_paren(self, offset: int) -> Part:
        """Read `$((...))` arithmetic or `$(...)` substitution.

        Args:
            offset: Where the `$` is.

        Returns:
            The part.
        """
        cur = self.cur
        text = cur.s
        end = (
            arith_end(text, offset + 1)
            if text.startswith("((", offset + 1)
            else None
        )
        if end is not None:
            cur.i = end
            return cur.part(
                "arith",
                offset,
                end,
                text[offset:end],
                self.nesting.fragment_parts(
                    text[offset + ARITH_OPENER : end - 2],
                    offset + ARITH_OPENER,
                ),
            )
        cur.i = offset + 2
        try:
            inner = self.nesting.substitution(offset)
        except ParseError:
            if text.startswith(
                "((", offset + 1
            ):  # it was meant as arithmetic and never closed
                raise cur.err(offset, "`$((` must end with `))`") from None
            raise
        return cur.part("cmdsub", offset, cur.i, text[offset : cur.i], inner)

    def _read_old_arithmetic(self, offset: int) -> Part:
        """Read the old arithmetic form, `$` and square brackets.

        BAN-006 bans it, but it is one word.

        Args:
            offset: Where the `$` is.

        Returns:
            The part.

        Raises:
            ParseError: If there is no closing `]`.
        """
        cur = self.cur
        text, length = cur.s, cur.n
        depth, end = 0, offset + 1
        while end < length:
            if text[end] == "[":
                depth += 1
            elif text[end] == "]":
                depth -= 1
                if depth == 0:
                    cur.i = end + 1
                    return cur.part(
                        "arith",
                        offset,
                        cur.i,
                        text[offset : cur.i],
                        self.nesting.fragment_parts(
                            text[offset + 2 : end], offset + 2
                        ),
                    )
            end += 2 if text[end] == "\\" else 1
        raise cur.err(offset, "`$[` must end with `]`")

    def _read_braced(self, offset: int) -> Part:
        """Read `${...}`.

        Args:
            offset: Where the `$` is.

        Returns:
            The part.
        """
        cur = self.cur
        text, length = cur.s, cur.n
        cur.i = offset + 2
        inner = self.words.read_parts(PARAM)
        # Reported where the closing brace was expected: the end of the
        # text.
        if cur.i >= length:
            raise cur.err(
                length - 1 if text.endswith("\n") else length,
                "`${` must end with `}`",
            )
        cur.i += 1
        return cur.part(PARAM, offset, cur.i, text[offset : cur.i], inner)

    def _read_ansi_quote(self, offset: int) -> Part:
        """Read `$'...'`.

        Args:
            offset: Where the `$` is.

        Returns:
            The part.
        """
        cur = self.cur
        text, length = cur.s, cur.n
        end = offset + 2
        while end < length and text[end] != "'":
            end += 2 if text[end] == "\\" else 1
        if end >= length:
            raise cur.err(offset, "unterminated $'")
        cur.i = end + 1
        return cur.part("ansic", offset, cur.i, text[offset : cur.i])


def _starts_name(nxt: str) -> bool:
    return bool(nxt) and (nxt.isalpha() or nxt == "_")
