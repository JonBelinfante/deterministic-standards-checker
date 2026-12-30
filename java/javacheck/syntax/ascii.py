# python-kind: library
"""The ASCII character sets and the fold of A to Z.

The checker never asks the interpreter what a character is (Java
decision 013). Every question about a letter, a digit or a case is
answered here, from fixed sets of ASCII characters.
"""

__all__ = [
    "DIGITS",
    "HEX_DIGITS",
    "LETTERS",
    "LOWER",
    "UPPER",
    "fold",
    "is_digit",
    "is_hex_digit",
    "is_letter",
    "is_lower",
    "is_upper",
]

UPPER = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
LOWER = frozenset("abcdefghijklmnopqrstuvwxyz")
LETTERS = UPPER | LOWER
DIGITS = frozenset("0123456789")
HEX_DIGITS = DIGITS | frozenset("abcdefABCDEF")

_FOLD = {ord(upper): upper.encode("ascii")[0] + 32 for upper in UPPER}


def fold(text: str) -> str:
    """Turn the letters A to Z into a to z and change nothing else.

    Args:
        text: Any text.

    Returns:
        The text, with only the ASCII capitals changed.
    """
    return text.translate(_FOLD)


def is_upper(char: str) -> bool:
    """Say whether a character is one of A to Z.

    Args:
        char: One character.

    Returns:
        True for an ASCII capital.
    """
    return char in UPPER


def is_lower(char: str) -> bool:
    """Say whether a character is one of a to z.

    Args:
        char: One character.

    Returns:
        True for an ASCII small letter.
    """
    return char in LOWER


def is_letter(char: str) -> bool:
    """Say whether a character is an ASCII letter.

    Args:
        char: One character.

    Returns:
        True for A to Z and a to z.
    """
    return char in LETTERS


def is_digit(char: str) -> bool:
    """Say whether a character is one of 0 to 9.

    Args:
        char: One character.

    Returns:
        True for an ASCII digit.
    """
    return char in DIGITS


def is_hex_digit(char: str) -> bool:
    """Say whether a character is a hexadecimal digit.

    Args:
        char: One character.

    Returns:
        True for 0 to 9, A to F and a to f.
    """
    return char in HEX_DIGITS
