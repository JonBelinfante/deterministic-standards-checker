# python-kind: library
"""What the migration tools know about the blocks of the standard."""

from __future__ import annotations

__all__ = [
    "ADDED_COMMANDS", "CANONICAL_DIRECTORY", "COMPANIONS", "DEFINITION",
    "ENCODING", "FUNCTION", "NEWLINE", "REQUIRES", "REQUIRE_CALL",
    "RUNTIME", "RUNTIME_FILE", "SCRIPT_NAME_LINE", "Span", "WORD",
    "code_of", "current_blocks", "defines", "find_function",
    "older_forms", "reference_text",
]

from pathlib import Path
import re
from typing import NamedTuple

from bashcheck.blocks import canonical_lines
from bashcheck.libraries import RUNTIME_FUNCTIONS
from tools.runtime_history import KNOWN

ROOT = Path(__file__).resolve().parent.parent
CANONICAL_DIRECTORY = ROOT / "standard" / "bash" / "canonical"
ENCODING = "utf-8"
NEWLINE = "\n"
RUNTIME = "runtime"
RUNTIME_FILE = "runtime.sh"
SCRIPT_NAME_LINE = 'readonly SCRIPT_NAME="${0##*/}"'
# A function that a refreshed function now calls: put just before it
# when the file does not have it yet.
COMPANIONS = {"cleanup": ("end_run_log",)}
# Commands a refreshed function now runs, to be added to `# Requires:`
# and the `require_commands` call that repeats it.
ADDED_COMMANDS = {"start_run_log": ("id", "mv")}

FUNCTION = re.compile(r"""
    ^(?P<name>\w+)\(\)\ \{\n
    .*?
    ^\}\n
    (?P<blank>\n?)
""", re.DOTALL | re.MULTILINE | re.VERBOSE)
DEFINITION = re.compile(r"^(?P<name>\w+)\(\) \{", re.MULTILINE)
REQUIRES = re.compile(r"^# Requires: (?P<commands>.*)$", re.MULTILINE)
REQUIRE_CALL = re.compile(
    r"^(?P<head>  require_commands)[^\n]*$", re.MULTILINE)
WORD = re.compile(r"[\w-]+")


class Span(NamedTuple):
    """Where a function is in a script.

    Attributes:
        start: The start of the comment above the function, or of the
            function.
        closed: The end of the line that closes the function.
        end: The end of the blank line after it, when there is one.
    """

    start: int
    closed: int
    end: int


def code_of(text: str) -> list[str]:
    """Take the lines of code of a block, as the checker compares them.

    Args:
        text: The block.

    Returns:
        The lines that are not comments or blank, each trimmed.
    """
    trimmed = [line.strip() for line in text.split(NEWLINE)]
    return [line for line in trimmed if line and not line.startswith("#")]


def comment_start(text: str, start: int) -> int:
    """Find where the comment above a line begins.

    Args:
        text: The script.
        start: The index of the start of the line.

    Returns:
        The index of the first of the comment lines directly above the
        line, or `start` when there are none.
    """
    while start > 0:
        before = text.rfind(NEWLINE, 0, start - 1) + 1
        if not text.startswith("#", before):
            break
        start = before
    return start


def find_function(text: str, name: str) -> Span | None:
    """Find a function of a given name, with the comment above it.

    Args:
        text: The script.
        name: The name of the function.

    Returns:
        Where the function is, or None.
    """
    for found in FUNCTION.finditer(text):
        if found["name"] == name:
            return Span(comment_start(text, found.start()),
                        found.start("blank"), found.end())
    return None


def defines(text: str, name: str) -> bool:
    """Say whether a script defines a function.

    Args:
        text: The script.
        name: The name of the function.

    Returns:
        True when a line starts the definition of the function.
    """
    return any(found["name"] == name
               for found in DEFINITION.finditer(text))


def reference_text(name: str) -> str:
    """Read the reference text of a block, as the standard shows it.

    Args:
        name: The name of the block.

    Returns:
        The text, without its first line when that is a note that it is
        a reference.
    """
    path = CANONICAL_DIRECTORY / (name + ".sh")
    lines = path.read_text(encoding=ENCODING).split(NEWLINE)
    shown = lines[1:] if lines[0].startswith("# Reference text") else lines
    return NEWLINE.join(shown).strip(NEWLINE) + NEWLINE


def current_blocks() -> dict[str, tuple[tuple[str, ...], str]]:
    """Read every block that `--refresh` can bring up to date.

    Returns:
        The lines of code and the reference text of each block, as the
        checker has them now.
    """
    return {
        name: (tuple(canonical_lines(name)), reference_text(name))
        for name in (*RUNTIME_FUNCTIONS, RUNTIME)
    }


def older_forms(name: str) -> set[tuple[str, ...]]:
    """Collect the forms that a block had in earlier versions.

    Args:
        name: The name of the block.

    Returns:
        The lines of code of each earlier form.
    """
    return {tuple(blocks[name]) for blocks in KNOWN.values()
            if name in blocks}
