# python-kind: library
"""The readers of quotes, expansions and here-document openers.

They are part of the tokeniser of the shell of a RUN (decision 005;
design 4.8). They never expand, evaluate or source anything.
"""

from __future__ import annotations

__all__ = ["Quoting"]

from collections.abc import Callable

from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.shellstate import (
    ARITHMETIC,
    BACKSLASH,
    BACKTICK,
    CLOSE,
    Cursor,
    DOLLAR,
    DOUBLE,
    OPERATOR_STARTS,
    PARENTHESES,
    REDIRECTS,
    SINGLE,
    SPACE,
    SUBSTITUTION,
    appender,
)
from dockerfilecheck.parser.tree import Marker
from dockerfilecheck.standard import NESTING_LIMIT

HERE_STRING = "<<<"
DELIMITER_STOPS = SPACE + OPERATOR_STARTS + PARENTHESES + REDIRECTS


class Quoting:
    """The readers of quotes, expansions and here-document openers.

    Attributes:
        text: The text.
        position: Gives the file place of an offset in the text.
        scan: Scans from an index until the closer, or the end.
        construct: Records a construct.
        markers: The here-document openers found, which is added to.
    """

    def __init__(
        self,
        text: str,
        position: Callable[[int], tuple[int, int]],
        scan: Callable[[int, int, str | None], int],
        construct: Callable[[str, int], None],
        markers: list[Marker],
    ) -> None:
        """Keep what the readers need from the scanner.

        Args:
            text: The text.
            position: Gives the file place of an offset in the text.
            scan: Scans from an index until the closer, or the end.
            construct: Records a construct.
            markers: The here-document openers, which is added to.
        """
        self.text = text
        self.position = position
        self.scan = scan
        self.construct = construct
        self.markers = markers

    def quote(self, cursor: Cursor) -> int | None:
        """Read a single-quoted or a double-quoted string.

        It is one piece of a word.

        Args:
            cursor: The place being read.

        Returns:
            The index after the string, or None when the character does
            not start one.
        """
        char, index, depth, words = cursor
        text = self.text
        after = None
        if char == SINGLE:
            end = text.find(SINGLE, index + 1)
            end = len(text) if end < 0 else end
            words.add(text[index + 1:end], index)
            after = end + 1
        elif char == DOUBLE:
            words.add("", index)
            after = self.double_quoted(index + 1, depth, words.parts)
        return after

    def expansion(self, cursor: Cursor) -> int | None:
        """Read `$(( ))`, `$( )`, backticks and process substitution.

        They are scanned as commands of their own.

        Args:
            cursor: The place being read.

        Returns:
            The index after the expansion, or None when the character
            does not start one.
        """
        char, index, depth, words = cursor
        text = self.text
        add = words.add
        after = None
        if char == DOLLAR and text.startswith(ARITHMETIC, index):
            after = self.arithmetic(index, add)
        elif char == DOLLAR and text.startswith(SUBSTITUTION, index):
            after = self.substitute(index, index + 2, depth, CLOSE, add)
        elif char == BACKTICK:
            after = self.substitute(index, index + 1, depth, BACKTICK, add)
        elif char in REDIRECTS and text.startswith("(", index + 1):
            after = self.substitute(index, index + 2, depth, CLOSE, add)
        return after

    def redirection(self, cursor: Cursor) -> int | None:
        """Read `<<<` (a word) and `<<` (a here-document opener).

        Args:
            cursor: The place being read.

        Returns:
            The index after it, or None when the character does not
            start one.
        """
        char, index, depth, words = cursor
        text = self.text
        after = None
        if char == "<" and text.startswith(HERE_STRING, index):
            words.add(HERE_STRING, index)
            after = index + len(HERE_STRING)
        elif char == "<" and text.startswith("<<", index):
            after = self.heredoc_marker(index, depth)
        return after

    def double_quoted(self, start: int, depth: int, parts: list[str]) -> int:
        """Read a double-quoted string, nested substitutions included.

        Args:
            start: The index just after the opening quote.
            depth: The level of substitution.
            parts: The pieces of the word, which are added to.

        Returns:
            The index after the closing quote.
        """
        text = self.text
        length = len(text)
        index = start
        while index < length:
            char = text[index]
            if char == DOUBLE:
                return index + 1
            index = self.quoted_step(char, index, depth, parts)
        return length

    def quoted_step(
        self, char: str, index: int, depth: int, parts: list[str]
    ) -> int:
        """Read one character inside double quotes.

        It is an escape, a substitution, or itself.

        Args:
            char: The character at the index.
            index: The place in the text.
            depth: The level of substitution.
            parts: The pieces of the word, which are added to.

        Returns:
            The index after what was read.
        """
        text = self.text
        add = appender(parts)
        if char == BACKSLASH and index + 1 < len(text):
            parts.append(text[index + 1])
            after = index + 2
        elif char == DOLLAR and text.startswith(ARITHMETIC, index):
            after = self.arithmetic(index, add)
        elif char == DOLLAR and text.startswith(SUBSTITUTION, index):
            after = self.substitute(index, index + 2, depth, CLOSE, add)
        elif char == BACKTICK:
            after = self.substitute(index, index + 1, depth, BACKTICK, add)
        else:
            parts.append(char)
            after = index + 1
        return after

    def arithmetic(self, start: int, add: Callable[[str, int], None]) -> int:
        """Skip an arithmetic expression as one word.

        It is written `$(( ... ))`. Arithmetic is not a command.

        Args:
            start: The index of the `$`.
            add: Callable[[str, int], None]s a piece to the word.

        Returns:
            The index after the expression.
        """
        text = self.text
        level = 0
        index = start + len(ARITHMETIC)
        length = len(text)
        while index < length:
            if text[index] == "(":
                level += 1
            elif text[index] == CLOSE:
                if level == 0:
                    break
                level -= 1
            index += 1
        end = min(index + 2, length)
        add(text[start:end], start)
        return end

    def substitute(
        self,
        start: int,
        body: int,
        depth: int,
        closer: str,
        add: Callable[[str, int], None],
    ) -> int:
        """Scan the inside of `$(...)` or backticks, one level deeper.

        The inside is read as commands of their own.

        Args:
            start: The index where the substitution starts.
            body: The index where its inside starts.
            depth: The level of substitution of the text around it.
            closer: The character that closes it.
            add: Callable[[str, int], None]s a piece to the word.

        Returns:
            The index after the substitution.

        Raises:
            ParseError: The substitution is nested too deeply.
        """
        if depth + 1 > NESTING_LIMIT:
            line, column = self.position(start)
            raise ParseError(
                "command substitution is nested more than "
                f"{NESTING_LIMIT} levels",
                line,
                column,
            )
        end = self.scan(body, depth + 1, closer)
        add(self.text[start:end], start)
        return end

    def heredoc_marker(self, start: int, depth: int) -> int:
        """Record `<<WORD`, `<<-WORD`, `<<'WORD'` or `<<"WORD"`.

        Args:
            start: The index of the first `<`.
            depth: The level of substitution.

        Returns:
            The index after the opener.
        """
        text = self.text
        length = len(text)
        self.construct("heredoc", start)
        index = start + 2
        strip_tabs = text.startswith("-", index)
        if strip_tabs:
            index += 1
        while index < length and text[index] in SPACE:
            index += 1
        read = self.delimiter(index)
        if read is None:
            return length
        delimiter, index, quoted = read
        if delimiter and depth == 0:
            line, column = self.position(start)
            self.markers.append(
                Marker(delimiter, quoted, strip_tabs, line, column)
            )
        return index

    def delimiter(self, start: int) -> tuple[str, int, bool] | None:
        """Read the delimiter of a here-document opener.

        Args:
            start: The index where the delimiter starts.

        Returns:
            The delimiter, the index after it and whether it was quoted,
            or None when a quote is never closed.
        """
        text = self.text
        length = len(text)
        if start < length and text[start] in SINGLE + DOUBLE:
            end = text.find(text[start], start + 1)
            if end < 0:
                return None
            return text[start + 1:end], end + 1, True
        end = start
        while end < length and text[end] not in DELIMITER_STOPS:
            end += 1
        return text[start:end], end, False
