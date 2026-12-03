# python-kind: library
"""The word reader: turns the text at the cursor into a word made of parts.

One job: read quotes, expansions (`$x`, `${..}`, `$(..)`, `$((..))`,
backticks), process substitutions and array literals. Anything that
needs the statement grammar (the inside of `$(..)` or backticks) is
asked of a `Nesting`, which the composition root supplies, so this
module never imports the grammar.
"""
from __future__ import annotations

from typing import Optional, Protocol

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.nodes import Node, ParseError, Part, Word
from bashcheck.outline.scanning import arith_end, balanced_end
from bashcheck.outline.tokens import ASSIGN, SPECIAL_PARAMS


class Nesting(Protocol):
    """What the word reader asks of the rest of the parser."""

    def substitution(self, start: int) -> list[Node]:
        """After `$(` or `<(`: the statements up to the matching `)`."""

    def backtick(self, text: str, base: int) -> list[Node]:
        """The statements inside backticks; `base` is where the text starts in the file."""

    def fragment_parts(self, text: str, base: int) -> list[Part]:
        """The parts of a stretch of text, such as the inside of `$((..))`."""


class _Run:
    """The parts of a word read so far, and the start of the plain text still being collected."""

    def __init__(self, cursor: Cursor) -> None:
        self.cursor = cursor
        self.parts: list[Part] = []
        self.start: Optional[int] = None

    def begin(self, offset: int) -> None:
        """Plain text starts at i, unless some already has."""
        if self.start is None:
            self.start = offset

    def flush(self, upto: int) -> None:
        """Close the plain text collected so far, if any, as a part ending at upto."""
        if self.start is not None and upto > self.start:
            self.parts.append(
                self.cursor.part(
                    "lit", self.start, upto, self.cursor.s[self.start : upto]
                )
            )
        self.start = None


