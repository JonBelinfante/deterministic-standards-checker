"""Exec form or shell form, as Docker tells them apart (decision 005; design 4.8)."""
import json
from typing import Optional, Tuple


def exec_form(text: str) -> Optional[Tuple[str, ...]]:
    """The strings of a JSON array of strings, or None when the text is shell form (a plain string, a malformed array,
    or an array holding anything but strings)."""
    stripped = text.strip(" \t")
    if not stripped.startswith("["):
        return None
    try:
        value = json.loads(stripped)
    except (ValueError, RecursionError):
        return None
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        return None
    return tuple(value)
