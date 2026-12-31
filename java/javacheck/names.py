# python-kind: library
"""Facts about names: case style, first word and single letters.

Every answer comes from the ASCII sets of `javacheck.syntax.ascii`
(Java decision 013). A code point from U+0080 is in no set, so it is
never a letter, a digit or a capital here.
"""

__all__ = [
    "first_word",
    "is_lower_camel",
    "is_single_letter",
    "is_test_method_name",
    "is_upper_camel",
    "is_upper_snake",
    "last_word",
]

from javacheck.syntax import ascii as ascii_sets

UNDERSCORE = "_"
_CAMEL = ascii_sets.LETTERS.union(ascii_sets.DIGITS)
_CAMEL_BREAK = ascii_sets.UPPER.union(ascii_sets.DIGITS)
_WORD_END = _CAMEL_BREAK | frozenset(UNDERSCORE)
_SNAKE = ascii_sets.UPPER.union(ascii_sets.DIGITS)


def _all_in(text: str, allowed: frozenset[str]) -> bool:
    return all(char in allowed for char in text)


def is_upper_camel(name: str) -> bool:
    """Say whether a name matches `[A-Z][a-zA-Z0-9]*`.

    Args:
        name: A name.

    Returns:
        True for UpperCamelCase with no underscore and no `$`.
    """
    return bool(name) and name[0] in ascii_sets.UPPER and _all_in(name, _CAMEL)


def is_lower_camel(name: str) -> bool:
    """Say whether a name matches `[a-z][a-zA-Z0-9]*`.

    Args:
        name: A name.

    Returns:
        True for lowerCamelCase with no underscore and no `$`.
    """
    return bool(name) and name[0] in ascii_sets.LOWER and _all_in(name, _CAMEL)


def is_upper_snake(name: str) -> bool:
    """Say whether a name matches `[A-Z][A-Z0-9]*(_[A-Z0-9]+)*`.

    Args:
        name: A name.

    Returns:
        True for UPPER_SNAKE_CASE: single underscores between
        non-empty parts, none first or last.
    """
    if not name or name[0] not in ascii_sets.UPPER:
        return False
    return all(
        part and _all_in(part, _SNAKE) for part in name.split(UNDERSCORE)
    )


def is_test_method_name(name: str) -> bool:
    """Say whether a name is lowerCamel parts separated by underscores.

    One or more underscores may separate the parts, and a part is
    lowerCamelCase. A name with no underscore is one part.

    Args:
        name: A method name.

    Returns:
        True when every non-empty run between underscores is
        lowerCamelCase, the name does not start or end with an
        underscore, and the name is not empty.
    """
    if not name or name[0] == UNDERSCORE or name[-1] == UNDERSCORE:
        return False
    return all(is_lower_camel(part) for part in name.split(UNDERSCORE) if part)


def first_word(name: str) -> str:
    """Take the letters before the first capital, digit or underscore.

    Args:
        name: A method name.

    Returns:
        The characters of the name before the first ASCII capital,
        digit or underscore, or the whole name when it has none.
        `$` and code points from U+0080 do not end it.
    """
    for index, char in enumerate(name):
        if char == UNDERSCORE or char in _CAMEL_BREAK:
            return name[:index]
    return name


def last_word(name: str) -> str:
    """Take the last word of a type name, as CLS-004 reads it.

    The word starts at the last ASCII capital and ends at the next
    capital, digit or underscore.

    Args:
        name: A type name.

    Returns:
        The last word, or an empty string when the name has no capital.
    """
    start = -1
    for index, char in enumerate(name):
        if char in ascii_sets.UPPER:
            start = index
    if start < 0:
        return ""
    end = start + 1
    while end < len(name) and name[end] not in _WORD_END:
        end += 1
    return name[start:end]


def is_single_letter(name: str) -> bool:
    """Say whether a name is one ASCII letter.

    Args:
        name: A name.

    Returns:
        True for `a` to `z` and `A` to `Z` alone; `_`, `$`, a digit
        and a code point from U+0080 are not single letters.
    """
    return len(name) == 1 and name in ascii_sets.LETTERS
