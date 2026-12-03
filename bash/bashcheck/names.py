# python-kind: library
"""Facts about function names (NAM-006, NAM-007 and FUN-004).

The word lists are pinned here, in the program, so the verdict never
depends on a dictionary, a language model or the machine (decision 018).
A name is split into words at its underscores; a library's name
`lib_name::func` has two parts, and each is split the same way. Nothing
here judges a name: the rules do that.
"""
from __future__ import annotations

__all__ = [
    "READ_VERBS",
    "SHORT_WORDS",
    "VAGUE_WORDS",
    "name_parts",
    "name_words",
    "read_verb",
]


# Words of one or two letters that still say something. Any other word
# is at least three letters long (NAM-006).
SHORT_WORDS = frozenset(
    (
        "at",
        "as",
        "by",
        "db",
        "id",
        "in",
        "ip",
        "is",
        "no",
        "of",
        "ok",
        "on",
        "or",
        "to",
        "up",
    )
)

# Words that fill a name without saying what the function does
# (NAM-007). `tmp` and `temp` are not here: they name something real, as
# in `remove_temp_files`.
VAGUE_WORDS = frozenset(
    (
        "stuff",
        "thing",
        "things",
        "foo",
        "bar",
        "baz",
        "qux",
        "misc",
        "util",
        "utils",
        "helper",
        "helpers",
        "func",
        "fn",
        "stub",
        "hack",
    )
)

# Verbs that promise a function only looks (FUN-004).
READ_VERBS = frozenset(
    (
        "check",
        "count",
        "find",
        "get",
        "has",
        "is",
        "list",
        "print",
        "read",
        "report",
        "show",
        "validate",
        "verify",
    )
)


def name_parts(name: str) -> list[str]:
    """Split a function name into its parts.

    Args:
        name: The name of a function.

    Returns:
        One part, or two for a library's `lib_name::func`.
    """
    return name.split("::")


def name_words(name: str) -> list[str]:
    """Split a function name into its words.

    Args:
        name: The name of a function.

    Returns:
        The words in order, across all parts; empty pieces (from `__`)
        are not words.
    """
    words: list[str] = []
    for part in name_parts(name):
        words.extend(word for word in part.split("_") if word)
    return words


def read_verb(name: str) -> str | None:
    """Find the read verb that a function name starts with.

    Args:
        name: The name of a function.

    Returns:
        The first word of the last part if it is a read verb, else None.
    """
    words = [word for word in name_parts(name)[-1].split("_") if word]
    if words and words[0] in READ_VERBS:
        return words[0]
    return None
