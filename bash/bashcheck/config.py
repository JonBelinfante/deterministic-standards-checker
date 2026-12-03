# python-kind: library
"""Configuration: numeric thresholds, and nothing else.

A configuration can tune a limit. It can never enable, disable or
reshape a rule (PRD F10, section 12, AC5, AC8). The file format is one
`name = integer` per line, with blank lines and `#` comments allowed.
"""
from __future__ import annotations

__all__ = ["ConfigError", "NAMES", "Thresholds", "parse"]

from dataclasses import dataclass, fields


class ConfigError(Exception):
    """The configuration file is not valid."""


@dataclass(frozen=True)
class Thresholds:
    """The tunable limits of the Bash standard. Field order is the order in the verdict header."""

    max_line_length: int = 100
    max_function_lines: int = 40
    max_nesting_depth: int = 3
    max_list_chain: int = 3
    max_pipeline_stages: int = 4
    max_file_lines: int = 400
    max_elif_branches: int = 2
    max_heredoc_lines: int = 20
    max_function_params: int = 4
    max_small_lines: int = 20
    max_medium_lines: int = 99

    def as_dict(self) -> dict[str, int]:
        return {item.name: getattr(self, item.name) for item in fields(self)}


NAMES = [item.name for item in fields(Thresholds)]


def parse(text: str) -> Thresholds:
    """Read a configuration over the defaults. An unknown name, a repeated
    name, a value that is not a non-negative whole number, or any other
    line is an error that names the line.
    """
    values: dict[str, int] = {}
    for number, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name, value = _parse_line(number, line, values)
        values[name] = value
    return Thresholds(**values)


def _parse_line(number: int, line: str, values: dict) -> tuple:
    """(name, value) of one `name = integer` line, or a ConfigError that names the line."""
    name, equals, value = line.partition("=")
    name, value = name.strip(), value.strip()
    if not equals:
        raise ConfigError(
            f"config line {number}: want `name = integer`, got {line!r}"
        )
    if name not in NAMES:
        raise ConfigError(
            f"config line {number}: {name!r} is not a threshold; configuration can only tune thresholds"
        )
    if name in values:
        raise ConfigError(f"config line {number}: {name} is set twice")
    if not value:
        raise ConfigError(f"config line {number}: {name}: value is missing")
    if not (value.isascii() and value.isdigit()):
        raise ConfigError(
            f"config line {number}: {name}: {value!r} is not a non-negative whole number"
        )
    return name, int(value)
