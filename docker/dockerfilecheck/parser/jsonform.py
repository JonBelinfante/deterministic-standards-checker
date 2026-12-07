# python-kind: library
"""Exec form or shell form, as Docker tells them apart.

See decision 005 and design 4.8.
"""

from __future__ import annotations

__all__ = ["exec_form"]

import json


def exec_form(text: str) -> tuple[str, ...] | None:
    """Read the strings of a JSON array of strings.

    The text is shell form when it is a plain string, a malformed array,
    or an array that holds anything but strings.

    Args:
        text: The arguments of an instruction.

    Returns:
        The strings, or None when the text is shell form.
    """
    stripped = text.strip(" \t")
    value = None
    if stripped.startswith("["):
        try:
            value = json.loads(stripped)
        except (ValueError, RecursionError):
            value = None
    if isinstance(value, list) and all(
        isinstance(item, str) for item in value
    ):
        return tuple(value)
    return None