class WordReader:
    def __init__(self, cursor: Cursor, nesting: Nesting) -> None:
        self.cur = cursor
        self.nesting = nesting

    def read_word(self, mode: str = "word") -> Word:
        cur = self.cur
        start = cur.i
        parts = self.read_parts(mode)
        if cur.i == start:
            raise cur.err(start, "expected a word")
        line, col = cur.pos(start)
        return Word(parts, start, cur.i, cur.s[start : cur.i], line, col)

    def read_parts(self, mode: str) -> list[Part]:
        """Read parts until the end of a word (mode word/regex/test), a closing quote (dq) or '}' (param)."""
        cur = self.cur
        cur.enter(cur.i)
        run = _Run(cur)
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
        self, mode: str, character: str, offset: int, run: _Run, depth: int
    ) -> tuple[bool, int]:
        """Whether the character at i ends what is being read in this mode, and the new regex parenthesis depth."""
        if mode == "dq":
            return character == '"', depth
        if mode == "heredoc":
            return False, depth
        if mode == "param":
            return character == "}", depth
        if mode == "regex":
            return self._ends_regex(character, depth)
        return self._ends_plain(mode, character, offset, run), depth

    def _ends_plain(
        self, mode: str, character: str, offset: int, run: _Run
    ) -> bool:
        """Whether a blank, an operator or a bracket ends a word or a test operand (not `(` inside a word, not `<(`)."""
        if character not in " \t\n|&;()<>":
            return False
        if character == "(" and self._paren_in_word(
            run.parts, run.start, offset
        ):
            return False
        return not (
            character in "<>"
            and self.cur.s.startswith("(", offset + 1)
            and mode == "word"
        )  # a process substitution

    @staticmethod
    def _ends_regex(character: str, depth: int) -> tuple[bool, int]:
        """The end of a regular expression after `=~`: a space or `;` outside brackets, or an unmatched `)`."""
        if (character in " \t\n" or character == ";") and depth == 0:
            return True, depth
        if character == "(":
            return False, depth + 1
        if character == ")":
            if depth == 0:
                return True, depth
            return False, depth - 1
        return False, depth

    def _read_one(
        self, mode: str, character: str, offset: int, run: _Run
    ) -> None:
        """Read the construct that starts at i, or one more character of literal text."""
        quotes_allowed = mode not in ("dq", "heredoc")
        if character == "\\":
            self._read_backslash(offset, run)
        elif character == "$":
            self._read_dollar_part(offset, not quotes_allowed, run)
        elif character == "`":
            self._read_backtick(offset, run)
        elif quotes_allowed and character in ("'", '"'):
            self._read_quote(character, offset, run)
        elif mode in ("word", "test") and self._starts_group(
            character, offset
        ):
            self._read_group(character, offset, run)
        else:
            run.begin(offset)
            self.cur.i = offset + 1

    def _read_quote(self, character: str, offset: int, run: _Run) -> None:
        if character == "'":
            self._read_single_quote(offset, run)
        else:
            self._read_double_quote(offset, run)

    def _starts_group(self, character: str, offset: int) -> bool:
        """`(`, or `<(` and `>(` (process substitution)."""
        return character == "(" or (
            character in "<>" and self.cur.s.startswith("(", offset + 1)
        )

    def _read_group(self, character: str, offset: int, run: _Run) -> None:
        if character == "(":
            self._read_open_paren(offset, run)
        else:
            self._read_process_substitution(offset, run)

    def _read_backslash(self, offset: int, run: _Run) -> None:
        cur = self.cur
        run.begin(offset)
        if cur.s.startswith(
            "\n", offset + 1
        ):  # a line continuation inside a word: the word goes on
            run.flush(offset)
            cur.i = offset + 2
        else:
            cur.i = min(offset + 2, cur.n)

    def _read_single_quote(self, offset: int, run: _Run) -> None:
        cur = self.cur
        run.flush(offset)
        end = cur.s.find("'", offset + 1)
        if end < 0:
            raise cur.err(offset, "unterminated single quote")
        run.parts.append(
            cur.part("sq", offset, end + 1, cur.s[offset : end + 1])
        )
        cur.i = end + 1

    def _read_double_quote(self, offset: int, run: _Run) -> None:
        cur = self.cur
        run.flush(offset)
        cur.i = offset + 1
        inner = self.read_parts("dq")
        if cur.i >= cur.n:
            raise cur.err(offset, "unterminated double quote")
        cur.i += 1  # the closing quote
        run.parts.append(
            cur.part("dq", offset, cur.i, cur.s[offset : cur.i], inner)
        )

    def _read_dollar_part(self, offset: int, in_dq: bool, run: _Run) -> None:
        run.flush(offset)
        part = self._read_dollar(offset, in_dq=in_dq)
        if part is None:  # a `$` that starts nothing is plain text
            run.start = offset
            self.cur.i = offset + 1
        else:
            run.parts.append(part)

    def _read_backtick(self, offset: int, run: _Run) -> None:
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

    def _read_process_substitution(self, offset: int, run: _Run) -> None:
        cur = self.cur
        run.flush(offset)
        cur.i = offset + 2
        inner = self.nesting.substitution(offset)
        run.parts.append(
            cur.part("procsub", offset, cur.i, cur.s[offset : cur.i], inner)
        )

    def _read_open_paren(self, offset: int, run: _Run) -> None:
        """A `(` inside a word: an array literal `name=( ... )`, or part of an extended glob `?( ... )`."""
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

    def _paren_in_word(self, parts, lit_start, offset) -> bool:
        """A '(' that belongs to the word: array literal or extended glob."""
        prefix = self.cur.s[lit_start:offset] if lit_start is not None else ""
        if not parts and ASSIGN.match(prefix) and prefix.endswith("="):
            return True
        return bool(prefix) and prefix[-1] in "?*+@!"

    def _read_array(self, open_i: int) -> Part:
        cur = self.cur
        elems: list[Word] = []
        while True:
            if not self._skip_array_blanks():
                raise cur.err(open_i, "unterminated array literal")
            if cur.s[cur.i] == ")":
                cur.i += 1
                break
            elems.append(self.read_word("word"))
        part = cur.part("array", open_i, cur.i, cur.s[open_i : cur.i], elems)
        part.end_line, part.end_col = cur.pos(cur.i - 1)
        return part

    def _skip_array_blanks(self) -> bool:
        """Skip blanks, newlines, continuations and comments. False if the text ends first."""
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

    def _read_dollar(self, offset: int, in_dq: bool) -> Optional[Part]:
        """Read the expansion that starts with `$` at i, or None when the `$` starts nothing."""
        cur = self.cur
        nxt = cur.s[offset + 1] if offset + 1 < cur.n else ""
        reader = self._DOLLAR_STARTS.get(nxt)
        if reader is not None:
            return getattr(self, reader)(offset)
        if nxt == "'" and not in_dq:
            return self._read_ansi_quote(offset)
        if self._starts_name(nxt):
            return self._read_named_parameter(offset)
        if nxt and nxt in SPECIAL_PARAMS:
            cur.i = offset + 2
            return cur.part(
                "param", offset, offset + 2, cur.s[offset : offset + 2], []
            )
        return None

    # What `$` followed by one of these characters starts: the method
    # that reads it.
    _DOLLAR_STARTS = {
        "(": "_read_dollar_paren",
        "[": "_read_old_arithmetic",
        "{": "_read_braced",
    }

    @staticmethod
    def _starts_name(nxt: str) -> bool:
        return bool(nxt) and (nxt.isalpha() or nxt == "_")

    def _read_named_parameter(self, offset: int) -> Part:
        """`$name`: the letters, digits and underscores after the `$`."""
        cur = self.cur
        text = cur.s
        end = offset + 1
        while end < cur.n and (text[end].isalnum() or text[end] == "_"):
            end += 1
        cur.i = end
        return cur.part("param", offset, end, text[offset:end], [])

    def _read_dollar_paren(self, offset: int) -> Part:
        """`$((...))` arithmetic or `$(...)` command substitution."""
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
                    text[offset + 3 : end - 2], offset + 3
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
        """The old arithmetic form `$[ ... ]` (BAN-006 bans it, but it is one word)."""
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
        """`${...}`."""
        cur = self.cur
        text, length = cur.s, cur.n
        cur.i = offset + 2
        inner = self.read_parts("param")
        if (
            cur.i >= length
        ):  # reported where the closing brace was expected: the end of the text
            raise cur.err(
                length - 1 if text.endswith("\n") else length,
                "`${` must end with `}`",
            )
        cur.i += 1
        return cur.part("param", offset, cur.i, text[offset : cur.i], inner)

    def _read_ansi_quote(self, offset: int) -> Part:
        """`$'...'`."""
        cur = self.cur
        text, length = cur.s, cur.n
        end = offset + 2
        while end < length and text[end] != "'":
            end += 2 if text[end] == "\\" else 1
        if end >= length:
            raise cur.err(offset, "unterminated $'")
        cur.i = end + 1
        return cur.part("ansic", offset, cur.i, text[offset : cur.i])
