"""A tokeniser for the shell of a RUN, not an interpreter (decision 005; design 4.8).

It splits text into simple commands at `&&`, `||`, `;`, `|`, `&` and newlines, reads quotes, `$(...)` and backticks, and
records the constructs the standard names and any here-document opener. It never expands, evaluates or sources anything.
The contents of `$(...)` and backticks are scanned too, so nothing hides inside one.
"""
from typing import Callable, List, Optional, Tuple

from ..standard import NESTING_LIMIT
from .errors import ParseError
from .tree import Construct, Marker, ShellCommand, ShellText

SPACE = " \t"
OPERATOR_STARTS = ";&|\n"
# Words that open or close a compound command; they are not commands themselves.
PREFIX_WORDS = ("if", "while", "until", "then", "else", "elif", "do", "!", "time", "{")
CLOSING_WORDS = ("fi", "done", "esac", "}")
WHOLE_CONSTRUCTS = ("for", "case", "function")


class _Words:
    """The words of the command being read, and where it started."""

    def __init__(self, scanner: "_Scanner", depth: int) -> None:
        self.scanner = scanner
        self.depth = depth
        self.words: List[str] = []
        self.parts: List[str] = []
        self.in_word = False
        self.command_start = -1
        self.separator = ""

    def add(self, piece: str, offset: int) -> None:
        if not self.in_word:
            self.in_word = True
            if not self.words:
                self.command_start = offset
        self.parts.append(piece)

    def end_word(self) -> None:
        if self.in_word:
            self.words.append("".join(self.parts))
            self.parts.clear()
            self.in_word = False

    def end_command(self, next_separator: str) -> None:
        self.end_word()
        if self.words:
            self.scanner.checkpoint()
            self.scanner.emit(self.words, self.command_start, self.separator, self.depth)
            self.words.clear()
        self.separator = next_separator


