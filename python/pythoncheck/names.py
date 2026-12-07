# python-kind: library
"""Facts about names."""

__all__ = [
    "is_dunder",
    "is_mangled",
    "is_pascal",
    "is_private",
    "is_snake",
    "is_upper",
    "shadows_builtin",
]

import string

from pythoncheck import standard

MIN_DUNDER = 4
UNDERSCORE = "_"
DOUBLE_UNDERSCORE = "__"

LOWER = frozenset(string.ascii_lowercase + string.digits)
UPPER = frozenset(string.ascii_uppercase + string.digits)
CAMEL = frozenset(string.ascii_letters + string.digits)


def core(name: str) -> str:
    """Take one leading and one trailing underscore off a name.

    A leading underscore marks a private name, and a trailing one avoids
    a keyword, as in `class_`.

    Args:
        name: The name.

    Returns:
        The name without them.
    """
    name = name[1:] if name.startswith(UNDERSCORE) else name
    return name[:-1] if name.endswith(UNDERSCORE) else name


def words(text: str, allowed: frozenset[object]) -> bool:
    """Say whether text words is of the allowed characters.

    Args:
        text: The text.
        allowed: The characters a word may hold.

    Returns:
        True when every word is non-empty, none starts with a digit in
        the first place, and all characters are allowed.
    """
    parts = text.split(UNDERSCORE)
    if not all(parts) or text[0] in string.digits:
        return False
    return all(set(part) <= allowed for part in parts)


def is_snake(name: str) -> bool:
    """Say whether the name is snake_case.

    Args:
        name: The name.

    Returns:
        True when the name is snake_case, with at most one underscore at
        each end.
    """
    if name == UNDERSCORE:
        return True
    return bool(core(name)) and words(core(name), LOWER)


def is_upper(name: str) -> bool:
    """Say whether the name is UPPER_CASE.

    Args:
        name: The name.

    Returns:
        True when the name is UPPER_CASE, with at most one underscore at
        each end.
    """
    return bool(core(name)) and words(core(name), UPPER)


def is_pascal(name: str) -> bool:
    """Say whether the name is PascalCase.

    Args:
        name: The name.

    Returns:
        True when the name is PascalCase, with at most one leading
        underscore.
    """
    text = name[1:] if name.startswith(UNDERSCORE) else name
    if not text or text[0] not in string.ascii_uppercase:
        return False
    return set(text) <= CAMEL


def is_dunder(name: str) -> bool:
    """Say whether the name is of the form `__x__`.

    Args:
        name: The name.

    Returns:
        True when the name is of the form `__x__`.
    """
    return (
        len(name) > MIN_DUNDER
        and name.startswith(DOUBLE_UNDERSCORE)
        and name.endswith(DOUBLE_UNDERSCORE)
    )


def is_private(name: str) -> bool:
    """Say whether the name starts with one underscore.

    Args:
        name: The name.

    Returns:
        True when the name starts with one underscore, and is not a
        dunder.
    """
    double = name.startswith(DOUBLE_UNDERSCORE)
    return name.startswith(UNDERSCORE) and not double


def is_mangled(name: str) -> bool:
    """Say whether the name starts with two underscores and not end.

    Python rewrites such a name inside a class (name mangling).

    Args:
        name: The name.

    Returns:
        True when the name starts with two underscores and not end with
        two.
    """
    ends = name.endswith(DOUBLE_UNDERSCORE)
    return name.startswith(DOUBLE_UNDERSCORE) and not ends


def shadows_builtin(name: str) -> bool:
    """Say whether the name is one of the builtin names of Python 3.12.

    Args:
        name: The name.

    Returns:
        True when the name is one of the builtin names of Python 3.12 to
        3.14.
    """
    return name in standard.BUILTINS_UNION
