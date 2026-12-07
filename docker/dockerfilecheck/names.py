# python-kind: library
"""DNS label names, judged as a shared fact.

See design 4.4, RFC 1123 section 2.1 and RFC 1035 section 2.3.1.
Lower case is a house rule. The module judges the text of a name and
returns the reason, or None when the name is valid. This is the
Dockerfile checker's own copy of the Compose pattern (decision 003).
"""

from __future__ import annotations

__all__ = ["ALLOWED", "MAX_LENGTH", "dns_label_problem"]

MAX_LENGTH = 63
ALLOWED = frozenset("abcdefghijklmnopqrstuvwxyz0123456789-")
HYPHEN = "-"


def dns_label_problem(name: str) -> str | None:
    """Say what is wrong with a name as a DNS label.

    Args:
        name: The name.

    Returns:
        The reason the name is not valid, or None when it is valid.
    """
    problem = None
    if name == "":
        problem = "is empty"
    elif len(name) > MAX_LENGTH:
        problem = f"is longer than {MAX_LENGTH} characters"
    else:
        for char in name:
            if char not in ALLOWED:
                return (
                    f"contains {char!r}; only lowercase letters, "
                    "digits and hyphens are allowed"
                )
        if name[0] == HYPHEN:
            problem = "must not start with a hyphen"
        elif name[-1] == HYPHEN:
            problem = "must not end with a hyphen"
    return problem
