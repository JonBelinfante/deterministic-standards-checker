# python-kind: library
"""The variables that a statement sets, which several rules need."""

from __future__ import annotations

__all__ = ["Write", "writes"]

import re

from bashcheck.commands import DECLARATIONS, literal
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.statements import assigned_name

_DASH = "-"
_READ = "read"
_SIMPLE = "simple"


class Write:
    """One place where a statement sets a variable.

    Attributes:
        name: The name of the variable.
        line: The line.
        col: The column.
        how: What sets it: `assign`, `prefix`, `local`, `declare`,
            `readonly`, `export`, `for`, `read`, `mapfile`, `printf` or
            `getopts`.
    """

    __slots__ = ("name", "line", "col", "how")

    def __init__(self, name: str, line: int, col: int, how: str) -> None:
        """Record one write.

        Args:
            name: The name of the variable.
            line: The line.
            col: The column.
            how: What sets the variable.
        """
        self.name, self.line, self.col, self.how = name, line, col, how


_READ_VALUE_OPTIONS = set("dnNptui")
_MAPFILE_VALUE_OPTIONS = set("dnOsuCc")
_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def writes(node: Node) -> list[Write]:
    """Find the variables that a statement sets.

    Those set inside commands nested in its words are not included.

    Args:
        node: The statement.

    Returns:
        The writes.
    """
    if node.kind in ("for", "select"):
        return (
            [Write(node.var, node.line, node.col, "for")] if node.var else []
        )
    if node.kind != _SIMPLE:
        return []
    how = "prefix" if node.words_ else "assign"
    out = [
        Write(assigned_name(word), word.line, word.col, how)
        for word in node.assigns
    ]
    if node.words_:
        out += _command_writes(literal(node.words_[0]) or "", node.words_[1:])
    return out


def _command_writes(command: str, args: list[Word]) -> list[Write]:
    """Find the variables set by a builtin that takes their names.

    Args:
        command: The name of the builtin.
        args: The arguments of the builtin.

    Returns:
        The writes.
    """
    found: list[Write] = []
    if command in DECLARATIONS:
        found = _declaration_writes(command, args)
    elif command == _READ:
        found = _read_writes(args)
    elif command in ("mapfile", "readarray"):
        found = _mapfile_writes(args)
    elif command == "printf":
        found = _printf_writes(args)
    elif command == "getopts":
        found = _getopts_writes(args)
    return found


def _declaration_writes(command: str, args: list[Word]) -> list[Write]:
    """Find the writes of a declaration command.

    In `local x`, `declare -r y=1` and `export z` it is each name that
    is not an option.

    Args:
        command: The name of the builtin.
        args: The arguments of the builtin.

    Returns:
        The writes.
    """
    out: list[Write] = []
    for word in args:
        text = literal(word) if "=" not in word.text else word.text
        if not text or text.startswith(_DASH):
            continue
        name = text.split("=", 1)[0].split("+", 1)[0]
        if _NAME.match(name):
            out.append(Write(name, word.line, word.col, command))
    return out


def _read_writes(args: list[Word]) -> list[Write]:
    """Find the variables that `read` fills.

    In `read -r a b` it is each plain name, skipping options and the
    value that follows an option that takes one.

    Args:
        args: The arguments of the builtin.

    Returns:
        The writes.
    """
    out: list[Write] = []
    skip = False
    for word in args:
        text = literal(word)
        if skip:
            skip = False
            continue
        if text is None:
            continue
        write, skip = _read_item(text, word, args)
        if write is not None:
            out.append(write)
    return out


def _read_item(
    text: str, word: Word, args: list[Word]
) -> tuple[Write | None, bool]:
    """Read one argument of `read`.

    Args:
        text: The text of the argument.
        word: The word of the argument.
        args: All the arguments.

    Returns:
        (the variable this argument sets, or None; whether the next
        argument is an option's value).
    """
    if text.startswith(_DASH) and text != _DASH:
        name_word = _array_name_after_a(text, word, args)
        if name_word is not None:
            return (
                Write(
                    literal(name_word), name_word.line, name_word.col, _READ
                ),
                True,
            )
        return None, bool(text[1:] and text[-1] in _READ_VALUE_OPTIONS)
    if _NAME.match(text):
        return Write(text, word.line, word.col, _READ), False
    return None, False


def _array_name_after_a(
    option: str, word: Word, args: list[Word]
) -> Word | None:
    """Find the word that names the array of `read -a name`.

    Args:
        option: The option.
        word: The word of the option.
        args: The arguments of the builtin.

    Returns:
        The word, when the option ends in `a` and a plain name follows,
        else None.
    """
    letters = option[1:]
    if not letters or letters[-1] in _READ_VALUE_OPTIONS or letters[-1] != "a":
        return None
    at = args.index(word) + 1
    following = args[at] if at < len(args) else None
    name = literal(following) if following is not None else None
    return following if name and _NAME.match(name) else None


def _mapfile_writes(args: list[Word]) -> list[Write]:
    """Find the array that `mapfile` fills.

    In `mapfile -t lines` it is the last plain name.

    Args:
        args: The arguments of the builtin.

    Returns:
        The writes.
    """
    skip = False
    names = []
    for word in args:
        text = literal(word)
        if skip:
            skip = False
        elif text is not None and text.startswith(_DASH):
            skip = text[-1] in _MAPFILE_VALUE_OPTIONS
        elif text is not None and _NAME.match(text):
            names.append(word)
    if not names:
        return []
    return [
        Write(literal(names[-1]), names[-1].line, names[-1].col, "mapfile")
    ]


def _printf_writes(args: list[Word]) -> list[Write]:
    """Find the variable that `printf -v` sets.

    `name[i]` sets `name`.

    Args:
        args: The arguments of the builtin.

    Returns:
        The writes.
    """
    if not (args and literal(args[0]) == "-v" and len(args) > 1):
        return []
    name = literal(args[1])
    if name and _NAME.match(name.split("[", 1)[0]):
        return [
            Write(name.split("[", 1)[0], args[1].line, args[1].col, "printf")
        ]
    return []


def _getopts_writes(args: list[Word]) -> list[Write]:
    """Find the variable that `getopts spec name` sets.

    Args:
        args: The arguments of the builtin.

    Returns:
        The writes.
    """
    if len(args) < 2:
        return []
    name = literal(args[1])
    if name and _NAME.match(name):
        return [Write(name, args[1].line, args[1].col, "getopts")]
    return []
