# python-kind: library
"""Interpolation references in a value (F-2; design 4.4).

The forms are `${NAME}`, `${NAME:-word}`, `${NAME-word}`,
`${NAME:?word}`, `${NAME?word}`, `${NAME:+word}`, `${NAME+word}`,
`$NAME`, and `$$` (an escaped dollar, not a reference). This module
reads references and expands nothing: the checker never resolves a
variable (PRD F9, AC12).
"""

from __future__ import annotations

__all__ = ["NAME", "OPERATORS", "Reference", "references", "whole_reference"]

from dataclasses import dataclass
import re

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
# The longest come first.
OPERATORS = (":-", ":?", ":+", "-", "?", "+")
DOLLAR = "$"
BRACE = "${"


@dataclass(frozen=True)
class Reference:
    """One reference to a variable.

    Attributes:
        start: Where it starts in the text.
        end: Where it ends, exclusive.
        name: The name it refers to.
        braced: True for `${...}`, False for `$NAME`.
        operator: One of OPERATORS, or the empty text for none.
        word: The text after the operator.
        valid: False for an unknown operator or a missing closing brace.
    """

    start: int
    end: int
    name: str
    braced: bool
    operator: str
    word: str
    valid: bool


def references(text: str) -> list[Reference]:
    """Find the references in a text.

    Args:
        text: The text.

    Returns:
        The references, in order.
    """
    found = []
    index = 0
    while index < len(text):
        reference, index = _step(text, index)
        if reference is not None:
            found.append(reference)
    return found


def _step(text: str, index: int) -> tuple[Reference | None, int]:
    # The reference at an index, if one starts there, and the index to
    # read next. A lone dollar sign is not a reference, and `$$` is an
    # escaped dollar.
    if text.startswith("$$", index):
        return None, index + 2
    if text.startswith(BRACE, index):
        found = _braced(text, index)
        return found, found.end
    dollar = text[index] == DOLLAR
    match = NAME.match(text, index + 1) if dollar else None
    if match is None:
        return None, index + 1
    plain = Reference(
        start=index,
        end=match.end(),
        name=match.group(),
        braced=False,
        operator="",
        word="",
        valid=True,
    )
    return plain, match.end()


def _braced(text: str, start: int) -> Reference:
    # The `${...}` reference that starts at an index.
    close = text.find("}", start + 2)
    end = len(text) if close == -1 else close + 1
    inner = text[start + 2:] if close == -1 else text[start + 2:close]
    match = NAME.match(inner)
    name = match.group() if match else ""
    operator, word, valid = "", "", False
    if match and close != -1:
        operator, word, valid = _operation(inner[len(name):])
    return Reference(
        start=start,
        end=end,
        name=name,
        braced=True,
        operator=operator,
        word=word,
        valid=valid,
    )


def _operation(rest: str) -> tuple[str, str, bool]:
    # The operator and word after a name, and whether they are known.
    if not rest:
        return "", "", True
    for operator in OPERATORS:
        if rest.startswith(operator):
            return operator, rest[len(operator):], True
    return "", rest, False


def whole_reference(text: str) -> Reference | None:
    """Read a text that is one valid `${...}` reference.

    This is the bare form of decision 011.

    Args:
        text: The text.

    Returns:
        The reference, or None when the text is anything else.
    """
    found = references(text)
    if len(found) != 1:
        return None
    only = found[0]
    whole = only.start == 0 and only.end == len(text)
    return only if whole and only.braced and only.valid else None
