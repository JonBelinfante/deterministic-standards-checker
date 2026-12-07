# python-kind: library
"""CFG: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = [
    "DECLARERS",
    "DEFAULT_OF",
    "NAME",
    "READERS",
    "literal_defaults",
    "targets_in",
    "_DASH",
    "_LOCAL",
    "_DECLARE",
    "_TYPESET",
    "_TEST",
    "_CHECKER",
    "_FUNCTION",
    "_READONLY",
    "_SIMPLE",
]

import re

from bashcheck.commands import command_name, literal
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.statements import iter_parts


_EQUALS = "="

_DASH = "-"

_LOCAL = "local"

_DECLARE = "declare"

_TYPESET = "typeset"

_TEST = "test"

_CHECKER = "check_environment"

_FUNCTION = "function"

_READONLY = "readonly"

_SIMPLE = "simple"

DEFAULT_OF = re.compile(
    r"""
    ^\$\{[A-Za-z_][A-Za-z0-9_]*    # `${name`
    :?[-=+?]                       # the operator that takes a default
    (.*)                           # the default
    \}$
    """,
    re.VERBOSE | re.S,
)


def literal_defaults(word: Word) -> list[str]:
    """The fixed text a value can take.

    The fixed text a value can take: the whole value when it has no
    expansion, and the default of each `${name:-default}` that is plain
    text.

    Args:
        word: The word.

    Returns:
        The whole value when it has no expansion, and each plain
        default.
    """
    out = []
    static = word.static_value()
    if static is not None:
        out.append(
            static.split(_EQUALS, 1)[1] if _EQUALS in static else static
        )
    for part in iter_parts(word.parts):
        if part.kind == "param":
            match = DEFAULT_OF.match(part.text)
            if (
                match
                and "$" not in match.group(1)
                and "`" not in match.group(1)
            ):
                out.append(match.group(1))
    return out


def targets_in(node: Node) -> set[str]:
    """Names a statement sets other than by `name=value`.

    Names a statement sets other than by `name=value`: loop variables,
    `local`/`declare` names and the targets of `read`, `mapfile` and
    `getopts`.

    Args:
        node: The statement.

    Returns:
        Loop variables, declared names and the targets of reads.
    """
    names: set[str] = set()
    for sub in node.walk():
        if sub.kind in ("for", "select") and sub.var:
            names.add(sub.var)
        if sub.kind == _SIMPLE:
            names |= _command_targets(sub)
    return names


DECLARERS = (_LOCAL, _DECLARE, _TYPESET, _READONLY)

READERS = ("read", "mapfile", "readarray", "getopts")

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _command_targets(sub: Node) -> set[str]:
    """The names one simple command sets.

    The names one simple command sets: what `local`/`declare` declare,
    or what `read`/`mapfile`/`getopts` fill.

    Args:
        sub: The simple command.

    Returns:
        The names it declares or fills.
    """
    cmd = command_name(sub)
    if cmd in DECLARERS:
        return _declared_names(sub)
    if cmd in READERS:
        return _read_names(sub)
    return set()


def _declared_names(sub: Node) -> set[str]:
    texts = [literal(word) for word in sub.words_[1:]]
    return {
        text.split(_EQUALS, 1)[0]
        for text in texts
        if text and not text.startswith(_DASH)
    }


def _read_names(sub: Node) -> set[str]:
    texts = [literal(word) for word in sub.words_[1:]]
    return {text for text in texts if text and NAME.fullmatch(text)}