class _Scanner:
    def __init__(self, text: str, position: Callable[[int], Tuple[int, int]], checkpoint: Callable[[], None]) -> None:
        self.text = text
        self.position = position
        self.checkpoint = checkpoint
        self.commands: List[ShellCommand] = []
        self.constructs: List[Construct] = []
        self.markers: List[Marker] = []

    def construct(self, name: str, offset: int) -> None:
        line, column = self.position(offset)
        self.constructs.append(Construct(name, line, column))

    def scan(self, start: int, depth: int, closer: Optional[str]) -> int:
        """Scan from `start` until `closer` (or the end). Returns the index just after the closer."""
        text = self.text
        n = len(text)
        words = _Words(self, depth)
        i = start
        while i < n:
            c = text[i]
            if c == closer:
                words.end_command("")
                return i + 1
            i = self.step(c, i, depth, words)
        words.end_command("")
        return n

    def step(self, c: str, i: int, depth: int, words: "_Words") -> int:
        """Read what starts with the character `c` at `i`; returns the index after it. Each reader answers None when `c`
        is not what it reads, and the order is the order the shell reads in."""
        for read in (self.blank, self.comment, self.quote, self.expansion, self.redirection, self.descriptor,
                     self.list_operator, self.separator, self.parenthesis):
            after = read(c, i, depth, words)
            if after is not None:
                return after
        words.add(c, i)
        return i + 1

    def blank(self, c: str, i: int, depth: int, words: "_Words") -> Optional[int]:
        """A backslash (it takes the next character) or a space (it ends the word)."""
        if c == "\\":
            if i + 1 < len(self.text):
                words.add(self.text[i + 1], i)
            return i + 2
        if c in SPACE:
            words.end_word()
            return i + 1
        return None

    def comment(self, c: str, i: int, depth: int, words: "_Words") -> Optional[int]:
        """A `#` that starts a word comments out the rest of the line."""
        if c == "#" and not words.in_word:
            n = len(self.text)
            while i < n and self.text[i] != "\n":
                i += 1
            return i
        return None

    def quote(self, c: str, i: int, depth: int, words: "_Words") -> Optional[int]:
        """A single-quoted or a double-quoted string, one piece of a word."""
        if c == "'":
            end = self.text.find("'", i + 1)
            end = len(self.text) if end < 0 else end
            words.add(self.text[i + 1:end], i)
            return end + 1
        if c == '"':
            words.add("", i)
            return self.double_quoted(i + 1, depth, words.parts)
        return None

    def expansion(self, c: str, i: int, depth: int, words: "_Words") -> Optional[int]:
        """`$(( ))`, `$( )`, backticks and process substitution, which are scanned as commands of their own."""
        text = self.text
        if c == "$" and text.startswith("$((", i):
            return self.arithmetic(i, words.add)
        if c == "$" and text.startswith("$(", i):
            return self.substitute(i, i + 2, depth, ")", words.add)
        if c == "`":
            return self.substitute(i, i + 1, depth, "`", words.add)
        if c in "<>" and text.startswith("(", i + 1):
            return self.substitute(i, i + 2, depth, ")", words.add)
        return None

    def redirection(self, c: str, i: int, depth: int, words: "_Words") -> Optional[int]:
        """`<<<` (a word) and `<<` (a here-document opener)."""
        if c == "<" and self.text.startswith("<<<", i):
            words.add("<<<", i)
            return i + 3
        if c == "<" and self.text.startswith("<<", i):
            return self.heredoc_marker(i, depth)
        return None

    def descriptor(self, c: str, i: int, depth: int, words: "_Words") -> Optional[int]:
        """The `&` of `2>&1` or `<&3`, inside a word after `<` or `>`."""
        if c == "&" and words.in_word and i > 0 and self.text[i - 1] in "<>":
            words.add(c, i)
            return i + 1
        return None

    def list_operator(self, c: str, i: int, depth: int, words: "_Words") -> Optional[int]:
        """`&&` and `||`."""
        if c == "&" and self.text.startswith("&&", i):
            words.end_command("&&")
            return i + 2
        if c == "|" and self.text.startswith("||", i):
            words.end_command("||")
            return i + 2
        return None

    def separator(self, c: str, i: int, depth: int, words: "_Words") -> Optional[int]:
        """`|` and `|&`, then `;`, `&` and a newline."""
        if c == "|":
            words.end_command("|")
            return i + (2 if self.text.startswith("|&", i) else 1)
        if c in OPERATOR_STARTS:
            words.end_command(c)
            return i + 1
        return None

    def parenthesis(self, c: str, i: int, depth: int, words: "_Words") -> Optional[int]:
        """`name()` is a function definition; any other `(` or `)` ends the word."""
        if c == "(" and self.text.startswith(")", i + 1) and (words.in_word or words.words):
            words.end_word()
            self.construct("definition", words.command_start)
            words.words.clear()
            return i + 2
        if c in "()":
            words.end_word()
            return i + 1
        return None

    def double_quoted(self, start: int, depth: int, parts: List[str]) -> int:
        """Read a double-quoted string, nested substitutions included. Returns the index after the closing quote."""
        text = self.text
        n = len(text)
        i = start
        while i < n:
            c = text[i]
            if c == '"':
                return i + 1
            i = self.quoted_step(c, i, depth, parts)
        return n

    def quoted_step(self, c: str, i: int, depth: int, parts: List[str]) -> int:
        """One character inside double quotes: an escape, a substitution, or itself."""
        text = self.text

        def add(piece: str, offset: int) -> None:
            parts.append(piece)

        if c == "\\" and i + 1 < len(text):
            parts.append(text[i + 1])
            return i + 2
        if c == "$" and text.startswith("$((", i):
            return self.arithmetic(i, add)
        if c == "$" and text.startswith("$(", i):
            return self.substitute(i, i + 2, depth, ")", add)
        if c == "`":
            return self.substitute(i, i + 1, depth, "`", add)
        parts.append(c)
        return i + 1

    def arithmetic(self, start: int, add: Callable[[str, int], None]) -> int:
        """Skip `$(( ... ))` as one word: arithmetic is not a command."""
        text = self.text
        level = 0
        i = start + 3
        n = len(text)
        while i < n:
            if text[i] == "(":
                level += 1
            elif text[i] == ")":
                if level == 0:
                    break
                level -= 1
            i += 1
        end = min(i + 2, n)
        add(text[start:end], start)
        return end

    def substitute(self, start: int, body: int, depth: int, closer: str, add: Callable[[str, int], None]) -> int:
        """Scan the inside of `$(...)` or backticks as commands of their own, one level deeper."""
        if depth + 1 > NESTING_LIMIT:
            line, column = self.position(start)
            raise ParseError(f"command substitution is nested more than {NESTING_LIMIT} levels", line, column)
        end = self.scan(body, depth + 1, closer)
        add(self.text[start:end], start)
        return end

    def heredoc_marker(self, start: int, depth: int) -> int:
        """Record `<<WORD`, `<<-WORD`, `<<'WORD'` or `<<"WORD"`; returns the index after it."""
        text = self.text
        n = len(text)
        self.construct("heredoc", start)
        i = start + 2
        strip_tabs = text.startswith("-", i)
        if strip_tabs:
            i += 1
        while i < n and text[i] in SPACE:
            i += 1
        read = self.delimiter(i)
        if read is None:
            return n
        delimiter, i, quoted = read
        if delimiter and depth == 0:
            line, column = self.position(start)
            self.markers.append(Marker(delimiter, quoted, strip_tabs, line, column))
        return i

    def delimiter(self, i: int) -> Optional[Tuple[str, int, bool]]:
        """(the delimiter, the index after it, whether it was quoted), or None when a quote is never closed."""
        text = self.text
        n = len(text)
        quoted = i < n and text[i] in "'\""
        if quoted:
            end = text.find(text[i], i + 1)
            if end < 0:
                return None
            return text[i + 1:end], end + 1, True
        end = i
        while end < n and text[end] not in SPACE + OPERATOR_STARTS + "()<>":
            end += 1
        return text[i:end], end, False

    def emit(self, words: List[str], start: int, separator: str, depth: int) -> None:
        line, column = self.position(start)
        first = words[0]
        if first in WHOLE_CONSTRUCTS:
            self.construct(first, start)
            return
        words = list(words)
        while words and words[0] in PREFIX_WORDS:
            if words[0] in ("if", "while", "until"):
                self.construct(words[0], start)
            words.pop(0)
        if not words or words[0] in CLOSING_WORDS:
            return
        self.commands.append(ShellCommand(tuple(words), line, column, separator, depth))


