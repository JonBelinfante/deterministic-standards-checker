# python-kind: library
"""Configuration: numeric thresholds, and nothing else.

A configuration can tune a limit. It can never enable, disable or
reshape a rule (PRD F10, section 12, AC5, AC8). The file format is one
`name = integer` per line, with blank lines and `#` comments allowed.
"""
from __future__ import annotations

__all__ = [
    "ConfigError",
    "ConstructLimits",
    "LayoutLimits",
    "NAMES",
    "Thresholds",
    "TierLimits",
    "parse",
]

from dataclasses import asdict, dataclass, fields


class ConfigError(Exception):
    """The configuration file is not valid."""


# The defaults of the thresholds.
_MAX_LINE_LENGTH = 100
_MAX_FUNCTION_LINES = 40
_MAX_NESTING_DEPTH = 3
_MAX_LIST_CHAIN = 3
_MAX_PIPELINE_STAGES = 4
_MAX_FILE_LINES = 400
_MAX_ELIF_BRANCHES = 2
_MAX_HEREDOC_LINES = 20
_MAX_FUNCTION_PARAMS = 4
_MAX_SMALL_LINES = 20
_MAX_MEDIUM_LINES = 99


@dataclass(frozen=True)
class LayoutLimits:
    """The limits on the size and shape of the code.

    Attributes:
        max_line_length: The longest line.
        max_function_lines: The most lines in a function.
        max_nesting_depth: The deepest nesting.
        max_list_chain: The longest chain of a list.
        max_pipeline_stages: The most stages in a pipeline.
        max_file_lines: The most lines in a file.
    """

    max_line_length: int = _MAX_LINE_LENGTH
    max_function_lines: int = _MAX_FUNCTION_LINES
    max_nesting_depth: int = _MAX_NESTING_DEPTH
    max_list_chain: int = _MAX_LIST_CHAIN
    max_pipeline_stages: int = _MAX_PIPELINE_STAGES
    max_file_lines: int = _MAX_FILE_LINES


@dataclass(frozen=True)
class ConstructLimits:
    """The limits on single constructs.

    Attributes:
        max_elif_branches: The most `elif` branches.
        max_heredoc_lines: The most lines in a here-document.
        max_function_params: The most parameters of a function.
    """

    max_elif_branches: int = _MAX_ELIF_BRANCHES
    max_heredoc_lines: int = _MAX_HEREDOC_LINES
    max_function_params: int = _MAX_FUNCTION_PARAMS


@dataclass(frozen=True)
class TierLimits:
    """The limits that decide the size tier of a script.

    Attributes:
        max_small_lines: The most lines of a small script.
        max_medium_lines: The most lines of a medium script.
    """

    max_small_lines: int = _MAX_SMALL_LINES
    max_medium_lines: int = _MAX_MEDIUM_LINES


# The groups of thresholds, by their attribute of `Thresholds`.
_GROUPS = {
    "layout": LayoutLimits,
    "constructs": ConstructLimits,
    "tiers": TierLimits,
}


@dataclass(frozen=True)
class Thresholds:
    """The tunable limits of the Bash standard.

    The order of the groups, and of the fields in each, is the order in
    the verdict header.

    Attributes:
        layout: The limits on the size and shape of the code.
        constructs: The limits on single constructs.
        tiers: The limits of the size tiers.
    """

    layout: LayoutLimits = LayoutLimits()
    constructs: ConstructLimits = ConstructLimits()
    tiers: TierLimits = TierLimits()

    def as_dict(self) -> dict[str, int]:
        """Give the thresholds by name.

        Returns:
            The thresholds in field order, without their groups.
        """
        return {
            **asdict(self.layout),
            **asdict(self.constructs),
            **asdict(self.tiers),
        }


NAMES = list(Thresholds().as_dict())


def _grouped(values: dict[str, int]) -> Thresholds:
    """Put values by name into their groups, over the defaults.

    Args:
        values: Thresholds by name.

    Returns:
        The thresholds.
    """
    return Thresholds(
        **{
            attribute: group(
                **{
                    item.name: values[item.name]
                    for item in fields(group)
                    if item.name in values
                }
            )
            for attribute, group in _GROUPS.items()
        }
    )


def parse(text: str) -> Thresholds:
    """Read a configuration over the defaults.

    An unknown name, a repeated name, a value that is not a non-negative
    whole number, or any other line is an error that names the line.

    Args:
        text: The text of the configuration file.

    Returns:
        The thresholds.

    Raises:
        ConfigError: A line is not valid.
    """
    values: dict[str, int] = {}
    for number, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name, value = _parse_line(number, line, values)
        values[name] = value
    return _grouped(values)


def _parse_line(
    number: int, line: str, values: dict[str, int]
) -> tuple[str, int]:
    """Read one `name = integer` line.

    Args:
        number: The number of the line.
        line: The line, trimmed.
        values: The values read so far.

    Returns:
        (name, value).

    Raises:
        ConfigError: The line is not valid; the message names it.
    """
    name, equals, value = line.partition("=")
    name, value = name.strip(), value.strip()
    if not equals:
        raise ConfigError(
            f"config line {number}: want `name = integer`, got {line!r}"
        )
    if name not in NAMES:
        raise ConfigError(
            f"config line {number}: {name!r} is not a threshold; "
            "configuration can only tune thresholds"
        )
    if name in values:
        raise ConfigError(f"config line {number}: {name} is set twice")
    if not value:
        raise ConfigError(f"config line {number}: {name}: value is missing")
    if not (value.isascii() and value.isdigit()):
        raise ConfigError(
            f"config line {number}: {name}: {value!r} is not a "
            "non-negative whole number"
        )
    return name, int(value)
