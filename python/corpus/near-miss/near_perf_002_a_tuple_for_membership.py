# python-kind: library
"""Test membership in a tuple."""

__all__ = ["VOWELS", "is_vowel"]

VOWELS = ("a", "e", "i", "o", "u")


def is_vowel(letter: str) -> bool:
    """Say whether a letter is a vowel.

    Args:
        letter: One letter.

    Returns:
        True for a vowel.
    """
    return letter in VOWELS
