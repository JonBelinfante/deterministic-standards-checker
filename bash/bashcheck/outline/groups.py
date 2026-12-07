# python-kind: library
"""The reader of what opens with a bracket inside a word."""
from __future__ import annotations

__all__ = ["GroupReader"]

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.pieces import Part, Position, Word
from bashcheck.outline.scanning import balanced_end
from bashcheck.outline.tokens import ASSIGN
from bashcheck.outline.wordbase import Nesting, PartsReader, Run


class GroupReader:
    """Reads what opens with a bracket inside a word.

    Attributes:
        words: The word reader, for array elements.
        cur: The cursor.
        nesting: Reads text inside text.
    """

    def __init__(
        self, words: PartsReader, cursor: Cursor, nesting: Nesting
    ) -> None:
        self.words = words
        self.cur = cursor
        self.nesting = nesting

    def read(self, character: str, offset: int, run: Run) -> None:
        """Read an array, a glob or a process substitution.

        Args:
            character: The character at the offset.
            offset: The offset in this text.
            run: The parts read so far.
        """
        if character == "(":
            self._read_open_paren(offset, run)
        else:
            self._read_process_substitution(offset, run)

    def _read_process_substitution(self, offset: int, run: Run) -> None:
        cur = self.cur
        run.flush(offset)
        cur.i = offset + 2
        inner = self.nesting.substitution(offset)
        run.parts.append(
            cur.part("procsub", offset, cur.i, cur.s[offset : cur.i], inner)
        )

    def _read_open_paren(self, offset: int, run: Run) -> None:
        """Read a `(` inside a word.

        It starts an array literal `name=( ... )`, or part of an
        extended glob `?( ... )`.

        Args:
            offset: The offset in this text.
            run: The parts read so far.
        """
        cur = self.cur
        prefix = cur.s[run.start : offset] if run.start is not None else ""
        if not run.parts and ASSIGN.match(prefix) and prefix.endswith("="):
            run.flush(offset)
            cur.i = offset + 1
            run.parts.append(self._read_array(offset))
        else:
            run.begin(offset)
            end = balanced_end(cur.s, offset)
            if end is None:
                raise cur.err(offset, "unbalanced parentheses")
            cur.i = end

    def _read_array(self, open_i: int) -> Part:
        cur = self.cur
        elems: list[Word] = []
        while True:
            if not self._skip_array_blanks():
                raise cur.err(open_i, "unterminated array literal")
            if cur.s[cur.i] == ")":
                cur.i += 1
                break
            elems.append(self.words.read_word("word"))
        part = cur.part("array", open_i, cur.i, cur.s[open_i : cur.i], elems)
        part.last = Position(*cur.pos(cur.i - 1))
        return part

    def _skip_array_blanks(self) -> bool:
        """Skip blanks, newlines, continuations and comments.

        Returns:
            False if the text ends first.
        """
        cur = self.cur
        text, length = cur.s, cur.n
        while cur.i < length:
            character = text[cur.i]
            if character in " \t\n":
                cur.i += 1
                continue
            if character == "\\" and text.startswith("\n", cur.i + 1):
                cur.i += 2
                continue
            if character == "#":
                cur.i = cur.take_comment(cur.i)
                continue
            return True
        return False
