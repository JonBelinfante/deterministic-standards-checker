# python-kind: library
"""The header of a script: the shebang and the comment block that declares
what the script is.

The header is the first block of comment lines before any statement (the
shebang line is not part of it). Each line of the form `# Name: value`
is a field. HDR-001 to HDR-005, REQ-001, TIR and the tier inference read
it.
"""
from __future__ import annotations

__all__ = [
    "FIELD_NAMES",
    "Field",
    "Header",
    "executable_tree",
    "first_statement_line",
    "header_of",
]

from dataclasses import dataclass
import re

from bashcheck.sources import SourceFile

FIELD_NAMES = (
    "script-kind",
    "Purpose",
    "Usage",
    "Requires",
    "Depends",
    "Exit codes",
)
_FIELD = re.compile(
    r"^#\s*(script-kind|Purpose|Usage|Requires|Depends|Exit codes):[ \t]*(.*?)[ \t]*$"
)


@dataclass(frozen=True)
class Field:
    name: str
    value: str
    line: int


@dataclass(frozen=True)
class Header:
    shebang: str | None  # the text of line 1 when it starts with `#!`
    comment_lines: list[int]  # line numbers of the header comment block
    fields: list[Field]  # recognised fields, in file order

    def field(self, name: str) -> Field | None:
        """The first field with this name."""
        for entry in self.fields:
            if entry.name == name:
                return entry
        return None

    @property
    def kind(self) -> str | None:
        """The declared script-kind, or None if the header does not declare one."""
        entry = self.field("script-kind")
        return entry.value if entry else None

    @property
    def requires(self) -> list[str] | None:
        """The commands in the `Requires:` line (an empty list for `none`), or None if there is no such line."""
        entry = self.field("Requires")
        if entry is None:
            return None
        return [] if entry.value == "none" else entry.value.split()

    @property
    def depends(self) -> list[str] | None:
        """The library stems in the `Depends:` line, or None if there is no such line."""
        entry = self.field("Depends")
        return None if entry is None else entry.value.split()


def first_statement_line(source: SourceFile) -> int:
    """The line of the first statement, or one past the last line when there is none."""
    tree = source.outline
    if tree is not None and tree.script.body:
        return tree.script.body[0].line
    return len(source.lines) + 1


def header_of(source: SourceFile) -> Header:
    lines = source.lines
    shebang = lines[0] if lines and lines[0].startswith("#!") else None
    block = _comment_block(
        lines, 2 if shebang is not None else 1, first_statement_line(source)
    )
    fields = []
    for number in block:
        found = _FIELD.match(lines[number - 1].strip())
        if found:
            fields.append(Field(found.group(1), found.group(2), number))
    return Header(shebang, block, fields)


def _comment_block(lines: list, start: int, limit: int) -> list[int]:
    """The numbers of the comment lines that open the file, from `start` until the first line that is not one."""
    block: list[int] = []
    for number in range(start, limit):
        text = lines[number - 1].strip()
        if text.startswith("#"):
            block.append(number)
            continue
        if text or block:
            break
    return block


def executable_tree(source: SourceFile):
    """The outline of an executable that has a statement, else None.

    An executable is any file not declared a library. A file that does
    not parse, a library, and a file with no statement have nothing for
    the executable-only rules to check, so those rules are not
    applicable to them.
    """
    tree = source.outline
    if (
        tree is None
        or header_of(source).kind == "library"
        or not tree.script.body
    ):
        return None
    return tree
