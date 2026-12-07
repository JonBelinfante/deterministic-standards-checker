# python-kind: library
"""Facts about statements and words that several rules need.

They say where a statement sits and what a word assigns or expands.
Nothing here judges. The rules do that.
"""
from __future__ import annotations

__all__ = [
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
]

import re
from typing import Iterator

from bashcheck.commands import DECLARATIONS
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Part, Word

_ASSIGNED = re.compile(
    r"""
    ^([A-Za-z_][A-Za-z0-9_]*)    # the name
    (\[[^\]]*\])?                 # an array index
    (\+?)=                        # `=` or `+=`
    """,
    re.VERBOSE,
)
_SIMPLE = "simple"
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
