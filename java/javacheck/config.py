# python-kind: library
"""Configuration: three numeric thresholds, and nothing else.

A configuration can tune a limit. It can never enable, disable or
reshape a rule (PRD F10, section 12, AC5, AC8; Java decision 010). The
file is one `name = integer` per line, with blank lines and `#`
comments allowed. Only `sources.py` reads the file; this module reads
text.
"""

__all__ = ["ConfigError", "NAMES", "Thresholds", "parse"]

from dataclasses import asdict, dataclass

from javacheck.syntax.ascii import is_digit
from javacheck.syntax.decode import decode

DEFAULT_CLASS_FIELDS = 10
DEFAULT_CLASS_METHODS = 15
DEFAULT_FILE_LINES = 500

_BLANK = " \t"


class ConfigError(Exception):
    """The configuration is not valid; the message names the line."""


@dataclass(frozen=True)
class Thresholds:
    """The tunable limits of the Java standard.

    The order of the fields is the order of the verdict header.

    Attributes:
        max_class_fields: The most fields of a class (CLS-002).
        max_class_methods: The most methods of a class (CLS-001).
        max_file_lines: The most lines of a file (STRUCT-010).
    """

    max_class_fields: int = DEFAULT_CLASS_FIELDS
    max_class_methods: int = DEFAULT_CLASS_METHODS
    max_file_lines: int = DEFAULT_FILE_LINES

    def as_dict(self) -> dict[str, int]:
        """Give the thresholds by name.

        Returns:
            The thresholds in field order.
        """
        return asdict(self)


NAMES = tuple(Thresholds().as_dict())


def _whole_number(text: str) -> bool:
    return bool(text) and all(is_digit(char) for char in text)


def _fail(number: int, message: str) -> ConfigError:
    return ConfigError(f"config line {number}: {message}")


def _read_value(number: int, name: str, value: str) -> int:
    if not value:
        raise _fail(number, f"{name}: value is missing")
    if not _whole_number(value):
        raise _fail(number, f"{name}: the value is not a whole number")
    try:
        result = int(value)
    except ValueError:
        raise _fail(number, f"{name}: the value is too long") from None
    if result < 1:
        raise _fail(number, f"{name}: the value is below 1")
    return result


def _parse_line(
    number: int, line: str, values: dict[str, int]
) -> tuple[str, int]:
    name, equals, value = line.partition("=")
    name, value = name.strip(_BLANK), value.strip(_BLANK)
    if not equals:
        raise _fail(number, "want `name = integer`")
    if name not in NAMES:
        raise _fail(
            number,
            "the name is not a threshold; configuration can only tune "
            "max_class_fields, max_class_methods and max_file_lines",
        )
    if name in values:
        raise _fail(number, f"{name} is set twice")
    return name, _read_value(number, name, value)


def _lines(text: str) -> list[str]:
    decoded = decode(text.encode("utf-8", "surrogatepass"))
    if not decoded.valid:
        raise ConfigError("config line 1: the text is not valid")
    lines = decoded.lines
    stops = [
        start - len(end)
        for start, end in zip(lines.starts[1:], lines.ends, strict=False)
    ] + [len(decoded.text)]
    return [
        decoded.text[start:stop]
        for start, stop in zip(lines.starts, stops, strict=False)
    ]


def parse(text: str) -> Thresholds:
    """Read a configuration over the defaults.

    A rule identifier, another name, a repeated name, a malformed line
    and a value below 1 are refused with the line number. No value is
    printed back.

    Args:
        text: The text of the configuration file.

    Returns:
        The thresholds.

    Raises:
        ConfigError: A line is not valid.
    """
    values: dict[str, int] = {}
    for number, raw in enumerate(_lines(text), 1):
        line = raw.strip(_BLANK)
        if not line or line.startswith("#"):
            continue
        name, value = _parse_line(number, line, values)
        values[name] = value
    return Thresholds(**values)
