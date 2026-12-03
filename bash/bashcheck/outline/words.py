# python-kind: library
"""The word reader: turns text at the cursor into a word of parts.

The expansions that start with `$` are read in dollar.py, and what
opens with a bracket in groups.py.

One job: read quotes, expansions (`$x`, `${..}`, `$(..)`, `$((..))`,
backticks), process substitutions and array literals. Anything that
needs the statement grammar (the inside of `$(..)` or backticks) is
asked of a `Nesting`, which the composition root supplies, so this
module never imports the grammar.
"""
from __future__ import annotations

__all__ = ["WordReader"]

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.dollar import DollarReader
from bashcheck.outline.groups import GroupReader
from bashcheck.outline.kinds import DOUBLE_QUOTED, OPEN, QUOTE, WORD
from bashcheck.outline.pieces import Part, Word
from bashcheck.outline.tokens import ASSIGN
from bashcheck.outline.wordbase import Nesting, Run


class WordReader:
    """Reads words made of parts at the cursor.

    Attributes:
        cur: The cursor.
        nesting: Reads text inside text.
        dollar: Reads the expansions that start with `$`.
        groups: Reads what opens with a bracket.
    """

    def __init__(self, cursor: Cursor, nesting: Nesting) -> None:
        self.cur = cursor
        self.nesting = nesting
        self.dollar = DollarReader(self, cursor, nesting)
        self.groups = GroupReader(self, cursor, nesting)

    def read_word(self, mode: str = WORD) -> Word:
        """Read one word.

        Args:
            mode: How the word is read.

        Returns:
            The word.

        Raises:
            ParseError: If no word starts here.
        """
        cur = self.cur
        start = cur.i
        parts = self.read_parts(mode)
        if cur.i == start:
            raise cur.err(start, "expected a word")
        line, col = cur.pos(start)
        return Word(
            parts, start, cur.i, cur.s[start : cur.i], line=line, col=col
        )

    def read_parts(self, mode: str) -> list[Part]:
        """Read parts up to what ends this mode.

        The end is that of a word (mode word, regex or test), a closing
        quote (dq) or `}` (param).

        Args:
            mode: How the text is read.

        Returns:
            The parts.
        """
        cur = self.cur
        cur.enter(cur.i)
        run = Run(cur)
        depth = 0  # parentheses depth in regex mode
        while cur.i < cur.n:
            offset = cur.i
            character = cur.s[offset]
            ended, depth = self._ends_word(mode, character, offset, run, depth)
            if ended:
                break
            self._read_one(mode, character, offset, run)
        run.flush(cur.i)
        cur.leave()
        return run.parts

    def _ends_word(
        self, mode: str, character: str, offset: int, run: Run, depth: int
    ) -> tuple[bool, int]:
        """Say whether a character ends what is being read.

        Args:
            mode: How the text is read.
            character: The character at the offset.
            offset: The offset in this text.
            run: The parts read so far.
            depth: The parenthesis depth of a regular expression.

        Returns:
            Whether it ends, and the new depth.
        """
        if mode == "regex":
            return _ends_regex(character, depth)
        if mode == DOUBLE_QUOTED:
            ended = character == '"'
        elif mode == "heredoc":
            ended = False
        elif mode == "param":
            ended = character == "}"
        else:
            ended = self._ends_plain(mode, character, offset, run)
        return ended, depth

    def _ends_plain(
        self, mode: str, character: str, offset: int, run: Run
    ) -> bool:
        """Say whether a character ends a word or test operand.

        A blank, an operator or a bracket does, but not `(` inside a
        word, nor `<(`.

        Args:
            mode: How the text is read.
            character: The character at the offset.
            offset: The offset in this text.
            run: The parts read so far.

        Returns:
            True if it ends.
        """
        if character not in " \t\n|&;()<>":
            return False
        if character == OPEN and _paren_in_word(
            self.cur.s, run.parts, run.start, offset
        ):
            return False
        return not (
            character in "<>"
            and self.cur.s.startswith(OPEN, offset + 1)
            and mode == WORD
        )  # a process substitution

    def _read_one(
        self, mode: str, character: str, offset: int, run: Run
    ) -> None:
        """Read one construct, or one character of literal text.

        Args:
            mode: How the text is read.
            character: The character at the offset.
            offset: The offset in this text.
            run: The parts read so far.
        """
        quotes_allowed = mode not in (DOUBLE_QUOTED, "heredoc")
        if character == "\\":
            self._read_backslash(offset, run)
        elif character == "$":
            self._read_dollar_part(offset, run, in_dq=not quotes_allowed)
        elif character == "`":
            self._read_backtick(offset, run)
        elif quotes_allowed and character in (QUOTE, '"'):
            self._read_quote(character, offset, run)
        elif mode in (WORD, "test") and _starts_group(
            self.cur.s, character, offset
        ):
            self.groups.read(character, offset, run)
        else:
            run.begin(offset)
            self.cur.i = offset + 1

    def _read_quote(self, character: str, offset: int, run: Run) -> None:
        if character == QUOTE:
            self._read_single_quote(offset, run)
        else:
            self._read_double_quote(offset, run)

    def _read_backslash(self, offset: int, run: Run) -> None:
        cur = self.cur
        run.begin(offset)
        if cur.s.startswith(
            "\n", offset + 1
        ):  # a line continuation inside a word: the word goes on
            run.flush(offset)
            cur.i = offset + 2
        else:
            cur.i = min(offset + 2, cur.n)

    def _read_single_quote(self, offset: int, run: Run) -> None:
        cur = self.cur
        run.flush(offset)
        end = cur.s.find(QUOTE, offset + 1)
        if end < 0:
            raise cur.err(offset, "unterminated single quote")
        run.parts.append(
            cur.part("sq", offset, end + 1, cur.s[offset : end + 1])
        )
        cur.i = end + 1

    def _read_double_quote(self, offset: int, run: Run) -> None:
        cur = self.cur
        run.flush(offset)
        cur.i = offset + 1
        inner = self.read_parts(DOUBLE_QUOTED)
        if cur.i >= cur.n:
            raise cur.err(offset, "unterminated double quote")
        cur.i += 1  # the closing quote
        run.parts.append(
            cur.part(
                DOUBLE_QUOTED, offset, cur.i, cur.s[offset : cur.i], inner
            )
        )

    def _read_dollar_part(self, offset: int, run: Run, *, in_dq: bool) -> None:
        run.flush(offset)
        part = self.dollar.read(offset, in_dq=in_dq)
        if part is None:  # a `$` that starts nothing is plain text
            run.start = offset
            self.cur.i = offset + 1
        else:
            run.parts.append(part)

    def _read_backtick(self, offset: int, run: Run) -> None:
        cur = self.cur
        text, length = cur.s, cur.n
        run.flush(offset)
        end = offset + 1
        while end < length and text[end] != "`":
            end += 2 if text[end] == "\\" else 1
        if end >= length:
            raise cur.err(offset, "unterminated backtick")
        inner = self.nesting.backtick(text[offset + 1 : end], offset + 1)
        run.parts.append(
            cur.part(
                "backtick", offset, end + 1, text[offset : end + 1], inner
            )
        )
        cur.i = end + 1


