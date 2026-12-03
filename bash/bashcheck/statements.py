# python-kind: library
"""Facts about statements and words that several rules need: where a
statement sits, what a word assigns or expands.

Nothing here judges. The rules do that.
"""
from __future__ import annotations

__all__ = [
    "Write",
    "after_locals",
    "assigned_name",
    "assignment_words",
    "enclosing_function",
    "enclosing_simple",
    "expansions",
    "function_body",
    "has_command_substitution",
    "iter_parts",
    "next_statement",
    "param_name",
    "sibling_list",
    "words_of",
    "writes",
]

import re
from typing import Iterator

from bashcheck.commands import literal
from bashcheck.outline import Node, Part, Word

_ASSIGNED = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)(\[[^\]]*\])?(\+?)=")
_PARAM_NAME = re.compile(r"^\$\{?[#!]?([A-Za-z_][A-Za-z0-9_]*)")


def iter_parts(parts) -> Iterator[Part]:
    """Every part of a word, and every part nested inside quotes,
    expansions and arrays. A command inside `$( )` is not entered: its
    commands are statements of their own."""
    for part in parts:
        yield part
        if part.kind in ("dq", "param", "arith") and part.inner:
            yield from iter_parts(part.inner)
        elif part.kind == "array":
            for word in part.inner:
                yield from iter_parts(word.parts)


def expansions(word: Word) -> list[Part]:
    """The parameter expansions in a word (`$x`, `${x:-y}`, `"${x}"`), outermost and nested."""
    return [part for part in iter_parts(word.parts) if part.kind == "param"]


def param_name(part: Part) -> str | None:
    """The variable a parameter expansion reads: `x` for `${x:-1}` and `$x`; None for `$1`, `$@`, `${#}`."""
    found = _PARAM_NAME.match(part.text)
    return found.group(1) if found else None


def assigned_name(word: Word) -> str | None:
    """`x` for the word `x=1`, `x+=(a)` or `x[2]=1`; None if the word is not an assignment."""
    found = _ASSIGNED.match(word.text)
    return found.group(1) if found else None


def assignment_words(node: Node) -> list[Word]:
    """The assignment words of a simple command: its prefix assignments and
    the `name=value` words after a declaration command (`local x=1`)."""
    if node.kind != "simple":
        return []
    words = list(node.assigns)
    if node.words_ and node.words_[0].text in (
        "local",
        "declare",
        "typeset",
        "readonly",
        "export",
    ):
        words += [word for word in node.words_[1:] if assigned_name(word)]
    return words


def has_command_substitution(word: Word) -> bool:
    return any(
        part.kind in ("cmdsub", "backtick") for part in iter_parts(word.parts)
    )


def enclosing_simple(node: Node) -> Node | None:
    """The simple command whose word this node is inside (a command inside `$( )`), or None."""
    ancestor = node.parent
    while ancestor is not None:
        if ancestor.kind == "simple":
            return ancestor
        ancestor = ancestor.parent
    return None


def sibling_list(node: Node) -> list[Node]:
    """The list of statements this node is a member of."""
    if node.parent is None:
        return [node]
    for lst in node.parent.body_lists():
        if any(item is node for item in lst):
            return lst
    return [node]


def next_statement(node: Node) -> Node | None:
    lst = sibling_list(node)
    index = [item is node for item in lst].index(
        True
    )  # sibling_list always holds the node
    return lst[index + 1] if index + 1 < len(lst) else None


def function_body(fn: Node) -> list[Node]:
    """The statements directly in a function's body."""
    body = fn.body_node
    return (
        list(body.body)
        if body is not None and body.kind in ("group", "subshell")
        else [body]
    )


def after_locals(statements: list[Node]) -> list[Node]:
    """The statements left when the leading `local` declarations are taken off."""
    index = 0
    while (
        index < len(statements)
        and statements[index].kind == "simple"
        and statements[index].words_
        and statements[index].words_[0].text == "local"
    ):
        index += 1
    return statements[index:]


def words_of(node: Node) -> list[str]:
    """The text of a simple command's words."""
    return [word.text for word in node.words_] if node.kind == "simple" else []


def enclosing_function(node: Node) -> str | None:
    """The name of the function this node is in, or None at the top level."""
    ancestor = node.parent
    while ancestor is not None:
        if ancestor.kind == "function":
            return ancestor.name
        ancestor = ancestor.parent
    return None


