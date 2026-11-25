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
        words: List[str] = []
        parts: List[str] = []
        in_word = False
        word_start = 0
        command_start = -1
        separator = ""

        def add(piece: str, offset: int) -> None:
            nonlocal in_word, word_start, command_start
            if not in_word:
                in_word = True
                word_start = offset
                if not words:
                    command_start = offset
            parts.append(piece)

        def end_word() -> None:
            nonlocal in_word
            if in_word:
                words.append("".join(parts))
                parts.clear()
                in_word = False

        def end_command(next_separator: str) -> None:
            nonlocal separator, command_start
            end_word()
            if words:
                self.checkpoint()
                self.emit(words, command_start, separator, depth)
                words.clear()
            separator = next_separator

        i = start
        while i < n:
            c = text[i]
            if c == closer:
                end_command("")
                return i + 1
            if c == "\\":
                if i + 1 < n:
                    add(text[i + 1], i)
                i += 2
            elif c in SPACE:
                end_word()
                i += 1
            elif c == "#" and not in_word:
                while i < n and text[i] != "\n":
                    i += 1
            elif c == "'":
                end = text.find("'", i + 1)
                end = n if end < 0 else end
                add(text[i + 1:end], i)
                i = end + 1
            elif c == '"':
                add("", i)
                i = self.double_quoted(i + 1, depth, parts)
            elif c == "$" and text.startswith("$((", i):
                i = self.arithmetic(i, add)
            elif c == "$" and text.startswith("$(", i):
                i = self.substitute(i, i + 2, depth, ")", add)
            elif c == "`":
                i = self.substitute(i, i + 1, depth, "`", add)
            elif c in "<>" and text.startswith("(", i + 1):
                i = self.substitute(i, i + 2, depth, ")", add)
            elif c == "<" and text.startswith("<<<", i):
                add("<<<", i)
                i += 3
            elif c == "<" and text.startswith("<<", i):
                i = self.heredoc_marker(i, depth)
            elif c == "&" and in_word and i > 0 and text[i - 1] in "<>":
                add(c, i)
                i += 1
            elif c == "&" and text.startswith("&&", i):
                end_command("&&")
                i += 2
            elif c == "|" and text.startswith("||", i):
                end_command("||")
                i += 2
            elif c == "|":
                end_command("|")
                i += 2 if text.startswith("|&", i) else 1
            elif c in OPERATOR_STARTS:
                end_command(c)
                i += 1
            elif c == "(" and text.startswith(")", i + 1) and (in_word or words):
                end_word()
                self.construct("definition", command_start)
                words.clear()
                i += 2
            elif c in "()":
                end_word()
                i += 1
            else:
                add(c, i)
                i += 1
        end_command("")
        return n

    def double_quoted(self, start: int, depth: int, parts: List[str]) -> int:
        """Read a double-quoted string, nested substitutions included. Returns the index after the closing quote."""
        text = self.text
        n = len(text)
        i = start
        while i < n:
            c = text[i]
            if c == '"':
                return i + 1
            if c == "\\" and i + 1 < n:
                parts.append(text[i + 1])
                i += 2
            elif c == "$" and text.startswith("$((", i):
                i = self.arithmetic(i, lambda piece, offset: parts.append(piece))
            elif c == "$" and text.startswith("$(", i):
                i = self.substitute(i, i + 2, depth, ")", lambda piece, offset: parts.append(piece))
            elif c == "`":
                i = self.substitute(i, i + 1, depth, "`", lambda piece, offset: parts.append(piece))
            else:
                parts.append(c)
                i += 1
        return n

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
        quoted = i < n and text[i] in "'\""
        if quoted:
            end = text.find(text[i], i + 1)
            if end < 0:
                return n
            delimiter, i = text[i + 1:end], end + 1
        else:
            end = i
            while end < n and text[end] not in SPACE + OPERATOR_STARTS + "()<>":
                end += 1
            delimiter, i = text[i:end], end
        if delimiter and depth == 0:
            line, column = self.position(start)
            self.markers.append(Marker(delimiter, quoted, strip_tabs, line, column))
        return i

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
        elif c == "'":
            end = text.find("'", i + 1)
            end = n if end < 0 else end
            word.append(text[i + 1:end])
            started = True
            i = end + 1
        elif c == '"':
            started = True
            i += 1
            while i < n and text[i] != '"':
                if text[i] == "\\" and i + 1 < n:
                    i += 1
                word.append(text[i])
                i += 1
            i += 1
        else:
            word.append(c)
            started = True
            i += 1
    if started:
        words.append("".join(word))
    return words
