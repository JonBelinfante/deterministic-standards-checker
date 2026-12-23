# python-kind: library
"""Facts about literals: a whole number, a string's end and a URL line.

An answer says what is there and judges nothing. A rule applies its own
list of allowed numbers and its own reading of a comment line. Numbers
are whole numbers only: a literal with a fraction or an exponent has no
value here.
"""

__all__ = ["MAX_LITERAL", "ends_with_newline", "is_only_url", "whole_value"]

from javacheck.syntax.ascii import DIGITS, HEX_DIGITS, LETTERS, fold
from javacheck.syntax.escapes import translate

# The longest literal the lexer accepts (design, "Limits").
MAX_LITERAL = 64
_BINARY = frozenset("01")
_OCTAL = frozenset("01234567")
HEXADECIMAL = 16
BINARY = 2
_PREFIXES = {"x": (HEXADECIMAL, HEX_DIGITS), "b": (BINARY, _BINARY)}
DECIMAL = 10
OCTAL = 8
SHORTEST_NEWLINE = 4  # the quotes around the two characters of the escape
_PREFIX_LETTERS = ("x", "X", "b", "B")
BACKSLASH = chr(92)
_BLANK = " \t\f"
_MARKERS = ("/**", "//", "*")
_SCHEME = LETTERS | DIGITS | frozenset("+-.")


def _base(body: str) -> tuple[int, frozenset[str], str]:
    """Split a number into its base, its digits and the rest.

    Args:
        body: The number, with no suffix.

    Returns:
        The base, the digits it allows and the text after the prefix.
    """
    if body.startswith("0") and body[1:2] in _PREFIX_LETTERS:
        base, allowed = _PREFIXES[fold(body[1])]
        return base, allowed, body[2:]
    if len(body) > 1 and body[0] == "0":
        return OCTAL, _OCTAL, body[1:]
    return DECIMAL, DIGITS, body


def whole_value(text: str) -> int | None:
    """Read the value of an integer literal.

    Args:
        text: The spelling of a number token, such as `0x1F`, `1_000L`,
            `0b101` or `017`. A leading minus is not part of a literal.

    Returns:
        The value as the digits spell it, with no wrapping at the size
        of a type, or None for a floating point literal, a literal of
        more than 64 characters, or a spelling that is no whole number.
    """
    if not text or len(text) > MAX_LITERAL:
        return None
    body = text[:-1] if text[-1] in "lL" else text
    base, allowed, digits = _base(body)
    digits = digits.replace("_", "")
    if not digits or any(char not in allowed for char in digits):
        return None
    return int(digits, base)


def ends_with_newline(text: str) -> bool:
    """Say whether a string literal ends in the escape `\\n`.

    Args:
        text: The spelling of a token, quotes included.

    Returns:
        True for a string literal whose last character before the
        closing quote is the escape `\\n`, written `\\n` or with a
        Unicode escape for the backslash. False for a text block, a
        character literal and `\\\\n`, a backslash then an `n`.
    """
    if text.startswith('"""') or len(text) < SHORTEST_NEWLINE:
        return False
    if text[0] != '"' or text[-1] != '"':
        return False
    inner = translate(text).text[1:-1]
    if not inner.endswith("n"):
        return False
    run = 0
    while run < len(inner) - 1 and inner[len(inner) - 2 - run] == BACKSLASH:
        run += 1
    return run % 2 == 1


def _is_scheme(word: str) -> bool:
    return bool(word) and word[0] in LETTERS and all(
        char in _SCHEME for char in word
    )


def _after_marker(word: str) -> str:
    """Drop one comment marker, and the blanks after it.

    Args:
        word: A line with no blank at either end.

    Returns:
        The word without its marker, or the word itself.
    """
    for marker in _MARKERS:
        if word.startswith(marker):
            return word[len(marker):].strip(_BLANK)
    return word


def is_only_url(line: str) -> bool:
    """Say whether the only content of a line is a URL.

    A URL is a scheme of letters, digits, `+`, `-` and `.` that starts
    with a letter, then `://`, then at least one more character, with no
    blank inside. Blanks around it do not count, and neither does one
    comment marker (`/**`, `//` or `*`) before it.

    Args:
        line: One line, with no line terminator.

    Returns:
        True when nothing but blanks, at most one marker and one URL is
        on the line.
    """
    word = _after_marker(line.strip(_BLANK))
    scheme, divider, rest = word.partition("://")
    return bool(divider) and _is_scheme(scheme) and bool(rest) and not any(
        char in _BLANK for char in rest
    )
