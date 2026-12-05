# python-kind: library
"""ARR: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = [
    "DECLARERS",
    "array_words",
    "declared_as_array",
    "mapfile_target",
    "_MAPFILE",
    "_READARRAY",
    "_READONLY",
    "_PARAM",
    "_DASH",
    "_SIMPLE",
]

import re

from bashcheck.commands import command_name, literal
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.statements import assignment_words


_PLAIN_NAME = re.compile(r"[A-Za-z_]\w*")

_MAPFILE = "mapfile"

_READARRAY = "readarray"

_READONLY = "readonly"

_PARAM = "param"

_DASH = "-"

_SIMPLE = "simple"

DECLARERS = ("local", "declare", "typeset", _READONLY, "export")


def array_words(node: Node) -> list[Word]:
    """The words of a statement that assign an array.

    The words of a statement that assign an array: `name=(...)` and
    `name+=(...)`.

    Args:
        node: The statement.

    Returns:
        The `name=(...)` and `name+=(...)` words.
    """
    return [
        word
        for word in assignment_words(node)
        if any(part.kind == "array" for part in word.parts)
    ]


def declared_as_array(node: Node) -> set[str]:
    """Names a declaration command declares as arrays.

    Names a declaration command declares as arrays (`local -a x`,
    `declare -A y=()`).

    Args:
        node: The statement.

    Returns:
        The names, empty when none is declared as an array.
    """
    if node.kind != _SIMPLE or command_name(node) not in DECLARERS:
        return set()
    if not _has_array_flag(node):
        return set()
    return _declared_names(node)


def _has_array_flag(node: Node) -> bool:
    flags = [
        literal(word) or ""
        for word in node.words_[1:]
        if (literal(word) or "").startswith(_DASH)
    ]
    return any(set(flag[1:]) & {"a", "A"} for flag in flags)


def _declared_names(node: Node) -> set[str]:
    """The names a command declares, each without its `=value`.

    Args:
        node: The statement.

    Returns:
        The names.
    """
    names = set()
    for word in node.words_[1:]:
        text = literal(word) if "=" not in word.text else word.text
        if text and not text.startswith(_DASH):
            names.add(text.split("=", 1)[0])
    return names


def mapfile_target(node: Node) -> Word | None:
    """The array a `mapfile` or `readarray` call fills.

    The array a `mapfile` or `readarray` call fills: its last plain-name
    argument, or None.

    Args:
        node: The call.

    Returns:
        Its last plain-name argument, or None.
    """
    plain = [
        word
        for word in node.words_[1:]
        if _PLAIN_NAME.fullmatch(literal(word) or "")
    ]
    return plain[-1] if plain else None
