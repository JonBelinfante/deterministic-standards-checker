# python-kind: library
"""The parser's ASCII character sets, and its one fold of letter case.

The sets are written out, so nothing here asks the interpreter for
Unicode data (Markdown decision 001). Each set holds single characters.
A character outside ASCII is in none of them.
"""

__all__ = [
    "ALPHANUMERIC",
    "CONTROL",
    "DIGITS",
    "HEX_DIGITS",
    "LETTERS",
    "LOWERCASE",
    "PUNCTUATION",
    "SPACE_OR_TAB",
    "UPPERCASE",
    "fold",
]

_UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_LOWER = "abcdefghijklmnopqrstuvwxyz"
_DIGITS = "0123456789"

UPPERCASE = frozenset(_UPPER)
LOWERCASE = frozenset(_LOWER)
LETTERS = UPPERCASE | LOWERCASE
DIGITS = frozenset(_DIGITS)
ALPHANUMERIC = LETTERS | DIGITS
HEX_DIGITS = DIGITS | frozenset("ABCDEFabcdef")

# CommonMark 0.31.2, section 2.1: an ASCII punctuation character.
PUNCTUATION = frozenset("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")

# CommonMark 0.31.2, section 2.1: an ASCII control character, U+0000 to
# U+001F and U+007F. It holds the tab, the LF and a lone CR.
CONTROL = frozenset(map(chr, range(0x20))) | frozenset("\x7f")

SPACE_OR_TAB = frozenset(" \t")

_FOLD = str.maketrans(_UPPER, _LOWER)


def fold(text: str) -> str:
    """Fold the letters A to Z of a text to a to z.

    Every other character stays as it is, letters outside ASCII
    included, so the length of the text does not change.

    Args:
        text: Any text.

    Returns:
        The text with A to Z as a to z.
    """
    return text.translate(_FOLD)
