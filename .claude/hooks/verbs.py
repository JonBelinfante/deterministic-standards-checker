#!/usr/bin/env python3
# python-kind: script
"""Find an outward action in a shell command, by its verb.

This is part of the hook guard.py, and is loaded by it. It reads the
verb of each command in a line, not words anywhere in it: `release` in
a path, a pattern or a file name is not a release, and `git -C dir push`
is a push. It imports nothing but the standard library.

Usage:
    python3 -B .claude/hooks/verbs.py 'COMMAND'

Exit codes:
    0  the command has no outward action.
    1  the command has an outward action.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
import re
import sys

SEPARATORS = ";&|\n()`"
WRAPPERS = frozenset({
    "env", "command", "builtin", "exec", "sudo", "time", "nohup", "nice",
    "xargs", "timeout", "{", "}", "!", "if", "then", "else", "elif", "do",
    "while", "until",
})
SHELLS = frozenset({"sh", "bash", "zsh", "eval"})
GIT_OUTWARD = frozenset({"tag", "push", "merge", "commit"})
GH_OUTWARD = frozenset({"pr", "release", "api", "workflow"})
DASH_C = "-c"
DASH_BIG_C = "-C"
DASH_M = "-m"
DASH_W = "-W"
GIT_VALUED = frozenset({
    DASH_BIG_C, DASH_C, "--git-dir", "--work-tree", "--namespace",
    "--exec-path",
})
GH_VALUED = frozenset({"-R", "--repo"})
MAKE_VALUED = frozenset({
    DASH_BIG_C, "-f", "-I", "-j", "-o", DASH_W, "--directory", "--file",
})
MAKE_OUTWARD = frozenset({"ship-release", "plugin-install"})
RELEASE = "release"
DRY_RUN = "--dry-run"
OUTWARD_MODULES = frozenset({"ship_release", "plugin_install", "ship"})
DASH = "-"
DOT = "."
PYTHON = "python3"
PYTHON_VALUED = frozenset({DASH_W, "-X", DASH_C})
NUMBER = re.compile(r"^[0-9]+[smhd]?$")
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
PYTHON_NAME = re.compile(r"^python[0-9.]*$")
TOOLS = "tools"
SPACE = " "
SINGLE = "'"
DOUBLE = '"'


class _Reader:
    """Splits a command line into the words of each simple command.

    Attributes:
        found: The words of each command read so far.
        word: The characters of the word being read.
        quote: The quote that is open, or nothing.
        started: Whether a word has begun, so that "" is a word.
        resume: Whether a command substitution is open inside a double
            quote, so that the quote goes on after it.
    """

    def __init__(self) -> None:
        self.found: list[list[str]] = [[]]
        self.word: list[str] = []
        self.quote = ""
        self.started = False
        self.resume = False

    def end_word(self) -> None:
        """Close the word being read, if there is one."""
        if self.started:
            self.found[-1].append("".join(self.word))
        self.word.clear()
        self.started = False

    def feed(self, char: str) -> None:
        """Read one character.

        Args:
            char: The character.
        """
        if self.quote:
            self._quoted(char)
        elif self.resume and char in ")`":
            # The substitution ends, and the double quote goes on.
            self.end_word()
            self.found.append([])
            self.quote, self.resume = DOUBLE, False
        elif char in (SINGLE, DOUBLE):
            self.quote, self.started = char, True
        elif char in SEPARATORS or char.isspace():
            self.end_word()
            if char in SEPARATORS:
                self.found.append([])
        else:
            self.word.append(char)
            self.started = True

    def _quoted(self, char: str) -> None:
        if char == self.quote:
            self.quote = ""
        elif char == "`" and self.quote == DOUBLE:
            # A command substitution inside double quotes runs.
            self.end_word()
            self.found.append([])
            self.quote, self.resume = "", True
        else:
            self.word.append(char)


def _segments(command: str) -> list[list[str]]:
    reader = _Reader()
    for char in command.replace("$(", "`"):
        reader.feed(char)
    if reader.quote:
        message = "an unclosed quote"
        raise ValueError(message)
    reader.end_word()
    return [words for words in reader.found if words]


def _verb_start(words: list[str]) -> int:
    # Past assignments, options and wrappers such as env.
    index = 0
    while index < len(words):
        word = words[index]
        skipped = (
            ASSIGNMENT.match(word) or word.startswith(DASH)
            or NUMBER.match(word) or Path(word).name in WRAPPERS
        )
        if not skipped:
            break
        index += 1
    return index


def _operands(words: list[str], valued: frozenset[str]) -> list[str]:
    # The words that are not options or the values of options.
    found: list[str] = []
    skip = False
    for word in words:
        if skip:
            skip = False
        elif word in valued:
            skip = True
        elif not word.startswith(DASH):
            found.append(word)
    return found


def _git_outward(words: list[str]) -> bool:
    first = _operands(words, GIT_VALUED)[:1]
    return bool(first) and first[0] in GIT_OUTWARD


def _gh_outward(words: list[str]) -> bool:
    first = _operands(words, GH_VALUED)[:1]
    return bool(first) and first[0] in GH_OUTWARD


def _make_outward(words: list[str]) -> bool:
    targets = [
        word for word in _operands(words, MAKE_VALUED)
        if not ASSIGNMENT.match(word)
    ]
    if MAKE_OUTWARD.intersection(targets):
        return True
    dry = any(word.endswith(DRY_RUN) for word in words)
    return RELEASE in targets and not dry


def _last_two(parts: Sequence[str]) -> str:
    return DOT.join(parts[-2:])


def _module_of(words: list[str]) -> str:
    # The module or script a Python command runs, as its last two parts.
    # An option after the script belongs to the script.
    args = iter(words[1:])
    for word in args:
        if word == DASH_M:
            return _last_two(next(args, "").split(DOT))
        if word in PYTHON_VALUED:
            next(args, None)
        elif not word.startswith(DASH):
            return _last_two(Path(word).with_suffix("").parts)
    return ""


def _python_outward(words: list[str]) -> bool:
    last = _module_of(words)
    folder, _, name = last.rpartition(DOT)
    if folder != TOOLS:
        return False
    if name in OUTWARD_MODULES:
        return True
    return name == RELEASE and DRY_RUN not in words


def _outward_one(words: list[str]) -> bool:
    words = words[_verb_start(words):]
    name = Path(words[0]).name if words else ""
    checks = {
        "git": _git_outward, "gh": _gh_outward, "make": _make_outward,
        **dict.fromkeys(SHELLS, _outward_shell),
    }
    check = checks.get(name)
    if check:
        found = check(words[1:])
    else:
        # A script run by its own path, such as ./tools/release.py.
        found = bool(words) and _python_outward(
            words if PYTHON_NAME.match(name) else [PYTHON, words[0]]
        )
    return found


def _outward_shell(words: list[str]) -> bool:
    # sh -c "git push": the command is the text after -c.
    return outward(SPACE.join(words))


def outward(command: str) -> bool:
    """Say whether a command line does something outward.

    Args:
        command: The text of the command line.

    Returns:
        True if one of its commands tags, pushes, merges, commits,
        releases or installs.

    Raises:
        ValueError: If a quote is not closed, so it cannot be read.
    """
    return any(_outward_one(words) for words in _segments(command))


def main(argv: list[str] | None = None) -> int:
    """Say by the exit code whether a command is outward.

    Args:
        argv: The arguments after the program name: the command.

    Returns:
        1 if the command has an outward action, otherwise 0.
    """
    given = sys.argv[1:] if argv is None else argv
    return int(outward(SPACE.join(given)))


if __name__ == "__main__":
    sys.exit(main())
