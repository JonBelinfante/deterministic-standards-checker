# python-kind: library
"""Interpolation references in a value: `${NAME}`, `${NAME:-word}`, `${NAME-word}`, `${NAME:?word}`, `${NAME?word}`,
`${NAME:+word}`, `${NAME+word}`, `$NAME`, and `$$` (an escaped dollar, not a reference). Shared fact, design 4.4 (F-2).

Reads references and expands nothing: the checker never resolves a variable (PRD F9, AC12).
"""

from __future__ import annotations

from dataclasses import dataclass
import re

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
OPERATORS = (":-", ":?", ":+", "-", "?", "+")  # longest first


@dataclass(frozen=True)
class Reference:
    start: int
    end: int  # exclusive
    name: str
    braced: bool  # ${...} (True) or $NAME (False)
    operator: str  # "" for none, else one of OPERATORS
    word: str
    valid: bool  # False for an unknown operator or a missing closing brace


def references(text: str) -> list[Reference]:
    found = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] != "$":
            i += 1
            continue
        if text.startswith("$$", i):
            i += 2
            continue
        if text.startswith("${", i):
            close = text.find("}", i + 2)
            end = n if close == -1 else close + 1
            inner = text[i + 2:end - 1] if close != -1 else text[i + 2:]
            found.append(_braced(i, end, inner, valid_close=close != -1))
            i = end
            continue
        match = NAME.match(text, i + 1)
        if match:
            found.append(
                Reference(i, match.end(), match.group(), False, "", "", True)
            )
            i = match.end()
            continue
        i += 1  # a lone dollar sign is not a reference
    return found


def _braced(start: int, end: int, inner: str, valid_close: bool) -> Reference:
    match = NAME.match(inner)
    if not match or not valid_close:
        return Reference(
            start, end, match.group() if match else "", True, "", "", False
        )
    name = match.group()
    rest = inner[len(name):]
    if rest == "":
        return Reference(start, end, name, True, "", "", True)
    for operator in OPERATORS:
        if rest.startswith(operator):
            return Reference(
                start, end, name, True, operator, rest[len(operator):], True
            )
    return Reference(start, end, name, True, "", rest, False)


def whole_reference(text: str) -> Reference | None:
    """The reference if the whole text is one valid `${...}` reference (the bare form, decision 011)."""
    found = references(text)
    if len(found) != 1:
        return None
    only = found[0]
    if (
        only.start == 0
        and only.end == len(text)
        and only.braced
        and only.valid
    ):
        return only
    return None
