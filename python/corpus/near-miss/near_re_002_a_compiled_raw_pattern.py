# python-kind: library
"""A pattern that is raw and compiled once."""

__all__ = ["DIGITS", "numbers"]

import re

DIGITS = re.compile(r"\d+")


def numbers(text: str) -> list[str]:
    """Find the numbers in a text.

    Args:
        text: The text.

    Returns:
        The numbers, as text.
    """
    return DIGITS.findall(text)
