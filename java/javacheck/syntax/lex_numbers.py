# python-kind: library
"""Read a numeric literal (JLS 3.10.1 and 3.10.2) without any value.

Integers in four bases with underscores and a suffix L, decimal and
hexadecimal floating point. The functions give the end of the literal,
or None when the text is not a well formed literal. No number is
computed here: the value of a literal is a later task (no float).
"""

__all__ = ["number_end"]

from javacheck.syntax.ascii import DIGITS, HEX_DIGITS, LETTERS

_NON_ASCII = 0x80

_INT_KIND = "int"
_FLOAT_KIND = "float"
_UNDERSCORE = "_"
_LONG_LOWER = "l"
_LONG_UPPER = "L"

_BINARY = frozenset("01")
_NAME_CHARS = LETTERS | DIGITS | frozenset("$_")


def _at(text: str, index: int) -> str:
    return text[index] if index < len(text) else ""


def _run(text: str, index: int, allowed: frozenset[str]) -> int | None:
    # End of a run of digits and underscores; None if it starts or ends
    # with an underscore. An empty run gives its own start.
    end = index
    while _at(text, end) and (
        text[end] in allowed or text[end] == _UNDERSCORE
    ):
        end += 1
    if end > index and (
        text[index] == _UNDERSCORE or text[end - 1] == _UNDERSCORE
    ):
        return None
    return end


def _exponent(text: str, index: int) -> int | None:
    # End of the exponent whose mark is at index, or None if malformed.
    end = index + 1
    if _at(text, end) in ("+", "-"):
        end += 1
    stop = _run(text, end, DIGITS)
    return None if stop is None or stop == end else stop


def _suffix(text: str, end: int, marks: tuple[str, ...]) -> int:
    return end + 1 if _at(text, end) in marks else end


def _closed(text: str, end: int | None) -> int | None:
    # A literal may not run into a name character.
    if end is None:
        return None
    follow = _at(text, end)
    if follow and (follow in _NAME_CHARS or ord(follow) >= _NON_ASCII):
        return None
    return end


def _fraction(text: str, end: int, kind: str) -> tuple[int, str] | None:
    if _at(text, end) != ".":
        return end, kind
    stop = _run(text, end + 1, DIGITS)
    return None if stop is None else (stop, _FLOAT_KIND)


def _decimal_tail(text: str, end: int, kind: str) -> tuple[int, str] | None:
    # The exponent and the suffix of a decimal literal.
    if _at(text, end) in ("e", "E"):
        stop = _exponent(text, end)
        if stop is None:
            return None
        end, kind = stop, _FLOAT_KIND
    if _at(text, end) in ("f", "F", "d", "D"):
        return end + 1, _FLOAT_KIND
    return (
        _suffix(text, end, (_LONG_LOWER, _LONG_UPPER))
        if kind == _INT_KIND
        else end
    ), kind


def _decimal(text: str, index: int) -> tuple[int, str] | None:
    whole = _run(text, index, DIGITS)
    if whole is None:
        return None
    part = _fraction(text, whole, _INT_KIND)
    found = None if part is None else _decimal_tail(text, part[0], part[1])
    if found is None:
        return None
    return _octal_ok(text, index, whole, found[0], found[1])


def _octal_ok(
    text: str, index: int, whole: int, end: int, kind: str
) -> tuple[int, str] | None:
    # A leading 0 makes an integer octal, so it holds no 8 or 9.
    digits = text[index:whole]
    leading_zero = kind == _INT_KIND and len(digits) > 1 and digits[0] == "0"
    if leading_zero and ("8" in digits or "9" in digits):
        return None
    return end, kind


def _hex_mantissa(text: str, start: int) -> tuple[int, bool] | None:
    # End of the digits of a hexadecimal literal and whether it has a
    # point; None when there is no digit or an underscore is misplaced.
    whole = _run(text, start, HEX_DIGITS)
    if whole is None:
        return None
    if _at(text, whole) != ".":
        return (whole, False) if whole > start else None
    fraction = _run(text, whole + 1, HEX_DIGITS)
    if fraction is None or fraction == whole + 1 and whole == start:
        return None
    return fraction, True


def _hex(text: str, index: int) -> tuple[int, str] | None:
    mantissa = _hex_mantissa(text, index + 2)
    if mantissa is None:
        return None
    end, point = mantissa
    if _at(text, end) not in ("p", "P"):
        return (
            None
            if point
            else (_suffix(text, end, (_LONG_LOWER, _LONG_UPPER)), _INT_KIND)
        )
    stop = _exponent(text, end)
    if stop is None:
        return None
    return _suffix(text, stop, ("f", "F", "d", "D")), _FLOAT_KIND


def _binary(text: str, index: int) -> tuple[int, str] | None:
    end = _run(text, index + 2, _BINARY)
    if end is None or end == index + 2:
        return None
    return _suffix(text, end, (_LONG_LOWER, _LONG_UPPER)), _INT_KIND


def number_end(text: str, index: int) -> tuple[int, str] | None:
    """Read the numeric literal that starts at index.

    Args:
        text: The translated text.
        index: The offset of a digit, or of a "." before a digit.

    Returns:
        The end offset and the kind, "int" or "float"; or None when the
        literal is malformed (an underscore at an edge, a missing digit
        or exponent, a name character right after it).
    """
    pair = text[index : index + 2]
    if pair in ("0x", "0X"):
        found = _hex(text, index)
    elif pair in ("0b", "0B"):
        found = _binary(text, index)
    else:
        found = _decimal(text, index)
    if found is None:
        return None
    return None if _closed(text, found[0]) is None else found
