# python-kind: library
"""The `lower_snake_case` names, said in plain code, to test NAM-001."""
from __future__ import annotations

__all__ = ["short_names"]

import itertools
import string
from typing import Iterator

_LONGEST = 6
_FIRST = frozenset(string.ascii_lowercase)
_IN_A_PART = frozenset(string.ascii_lowercase + string.digits)


def short_names() -> Iterator[tuple[str, bool]]:
    """Every text up to six characters from a small alphabet.

    The alphabet is `_`, a letter, a digit, `-` and a newline.

    Yields:
        Each text, shortest first, and whether it is `lower_snake_case`.
    """
    for length in range(_LONGEST + 1):
        for letters in itertools.product("_a1-\n", repeat=length):
            name = "".join(letters)
            yield name, _is_lower_snake(name)


def _is_lower_snake(name: str) -> bool:
    """Say whether a name is `lower_snake_case`.

    One newline at the very end is let through, as `$` lets it.

    Args:
        name: The name.

    Returns:
        True if it is.
    """
    parts = name.removesuffix("\n").split("_")
    return name[:1] in _FIRST and all(
        part and _IN_A_PART.issuperset(part) for part in parts
    )