class Write:
    """One place a statement sets a variable: its name, where, and by what
    (`assign`, `prefix`, `local`, `declare`, `readonly`, `export`,
    `for`, `read`, `mapfile`, `printf`, `getopts`)."""

    __slots__ = ("name", "line", "col", "how")

    def __init__(self, name: str, line: int, col: int, how: str) -> None:
        self.name, self.line, self.col, self.how = name, line, col, how


_READ_VALUE_OPTIONS = set("dnNptui")
_MAPFILE_VALUE_OPTIONS = set("dnOsuCc")
_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def writes(node: Node) -> list[Write]:
    """The variables this statement sets (not those set inside commands nested in its words)."""
    if node.kind in ("for", "select"):
        return (
            [Write(node.var, node.line, node.col, "for")] if node.var else []
        )
    if node.kind != "simple":
        return []
    out: list[Write] = []
    prefix = bool(node.words_)
    for word in node.assigns:
        out.append(
            Write(
                assigned_name(word),
                word.line,
                word.col,
                "prefix" if prefix else "assign",
            )
        )
    if node.words_:
        out += _command_writes(literal(node.words_[0]) or "", node.words_[1:])
    return out


def _command_writes(command: str, args: list[Word]) -> list[Write]:
    """The variables set by a builtin that takes their names as arguments."""
    if command in ("local", "declare", "typeset", "readonly", "export"):
        return _declaration_writes(command, args)
    if command == "read":
        return _read_writes(args)
    if command in ("mapfile", "readarray"):
        return _mapfile_writes(args)
    if command == "printf":
        return _printf_writes(args)
    if command == "getopts":
        return _getopts_writes(args)
    return []


def _declaration_writes(command: str, args: list[Word]) -> list[Write]:
    """`local x`, `declare -r y=1`, `export z`: each name that is not an option."""
    out: list[Write] = []
    for word in args:
        text = literal(word) if "=" not in word.text else word.text
        if not text or text.startswith("-"):
            continue
        name = text.split("=", 1)[0].split("+", 1)[0]
        if _NAME.match(name):
            out.append(Write(name, word.line, word.col, command))
    return out


def _read_writes(args: list[Word]) -> list[Write]:
    """`read -r a b`: each plain name, skipping options and the value that follows an option that takes one."""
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


def _read_item(text: str, word: Word, args: list[Word]) -> tuple:
    """(the variable this `read` argument sets, or None; whether the next argument is an option's value)."""
    if text.startswith("-") and text != "-":
        name_word = _array_name_after_a(text, word, args)
        if name_word is not None:
            return (
                Write(
                    literal(name_word), name_word.line, name_word.col, "read"
                ),
                True,
            )
        return None, bool(text[1:] and text[-1] in _READ_VALUE_OPTIONS)
    if _NAME.match(text):
        return Write(text, word.line, word.col, "read"), False
    return None, False


def _array_name_after_a(
    option: str, word: Word, args: list[Word]
) -> Word | None:
    """For `read -a name`: the word that names the array, when `option` ends in `a` and a plain name follows."""
    letters = option[1:]
    if not letters or letters[-1] in _READ_VALUE_OPTIONS or letters[-1] != "a":
        return None
    at = args.index(word) + 1
    following = args[at] if at < len(args) else None
    name = literal(following) if following is not None else None
    return following if name and _NAME.match(name) else None


def _mapfile_writes(args: list[Word]) -> list[Write]:
    """`mapfile -t lines`: the last plain name is the array that is filled."""
    skip = False
    names = []
    for word in args:
        text = literal(word)
        if skip:
            skip = False
        elif text is not None and text.startswith("-"):
            skip = text[-1] in _MAPFILE_VALUE_OPTIONS
        elif text is not None and _NAME.match(text):
            names.append(word)
    if not names:
        return []
    return [
        Write(literal(names[-1]), names[-1].line, names[-1].col, "mapfile")
    ]


def _printf_writes(args: list[Word]) -> list[Write]:
    """`printf -v name ...`; `name[i]` sets `name`."""
    if not (args and literal(args[0]) == "-v" and len(args) > 1):
        return []
    name = literal(args[1])
    if name and _NAME.match(name.split("[", 1)[0]):
        return [
            Write(name.split("[", 1)[0], args[1].line, args[1].col, "printf")
        ]
    return []


def _getopts_writes(args: list[Word]) -> list[Write]:
    """`getopts spec name`: `name` is set on each pass."""
    if len(args) < 2:
        return []
    name = literal(args[1])
    if name and _NAME.match(name):
        return [Write(name, args[1].line, args[1].col, "getopts")]
    return []
