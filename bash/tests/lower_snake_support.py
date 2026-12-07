# python-kind: library
"""Name shapes said in plain code, to test the patterns of the rules."""
from __future__ import annotations

__all__ = ["short_long_options", "short_names", "short_upper_names"]

import itertools
import string
from typing import Iterator

_LONGEST = 6
_LOWER = frozenset(string.ascii_lowercase)
_UPPER = frozenset(string.ascii_uppercase)
_DIGITS = frozenset(string.digits)


def short_names() -> Iterator[tuple[str, bool]]:
    """Every text up to six characters from a small alphabet.

    The alphabet is `_`, a letter, a digit, `-` and a newline.

    Yields:
        Each text, shortest first, and whether it is `lower_snake_case`.
    """
    for name in _texts("_a1-\n"):
        yield name, _is_parted(name, "_", _LOWER)


def short_upper_names() -> Iterator[tuple[str, bool]]:
    """Every text up to six characters from a small alphabet.

    The alphabet is `_`, a capital, a digit, a small letter and a
    newline.

    Yields:
        Each text, shortest first, and whether it is `UPPER_SNAKE_CASE`.
    """
    for name in _texts("_A1a\n"):
        yield name, _is_parted(name, "_", _UPPER)


def short_long_options() -> Iterator[tuple[str, bool]]:
    """Every `--` or `-` followed by up to six characters.

    The alphabet is `-`, a letter, a digit, `_` and a newline.

    Yields:
        Each text and whether it is a long option.
    """
    for rest in _texts("-a1_\n"):
        for dashes in ("-", "--"):
            option = dashes + rest
            named = option.startswith("--") and _is_parted(
                option[2:], "-", _LOWER
            )
            yield option, named


def _texts(alphabet: str) -> Iterator[str]:
    """Every text up to six characters from an alphabet.

    Args:
        alphabet: The characters.

    Yields:
        Each text, shortest first.
    """
    for length in range(_LONGEST + 1):
        for letters in itertools.product(alphabet, repeat=length):
            yield "".join(letters)


def _is_parted(name: str, separator: str, letters: frozenset[str]) -> bool:
    """Say whether a name is parts joined by single separators.

    It starts with a letter, and each part holds letters and digits. One
    newline at the very end is let through, as `$` lets it.

    Args:
        name: The name.
        separator: What joins the parts.
        letters: The letters of one case.

    Returns:
        True if it is.
    """
    parts = name.removesuffix("\n").split(separator)
    allowed = letters | _DIGITS
    return name[:1] in letters and all(
        part and allowed.issuperset(part) for part in parts
    )
