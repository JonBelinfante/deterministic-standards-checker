# python-kind: library
"""DNS label names, judged from their text alone (F-3).

See RFC 1123 section 2.1 and RFC 1035 section 2.3.1; lowercase is a
house rule. This is a shared fact: it gives the reason a name is not
valid, or None when it is.
"""

from __future__ import annotations

__all__ = ["ALLOWED", "MAX_LENGTH", "dns_label_problem"]

MAX_LENGTH = 63
ALLOWED = frozenset("abcdefghijklmnopqrstuvwxyz0123456789-")
HYPHEN = "-"


def dns_label_problem(name: str) -> str | None:
    """Say why a name is not a DNS label name.

    Args:
        name: The name.

    Returns:
        The reason, or None when the name is valid.
    """
    if not name:
        return "is empty"
    if len(name) > MAX_LENGTH:
        return f"is longer than {MAX_LENGTH} characters"
    return _character_problem(name)


def _character_problem(name: str) -> str | None:
    # What is wrong with the characters of a name of a lawful length.
    for char in name:
        if char not in ALLOWED:
            return (
                f"contains {char!r}; only lowercase letters, digits and "
                "hyphens are allowed"
            )
    if name.startswith(HYPHEN):
        return "must not start with a hyphen"
    if name.endswith(HYPHEN):
        return "must not end with a hyphen"
    return None
