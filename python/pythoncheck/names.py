# python-kind: library
"""Facts about names: their case style, and whether they hide a builtin."""

import string

from pythoncheck import standard

__all__ = [
    "is_dunder",
    "is_mangled",
    "is_pascal",
    "is_private",
    "is_snake",
    "is_upper",
    "shadows_builtin",
]

LOWER = frozenset(string.ascii_lowercase + string.digits)
UPPER = frozenset(string.ascii_uppercase + string.digits)
CAMEL = frozenset(string.ascii_letters + string.digits)


def core(name: str) -> str:
    """Take one leading and one trailing underscore off a name.

    A leading underscore marks a private name, and a trailing one avoids a
    keyword, as in `class_`.

    Args:
        name: The name.

    Returns:
        The name without them.
    """
    name = name[1:] if name.startswith("_") else name
    return name[:-1] if name.endswith("_") else name


def words(text: str, allowed: frozenset) -> bool:
    """Is text words of the allowed characters, joined by single underscores?

    Args:
        text: The text.
        allowed: The characters a word may hold.

    Returns:
        True when every word is non-empty, none starts with a digit in the
        first place, and all characters are allowed.
    """
    parts = text.split("_")
    if not all(parts) or text[0] in string.digits:
        return False
    return all(set(part) <= allowed for part in parts)


def is_snake(name: str) -> bool:
    """Is the name snake_case, with at most one underscore at each end?"""
    if name == "_":
        return True
    return bool(core(name)) and words(core(name), LOWER)


def is_upper(name: str) -> bool:
    """Is the name UPPER_CASE, with at most one underscore at each end?"""
    return bool(core(name)) and words(core(name), UPPER)


def is_pascal(name: str) -> bool:
    """Is the name PascalCase, with at most one leading underscore?"""
    text = name[1:] if name.startswith("_") else name
    if not text or not text[0] in string.ascii_uppercase:
        return False
    return set(text) <= CAMEL


def is_dunder(name: str) -> bool:
    """Is the name of the form `__x__`?"""
    return len(name) > 4 and name.startswith("__") and name.endswith("__")


def is_private(name: str) -> bool:
    """Does the name start with one underscore, and is not a dunder?"""
    return name.startswith("_") and not name.startswith("__")


def is_mangled(name: str) -> bool:
    """Does the name start with two underscores and not end with two?

    Python rewrites such a name inside a class (name mangling).
    """
    return name.startswith("__") and not name.endswith("__")


def shadows_builtin(name: str) -> bool:
    """Is the name one of the builtin names of Python 3.12 to 3.14?"""
    return name in standard.BUILTINS_UNION
