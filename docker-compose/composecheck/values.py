# python-kind: library
"""The values of the env file (F-4; decision 007).

They are read once, as data: `NAME=value` lines. A line with no `=`
gives no value, so the name is absent. Nothing is run or expanded.
"""

from __future__ import annotations

__all__ = ["parse"]

QUOTES = "'\""


def parse(raw: bytes) -> dict[str, str]:
    """Read the values of an env file.

    Args:
        raw: The bytes of the file.

    Returns:
        Each name with its value, with one pair of quotes taken off.
    """
    values: dict[str, str] = {}
    for line in raw.decode("utf-8", "replace").split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        name, value = stripped.split("=", 1)
        values[name.strip()] = _unquoted(value.strip())
    return values


def _unquoted(value: str) -> str:
    # The value without the pair of quotes around it, if it has one.
    quoted = len(value) > 1 and value[0] == value[-1] and value[0] in QUOTES
    return value[1:-1] if quoted else value
