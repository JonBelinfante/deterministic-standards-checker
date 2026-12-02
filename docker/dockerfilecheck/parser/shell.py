# python-kind: library
"""A tokeniser for the shell of a RUN, not an interpreter.

See decision 005 and design 4.8. It splits text into simple commands at
`&&`, `||`, `;`, `|`, `&` and newlines, reads quotes, `$(...)` and
backticks, and records the constructs the standard names and any
here-document opener. It never expands, evaluates or sources anything.
The contents of `$(...)` and backticks are scanned too, so nothing hides
inside one.
"""

from __future__ import annotations

__all__ = ["Scanner", "tokenise"]

from collections.abc import Callable

from dockerfilecheck.parser.quoting import Quoting
from dockerfilecheck.parser.shellstate import (
    AMPERSAND,
    BACKSLASH,
    CLOSE,
    Cursor,
    NEWLINE,
    OPERATOR_STARTS,
    PARENTHESES,
    PIPE,
    REDIRECTS,
    SPACE,
    Words,
)
from dockerfilecheck.parser.tree import (
    Construct,
    Marker,
    ShellCommand,
    ShellText,
)

# Words that open or close a compound command; they are not commands
# themselves.
PREFIX_WORDS = (
    "if",
    "while",
    "until",
    "then",
    "else",
    "elif",
    "do",
    "!",
    "time",
    "{",
)
OPENERS = ("if", "while", "until")
CLOSING_WORDS = ("fi", "done", "esac", "}")
WHOLE_CONSTRUCTS = ("for", "case", "function")