def tokenise(text: str, position: Callable[[int], Tuple[int, int]], checkpoint: Callable[[], None]) -> ShellText:
    scanner = _Scanner(text, position, checkpoint)
    scanner.scan(0, 0, None)
    # An inner command is found before the command that holds it; report them in the order they are written.
    commands = sorted(scanner.commands, key=lambda command: (command.line, command.column))
    return ShellText(tuple(commands), tuple(scanner.constructs), tuple(scanner.markers))


def split_words(text: str) -> List[str]:
    """The words of an `ENV`, `ARG`, `LABEL` or `EXPOSE` line: split at blanks, quotes and backslashes read, nothing else
    (no operators, no substitution). `A="b c" d` is two words, `A=b c` and `d`."""
    words: List[str] = []
    word: List[str] = []
    started = False
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in SPACE:
            if started:
                words.append("".join(word))
                word, started = [], False
            i += 1
        elif c == "\\" and i + 1 < n:
            word.append(text[i + 1])
            started = True
            i += 2
        elif c in "'\"":
            i, started = _quoted(text, i, word), True
        else:
            word.append(c)
            started = True
            i += 1
    if started:
        words.append("".join(word))
    return words


def _quoted(text: str, i: int, word: List[str]) -> int:
    """Add the quoted text that starts at `i`; returns the index after its closing quote."""
    return _single_quoted(text, i, word) if text[i] == "'" else _double_quoted_text(text, i + 1, word)


def _single_quoted(text: str, i: int, word: List[str]) -> int:
    """Add what is inside single quotes to the word; returns the index after the closing quote."""
    end = text.find("'", i + 1)
    end = len(text) if end < 0 else end
    word.append(text[i + 1:end])
    return end + 1


def _double_quoted_text(text: str, i: int, word: List[str]) -> int:
    """Add what is inside double quotes (a backslash takes the next character); `i` is just after the opening quote."""
    n = len(text)
    while i < n and text[i] != '"':
        if text[i] == "\\" and i + 1 < n:
            i += 1
        word.append(text[i])
        i += 1
    return i + 1