def _ends_regex(character: str, depth: int) -> tuple[bool, int]:
    """Find the end of a regular expression after `=~`.

    It ends at a space or `;` outside brackets, or at an unmatched `)`.

    Args:
        character: The character.
        depth: The parenthesis depth.

    Returns:
        Whether it ends, and the new depth.
    """
    ended = False
    if (character in " \t\n" or character == ";") and depth == 0:
        ended = True
    elif character == OPEN:
        depth += 1
    elif character == ")":
        if depth == 0:
            ended = True
        else:
            depth -= 1
    return ended, depth


def _starts_group(text: str, character: str, offset: int) -> bool:
    """Say whether a group starts here.

    A group is `(`, or `<(` and `>(` (process substitution).

    Args:
        text: The text.
        character: The character at the offset.
        offset: The offset in this text.

    Returns:
        True if one does.
    """
    return character == OPEN or (
        character in "<>" and text.startswith(OPEN, offset + 1)
    )


def _paren_in_word(
    text: str, parts: list[Part], lit_start: int | None, offset: int
) -> bool:
    """Say whether a `(` belongs to the word.

    It does for an array literal or an extended glob.

    Args:
        text: The text.
        parts: The parts read so far.
        lit_start: Where the plain text starts.
        offset: Where the `(` is.

    Returns:
        True if it does.
    """
    prefix = text[lit_start:offset] if lit_start is not None else ""
    if not parts and ASSIGN.match(prefix) and prefix.endswith("="):
        return True
    return bool(prefix) and prefix[-1] in "?*+@!"
