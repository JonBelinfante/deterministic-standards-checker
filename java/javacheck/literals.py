# python-kind: library
"""Facts about literals: a whole number, a string's end and a URL line.

An answer says what is there and judges nothing. A rule applies its own
list of allowed numbers and its own reading of a comment line. Numbers
are whole numbers only: a literal with a fraction or an exponent has no
value here.
"""

__all__ = [
    "MAX_LITERAL",
    "ends_with_newline",
    "integral_value",
    "is_only_url",
    "whole_value",
]

from javacheck.syntax.ascii import DIGITS, HEX_DIGITS, LETTERS, fold
from javacheck.syntax.escapes import translate

_BASE_TEN = 10

_UNDERSCORE = "_"
_ZERO = "0"

# The longest literal the lexer accepts (design, "Limits").
MAX_LITERAL = 64
MAX_SCALE = 20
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
    # Split a number into its base, its digits and the rest.
    #
    # Args:
    #     body: The number, with no suffix.
    #
    # Returns:
    #     The base, the digits it allows and the text after the prefix.
    if body.startswith(_ZERO) and body[1:2] in _PREFIX_LETTERS:
        base, allowed = _PREFIXES[fold(body[1])]
        return base, allowed, body[2:]
    if len(body) > 1 and body[0] == _ZERO:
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
    digits = digits.replace(_UNDERSCORE, "")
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
    return (
        bool(word)
        and word[0] in LETTERS
        and all(char in _SCHEME for char in word)
    )


def _after_marker(word: str) -> str:
    # Drop one comment marker, and the blanks after it.
    #
    # Args:
    #     word: A line with no blank at either end.
    #
    # Returns:
    #     The word without its marker, or the word itself.
    for marker in _MARKERS:
        if word.startswith(marker):
            return word[len(marker) :].strip(_BLANK)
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
    return (
        bool(divider)
        and _is_scheme(scheme)
        and bool(rest)
        and not any(char in _BLANK for char in rest)
    )


def integral_value(text: str) -> int | None:
    """Read the value of a decimal floating point literal that is whole.

    Args:
        text: The spelling of a floating point literal, such as `2.0`,
            `1e0f`, `.5` or `20d`. A leading minus is not part of it.

    Returns:
        The value when it is a whole number below 10 to the 20th, as
        the digits spell it, or None for a hexadecimal floating point
        literal, a fraction, a larger number, a literal of more than 64
        characters and a spelling that is not a decimal literal.
    """
    if not text or len(text) > MAX_LITERAL or fold(text[:2]) == "0x":
        return None
    body = text[:-1] if text[-1] in "fFdD" else text
    mantissa, exponent = fold(body).partition("e")[::2]
    whole, fraction = mantissa.partition(".")[::2]
    digits = (whole + fraction).replace(_UNDERSCORE, "")
    scale = _exponent_of(exponent)
    if scale is None or any(char not in DIGITS for char in digits):
        return None
    return _scaled(digits, scale - len(fraction.replace(_UNDERSCORE, "")))


def _scaled(digits: str, scale: int) -> int | None:
    # The whole value of digits times a power of ten, or None.
    significant = digits.rstrip(_ZERO)
    if not significant.strip(_ZERO):
        return 0
    scale += len(digits) - len(significant)
    if scale < 0 or scale > MAX_SCALE:
        return None
    return int(significant) * _BASE_TEN**scale


def _exponent_of(text: str) -> int | None:
    # The exponent of a floating point literal: 0 when there is none.
    sign = text[:1] in ("+", "-")
    digits = text[1:] if sign else text
    if any(char not in DIGITS for char in digits):
        return None
    if not digits:
        return 0
    return -int(digits) if text[0] == "-" else int(digits)