class Scanner:
    """Scans the text of a shell command into commands and constructs.

    Attributes:
        text: The text.
        position: Gives the file place of an offset in the text.
        checkpoint: Called at each command, so the time limit is read.
        commands: The commands found.
        constructs: The constructs found.
        markers: The here-document openers found.
        quoting: The readers of quotes and expansions.
    """

    def __init__(
        self,
        text: str,
        position: Callable[[int], tuple[int, int]],
        checkpoint: Callable[[], None],
    ) -> None:
        """Start with nothing found.

        Args:
            text: The text.
            position: Gives the file place of an offset in the text.
            checkpoint: Called at each command.
        """
        self.text = text
        self.position = position
        self.checkpoint = checkpoint
        self.commands: list[ShellCommand] = []
        self.constructs: list[Construct] = []
        self.markers: list[Marker] = []
        self.quoting = Quoting(
            text, position, self.scan, self.construct, self.markers
        )

    def construct(self, name: str, offset: int) -> None:
        """Record a construct.

        Args:
            name: The name of the construct.
            offset: Where it starts in the text.
        """
        line, column = self.position(offset)
        self.constructs.append(Construct(name, line, column))

    def scan(self, start: int, depth: int, closer: str | None) -> int:
        """Scan from an index until the closer, or the end.

        Args:
            start: The index to start at.
            depth: The level of substitution.
            closer: The character that ends the scan, or None.

        Returns:
            The index just after the closer.
        """
        text = self.text
        length = len(text)
        words = Words(self.emit, self.checkpoint, depth)
        index = start
        after = length
        while index < length:
            char = text[index]
            if char == closer:
                after = index + 1
                break
            index = self.step(Cursor(char, index, depth, words))
        words.end_command("")
        return after

    def step(self, cursor: Cursor) -> int:
        """Read what starts with a character.

        Each reader answers None when the character is not what it
        reads, and the order is the order the shell reads in.

        Args:
            cursor: The place being read.

        Returns:
            The index after what was read.
        """
        quoting = self.quoting
        for read in (
            self.blank,
            self.comment,
            quoting.quote,
            quoting.expansion,
            quoting.redirection,
            self.descriptor,
            self.list_operator,
            self.separator,
            self.parenthesis,
        ):
            after = read(cursor)
            if after is not None:
                return after
        cursor.words.add(cursor.char, cursor.index)
        return cursor.index + 1

    def blank(self, cursor: Cursor) -> int | None:
        """Read a backslash or a space.

        A backslash takes the next character. A space ends the word.

        Args:
            cursor: The place being read.

        Returns:
            The index after it, or None when it is neither.
        """
        char, index, _, words = cursor
        after = None
        if char == BACKSLASH:
            if index + 1 < len(self.text):
                words.add(self.text[index + 1], index)
            after = index + 2
        elif char in SPACE:
            words.end_word()
            after = index + 1
        return after

    def comment(self, cursor: Cursor) -> int | None:
        """Read a `#` that starts a word: it comments out the line.

        Args:
            cursor: The place being read.

        Returns:
            The index of the end of the line, or None when the
            character is not a comment.
        """
        char, index, _, words = cursor
        if char != "#" or words.in_word:
            return None
        end = index
        while end < len(self.text) and self.text[end] != NEWLINE:
            end += 1
        return end

    def descriptor(self, cursor: Cursor) -> int | None:
        """Read the `&` of `2>&1` or `<&3`, after `<` or `>` in a word.

        Args:
            cursor: The place being read.

        Returns:
            The index after it, or None when it is not one.
        """
        char, index, _, words = cursor
        after = None
        follows = index > 0 and self.text[index - 1] in REDIRECTS
        if char == AMPERSAND and words.in_word and follows:
            words.add(char, index)
            after = index + 1
        return after

    def list_operator(self, cursor: Cursor) -> int | None:
        """Read `&&` and `||`.

        Args:
            cursor: The place being read.

        Returns:
            The index after it, or None when it is neither.
        """
        char, index, _, words = cursor
        after = None
        if char == AMPERSAND and self.text.startswith("&&", index):
            words.end_command("&&")
            after = index + 2
        elif char == PIPE and self.text.startswith("||", index):
            words.end_command("||")
            after = index + 2
        return after

    def separator(self, cursor: Cursor) -> int | None:
        """Read `|` and `|&`, then `;`, `&` and a newline.

        Args:
            cursor: The place being read.

        Returns:
            The index after it, or None when it is none of them.
        """
        char, index, _, words = cursor
        after = None
        if char == PIPE:
            words.end_command(PIPE)
            after = index + (2 if self.text.startswith("|&", index) else 1)
        elif char in OPERATOR_STARTS:
            words.end_command(char)
            after = index + 1
        return after

    def parenthesis(self, cursor: Cursor) -> int | None:
        """Read `name()`, which is a function definition.

        Any other `(` or `)` ends the word.

        Args:
            cursor: The place being read.

        Returns:
            The index after it, or None when it is not a parenthesis.
        """
        char, index, _, words = cursor
        after = None
        named = words.in_word or words.words
        if char == "(" and self.text.startswith(CLOSE, index + 1) and named:
            words.end_word()
            self.construct("definition", words.command_start)
            words.words.clear()
            after = index + 2
        elif char in PARENTHESES:
            words.end_word()
            after = index + 1
        return after

    def emit(
        self, words: list[str], start: int, separator: str, depth: int
    ) -> None:
        """Record a finished command, or the construct it opens.

        Args:
            words: The words of the command.
            start: Where the command starts in the text.
            separator: What came before the command.
            depth: The level of substitution.
        """
        line, column = self.position(start)
        first = words[0]
        if first in WHOLE_CONSTRUCTS:
            self.construct(first, start)
            return
        rest = list(words)
        while rest and rest[0] in PREFIX_WORDS:
            if rest[0] in OPENERS:
                self.construct(rest[0], start)
            rest.pop(0)
        if rest and rest[0] not in CLOSING_WORDS:
            self.commands.append(
                ShellCommand(tuple(rest), line, column, separator, depth)
            )


def tokenise(
    text: str,
    position: Callable[[int], tuple[int, int]],
    checkpoint: Callable[[], None],
) -> ShellText:
    """Split a text of shell into commands, constructs and openers.

    Args:
        text: The text.
        position: Gives the file place of an offset in the text.
        checkpoint: Called at each command, so the time limit is read.

    Returns:
        The shell text.
    """
    scanner = Scanner(text, position, checkpoint)
    scanner.scan(0, 0, None)
    # An inner command is found before the command that holds it. They
    # are reported in the order they are written.
    commands = sorted(
        scanner.commands, key=lambda command: (command.line, command.column)
    )
    return ShellText(
        tuple(commands), tuple(scanner.constructs), tuple(scanner.markers)
    )
