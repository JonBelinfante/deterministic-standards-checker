# python-kind: library
"""Facts about statements and words that several rules need.

They say where a statement sits and what a word assigns or expands.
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

from bashcheck.commands import DECLARATIONS, literal
from bashcheck.outline import Node, Part, Word

_ASSIGNED = re.compile(
    r"""
    ^([A-Za-z_][A-Za-z0-9_]*)    # the name
    (\[[^\]]*\])?                 # an array index
    (\+?)=                        # `=` or `+=`
    """,
    re.VERBOSE,
)
_DASH = "-"
_SIMPLE = "simple"
_READ = "read"
_PARAM_NAME = re.compile(r"^\$\{?[#!]?([A-Za-z_][A-Za-z0-9_]*)")


def iter_parts(parts: list[Part]) -> Iterator[Part]:
    """Walk every part of a word and every part nested inside it.

    Quotes, expansions and arrays are entered. A command inside `$( )`
    is not: its commands are statements of their own.

    Args:
        parts: The parts of a word.

    Yields:
        Each part.
    """
    for part in parts:
        yield part
        if part.kind in ("dq", "param", "arith") and part.inner:
            yield from iter_parts(part.inner)
        elif part.kind == "array":
            for word in part.inner:
                yield from iter_parts(word.parts)


def expansions(word: Word) -> list[Part]:
    """Find the parameter expansions in a word.

    Such are `$x`, `${x:-y}` and `"${x}"`.

    Args:
        word: The word.

    Returns:
        The expansions, outermost and nested.
    """
    return [part for part in iter_parts(word.parts) if part.kind == "param"]


def param_name(part: Part) -> str | None:
    """Name the variable that a parameter expansion reads.

    Args:
        part: A parameter expansion.

    Returns:
        `x` for `${x:-1}` and `$x`; None for `$1`, `$@` and `${#}`.
    """
    found = _PARAM_NAME.match(part.text)
    return found.group(1) if found else None


def assigned_name(word: Word) -> str | None:
    """Name the variable that a word assigns.

    Args:
        word: The word.

    Returns:
        `x` for `x=1`, `x+=(a)` or `x[2]=1`; None if the word is not an
        assignment.
    """
    found = _ASSIGNED.match(word.text)
    return found.group(1) if found else None


def assignment_words(node: Node) -> list[Word]:
    """Find the assignment words of a simple command.

    They are its prefix assignments and the `name=value` words after a
    declaration command (`local x=1`).

    Args:
        node: The statement.

    Returns:
        The words.
    """
    if node.kind != _SIMPLE:
        return []
    words = list(node.assigns)
    if node.words_ and node.words_[0].text in DECLARATIONS:
        words += [word for word in node.words_[1:] if assigned_name(word)]
    return words


def has_command_substitution(word: Word) -> bool:
    """Say whether a word holds a command substitution.

    Args:
        word: The word.

    Returns:
        True if it does.
    """
    return any(
        part.kind in ("cmdsub", "backtick") for part in iter_parts(word.parts)
    )


def enclosing_simple(node: Node) -> Node | None:
    """Find the simple command whose word holds a node.

    Such a node is a command inside `$( )`.

    Args:
        node: The statement.

    Returns:
        The command, or None.
    """
    ancestor = node.parent
    while ancestor is not None:
        if ancestor.kind == _SIMPLE:
            return ancestor
        ancestor = ancestor.parent
    return None


def sibling_list(node: Node) -> list[Node]:
    """Find the list of statements that a node is a member of.

    Args:
        node: The statement.

    Returns:
        The list.
    """
    if node.parent is None:
        return [node]
    for lst in node.parent.body_lists():
        if any(item is node for item in lst):
            return lst
    return [node]


def next_statement(node: Node) -> Node | None:
    """Find the statement after a node in its list.

    Args:
        node: The statement.

    Returns:
        The statement, or None if the node is last.
    """
    lst = sibling_list(node)
    index = [item is node for item in lst].index(
        True
    )  # sibling_list always holds the node
    return lst[index + 1] if index + 1 < len(lst) else None


def function_body(fn: Node) -> list[Node]:
    """Give the statements directly in a function's body.

    Args:
        fn: The function.

    Returns:
        The statements.
    """
    body = fn.body_node
    return (
        list(body.body)
        if body is not None and body.kind in ("group", "subshell")
        else [body]
    )


def after_locals(statements: list[Node]) -> list[Node]:
    """Take off the leading `local` declarations.

    Args:
        statements: The statements of a body.

    Returns:
        The statements that are left.
    """
    index = 0
    while (
        index < len(statements)
        and statements[index].kind == _SIMPLE
        and statements[index].words_
        and statements[index].words_[0].text == "local"
    ):
        index += 1
    return statements[index:]


def words_of(node: Node) -> list[str]:
    """Give the text of a simple command's words.

    Args:
        node: The statement.

    Returns:
        The texts, or an empty list for another statement.
    """
    return [word.text for word in node.words_] if node.kind == _SIMPLE else []


def enclosing_function(node: Node) -> str | None:
    """Name the function that a node is in.

    Args:
        node: The statement.

    Returns:
        The name, or None at the top level.
    """
    ancestor = node.parent
    while ancestor is not None:
        if ancestor.kind == "function":
            return ancestor.name
        ancestor = ancestor.parent
    return None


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
