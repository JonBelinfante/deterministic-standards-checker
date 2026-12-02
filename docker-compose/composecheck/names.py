# python-kind: library
"""DNS label names (F-3; RFC 1123 section 2.1, RFC 1035 section 2.3.1; lowercase is a house rule). A shared fact:
it judges a name's text and returns the reason, or None when the name is valid."""

from __future__ import annotations

MAX_LENGTH = 63
ALLOWED = frozenset("abcdefghijklmnopqrstuvwxyz0123456789-")


def dns_label_problem(name: str) -> str | None:
    if name == "":
        return "is empty"
    if len(name) > MAX_LENGTH:
        return f"is longer than {MAX_LENGTH} characters"
    for char in name:
        if char not in ALLOWED:
            return (
                f"contains {char!r}; only lowercase letters, digits and "
                "hyphens are allowed"
            )
    if name[0] == "-":
        return "must not start with a hyphen"
    if name[-1] == "-":
        return "must not end with a hyphen"
    return None
