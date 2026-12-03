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

    def begin(self, i: int) -> None:
        """Plain text starts at i, unless some already has."""
        if self.start is None:
            self.start = i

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
            i = cur.i
            c = cur.s[i]
            ended, depth = self._ends_word(mode, c, i, run, depth)
            if ended:
                break
            self._read_one(mode, c, i, run)
        run.flush(cur.i)
        cur.leave()
        return run.parts

    def _ends_word(
        self, mode: str, c: str, i: int, run: _Run, depth: int
    ) -> tuple[bool, int]:
        """Whether the character at i ends what is being read in this mode, and the new regex parenthesis depth."""
        if mode == "dq":
            return c == '"', depth
        if mode == "heredoc":
            return False, depth
        if mode == "param":
            return c == "}", depth
        if mode == "regex":
            return self._ends_regex(c, depth)
        return self._ends_plain(mode, c, i, run), depth

    def _ends_plain(self, mode: str, c: str, i: int, run: _Run) -> bool:
        """Whether a blank, an operator or a bracket ends a word or a test operand (not `(` inside a word, not `<(`)."""
        if c not in " \t\n|&;()<>":
            return False
        if c == "(" and self._paren_in_word(run.parts, run.start, i):
            return False
        return not (
            c in "<>" and self.cur.s.startswith("(", i + 1) and mode == "word"
        )  # a process substitution

    @staticmethod
    def _ends_regex(c: str, depth: int) -> tuple[bool, int]:
        """The end of a regular expression after `=~`: a space or `;` outside brackets, or an unmatched `)`."""
        if (c in " \t\n" or c == ";") and depth == 0:
            return True, depth
        if c == "(":
            return False, depth + 1
        if c == ")":
            if depth == 0:
                return True, depth
            return False, depth - 1
        return False, depth

    def _read_one(self, mode: str, c: str, i: int, run: _Run) -> None:
        """Read the construct that starts at i, or one more character of literal text."""
        quotes_allowed = mode not in ("dq", "heredoc")
        if c == "\\":
            self._read_backslash(i, run)
        elif c == "$":
            self._read_dollar_part(i, not quotes_allowed, run)
        elif c == "`":
            self._read_backtick(i, run)
        elif quotes_allowed and c in ("'", '"'):
            self._read_quote(c, i, run)
        elif mode in ("word", "test") and self._starts_group(c, i):
            self._read_group(c, i, run)
        else:
            run.begin(i)
            self.cur.i = i + 1

    def _read_quote(self, c: str, i: int, run: _Run) -> None:
        if c == "'":
            self._read_single_quote(i, run)
        else:
            self._read_double_quote(i, run)

    def _starts_group(self, c: str, i: int) -> bool:
        """`(`, or `<(` and `>(` (process substitution)."""
        return c == "(" or (c in "<>" and self.cur.s.startswith("(", i + 1))

    def _read_group(self, c: str, i: int, run: _Run) -> None:
        if c == "(":
            self._read_open_paren(i, run)
        else:
            self._read_process_substitution(i, run)

    def _read_backslash(self, i: int, run: _Run) -> None:
        cur = self.cur
        run.begin(i)
        if cur.s.startswith(
            "\n", i + 1
        ):  # a line continuation inside a word: the word goes on
            run.flush(i)
            cur.i = i + 2
        else:
            cur.i = min(i + 2, cur.n)

    def _read_single_quote(self, i: int, run: _Run) -> None:
        cur = self.cur
        run.flush(i)
        j = cur.s.find("'", i + 1)
        if j < 0:
            raise cur.err(i, "unterminated single quote")
        run.parts.append(cur.part("sq", i, j + 1, cur.s[i : j + 1]))
        cur.i = j + 1

    def _read_double_quote(self, i: int, run: _Run) -> None:
        cur = self.cur
        run.flush(i)
        cur.i = i + 1
        inner = self.read_parts("dq")
        if cur.i >= cur.n:
            raise cur.err(i, "unterminated double quote")
        cur.i += 1  # the closing quote
        run.parts.append(cur.part("dq", i, cur.i, cur.s[i : cur.i], inner))

    def _read_dollar_part(self, i: int, in_dq: bool, run: _Run) -> None:
        run.flush(i)
        part = self._read_dollar(i, in_dq=in_dq)
        if part is None:  # a `$` that starts nothing is plain text
            run.start = i
            self.cur.i = i + 1
        else:
            run.parts.append(part)

    def _read_backtick(self, i: int, run: _Run) -> None:
        cur = self.cur
        s, n = cur.s, cur.n
        run.flush(i)
        j = i + 1
        while j < n and s[j] != "`":
            j += 2 if s[j] == "\\" else 1
        if j >= n:
            raise cur.err(i, "unterminated backtick")
        inner = self.nesting.backtick(s[i + 1 : j], i + 1)
        run.parts.append(cur.part("backtick", i, j + 1, s[i : j + 1], inner))
        cur.i = j + 1

    def _read_process_substitution(self, i: int, run: _Run) -> None:
        cur = self.cur
        run.flush(i)
        cur.i = i + 2
        inner = self.nesting.substitution(i)
        run.parts.append(
            cur.part("procsub", i, cur.i, cur.s[i : cur.i], inner)
        )

    def _read_open_paren(self, i: int, run: _Run) -> None:
        """A `(` inside a word: an array literal `name=( ... )`, or part of an extended glob `?( ... )`."""
        cur = self.cur
        prefix = cur.s[run.start : i] if run.start is not None else ""
        if not run.parts and ASSIGN.match(prefix) and prefix.endswith("="):
            run.flush(i)
            cur.i = i + 1
            run.parts.append(self._read_array(i))
        else:
            run.begin(i)
            end = balanced_end(cur.s, i)
            if end is None:
                raise cur.err(i, "unbalanced parentheses")
            cur.i = end

    def _paren_in_word(self, parts, lit_start, i) -> bool:
        """A '(' that belongs to the word: array literal or extended glob."""
        prefix = self.cur.s[lit_start:i] if lit_start is not None else ""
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
        s, n = cur.s, cur.n
        while cur.i < n:
            c = s[cur.i]
            if c in " \t\n":
                cur.i += 1
                continue
            if c == "\\" and s.startswith("\n", cur.i + 1):
                cur.i += 2
                continue
            if c == "#":
                cur.i = cur.take_comment(cur.i)
                continue
            return True
        return False

    def _read_dollar(self, i: int, in_dq: bool) -> Optional[Part]:
        """Read the expansion that starts with `$` at i, or None when the `$` starts nothing."""
        cur = self.cur
        nxt = cur.s[i + 1] if i + 1 < cur.n else ""
        reader = self._DOLLAR_STARTS.get(nxt)
        if reader is not None:
            return getattr(self, reader)(i)
        if nxt == "'" and not in_dq:
            return self._read_ansi_quote(i)
        if self._starts_name(nxt):
            return self._read_named_parameter(i)
        if nxt and nxt in SPECIAL_PARAMS:
            cur.i = i + 2
            return cur.part("param", i, i + 2, cur.s[i : i + 2], [])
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

    def _read_named_parameter(self, i: int) -> Part:
        """`$name`: the letters, digits and underscores after the `$`."""
        cur = self.cur
        s = cur.s
        j = i + 1
        while j < cur.n and (s[j].isalnum() or s[j] == "_"):
            j += 1
        cur.i = j
        return cur.part("param", i, j, s[i:j], [])

    def _read_dollar_paren(self, i: int) -> Part:
        """`$((...))` arithmetic or `$(...)` command substitution."""
        cur = self.cur
        s = cur.s
        end = arith_end(s, i + 1) if s.startswith("((", i + 1) else None
        if end is not None:
            cur.i = end
            return cur.part(
                "arith",
                i,
                end,
                s[i:end],
                self.nesting.fragment_parts(s[i + 3 : end - 2], i + 3),
            )
        cur.i = i + 2
        try:
            inner = self.nesting.substitution(i)
        except ParseError:
            if s.startswith(
                "((", i + 1
            ):  # it was meant as arithmetic and never closed
                raise cur.err(i, "`$((` must end with `))`") from None
            raise
        return cur.part("cmdsub", i, cur.i, s[i : cur.i], inner)

    def _read_old_arithmetic(self, i: int) -> Part:
        """The old arithmetic form `$[ ... ]` (BAN-006 bans it, but it is one word)."""
        cur = self.cur
        s, n = cur.s, cur.n
        depth, j = 0, i + 1
        while j < n:
            if s[j] == "[":
                depth += 1
            elif s[j] == "]":
                depth -= 1
                if depth == 0:
                    cur.i = j + 1
                    return cur.part(
                        "arith",
                        i,
                        cur.i,
                        s[i : cur.i],
                        self.nesting.fragment_parts(s[i + 2 : j], i + 2),
                    )
            j += 2 if s[j] == "\\" else 1
        raise cur.err(i, "`$[` must end with `]`")

    def _read_braced(self, i: int) -> Part:
        """`${...}`."""
        cur = self.cur
        s, n = cur.s, cur.n
        cur.i = i + 2
        inner = self.read_parts("param")
        if (
            cur.i >= n
        ):  # reported where the closing brace was expected: the end of the text
            raise cur.err(
                n - 1 if s.endswith("\n") else n, "`${` must end with `}`"
            )
        cur.i += 1
        return cur.part("param", i, cur.i, s[i : cur.i], inner)

    def _read_ansi_quote(self, i: int) -> Part:
        """`$'...'`."""
        cur = self.cur
        s, n = cur.s, cur.n
        j = i + 2
        while j < n and s[j] != "'":
            j += 2 if s[j] == "\\" else 1
        if j >= n:
            raise cur.err(i, "unterminated $'")
        cur.i = j + 1
        return cur.part("ansic", i, cur.i, s[i : cur.i])
