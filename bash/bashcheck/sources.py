# python-kind: library
"""The files to be checked, read once and described once.

A SourceFile holds what a rule may look at: the raw bytes, the text, its
lines, and the outline (parsed on first use). It never reads anything
but the file it was given (PRD AC3), and never runs, sources or
evaluates it (AC12).
"""
from __future__ import annotations

__all__ = [
    "InputError",
    "Reader",
    "Remover",
    "SourceFile",
    "UTF8_BOM",
    "Writer",
    "check_trail_path",
    "load",
    "read_file",
    "remove_file",
    "write_file",
]

import bisect
from functools import cached_property
import hashlib
import os
from typing import Callable

from bashcheck.layout import IndentPlan
import bashcheck.outline as outline

UTF8_BOM = b"\xef\xbb\xbf"


class InputError(Exception):
    """A declared input cannot be used: unreadable, outside the root, or none given."""


class SourceFile:
    def __init__(self, path: str, raw: bytes) -> None:
        self.path = path  # relative to the root, with `/` separators
        self.raw = raw
        self.checkpoint = None  # set by the orchestrator: called while parsing, may raise to stop the run (time limit)

    # -- the text
    # -------------------------------------------------------------
    @cached_property
    def sha256(self) -> str:
        """The SHA-256 of the file's bytes: which bytes were judged (the optional trail)."""
        return hashlib.sha256(self.raw).hexdigest()

    @cached_property
    def has_bom(self) -> bool:
        return self.raw.startswith(UTF8_BOM)

    @cached_property
    def text(self) -> str:
        """The text the parser sees: no byte-order mark, LF line endings,
        invalid bytes replaced. PRS-002 reports all three, so none of
        them stops the other rules (design section 5).
        """
        body = self.raw[len(UTF8_BOM) :] if self.has_bom else self.raw
        return body.decode("utf-8", errors="replace").replace("\r\n", "\n")

    @cached_property
    def lines(self) -> list[str]:
        """The text split on newlines, so line N is lines[N - 1]. A final newline leaves an empty last item."""
        return self.text.split("\n")

    @cached_property
    def line_starts(self) -> list[int]:
        starts, offset = [], 0
        for line in self.lines:
            starts.append(offset)
            offset += len(line) + 1
        return starts

    @cached_property
    def real_lines(self) -> list[tuple[int, str]]:
        """(number, text) of each line that exists: a final newline does not start another."""
        lines = self.lines[:-1] if self.text.endswith("\n") else self.lines
        return (
            [(index + 1, line) for index, line in enumerate(lines)]
            if self.text
            else []
        )

    def position(self, offset: int) -> tuple[int, int]:
        """1-based line and byte column of a character offset into the text."""
        line = bisect.bisect_right(self.line_starts, offset)
        return (
            line,
            len(self.text[self.line_starts[line - 1] : offset].encode("utf-8"))
            + 1,
        )

    def offset_of(self, line: int, column: int) -> int:
        """The character offset of a 1-based line and byte column."""
        text = (
            self.lines[line - 1]
            .encode("utf-8")[: column - 1]
            .decode("utf-8", errors="ignore")
        )
        return self.line_starts[line - 1] + len(text)

    def raw_position(self, offset: int) -> tuple[int, int]:
        """1-based line and byte column of an offset into the raw bytes."""
        line = self.raw.count(b"\n", 0, offset) + 1
        column = offset - (self.raw.rfind(b"\n", 0, offset) + 1) + 1
        return line, column

    # -- the outline
    # ----------------------------------------------------------------
    @cached_property
    def _parsed(
        self,
    ) -> tuple[outline.Outline | None, outline.ParseError | None]:
        try:
            self.raw.decode("utf-8")
        except (
            UnicodeDecodeError
        ) as bad:  # bytes that are not text cannot be parsed (PRS-002 reports them too)
            line, column = self.raw_position(bad.start)
            return None, outline.ParseError(
                line, column, "invalid UTF-8 encoding"
            )
        try:
            return outline.parse(self.text, self.checkpoint), None
        except outline.ParseError as error:
            return None, error

    @property
    def outline(self) -> outline.Outline | None:
        """The outline, or None if the file does not parse (PRS-001 reports it)."""
        return self._parsed[0]

    @property
    def parse_error(self) -> outline.ParseError | None:
        return self._parsed[1]

    @cached_property
    def indent_plan(self):
        """Where each line of the file belongs (shared by FMT-001, 002, 004 and 005)."""
        return (
            IndentPlan(self.outline, self.lines)
            if self.outline is not None
            else None
        )


Reader = Callable[[str], bytes]
Writer = Callable[[str, bytes], None]
Remover = Callable[[str], None]


def read_file(name: str) -> bytes:
    with open(name, "rb") as handle:
        return handle.read()


def write_file(name: str, data: bytes) -> None:
    """Write the optional trail. The file is whole or absent: if the write fails part-way it is removed."""
    try:
        with open(name, "wb") as handle:
            handle.write(data)
    except OSError:
        try:
            os.remove(name)
        except OSError:
            pass
        raise


def remove_file(name: str) -> None:
    """Remove a trail left by an earlier run, so that a run which stops early leaves none. Nothing to remove is fine."""
    try:
        os.remove(name)
    except FileNotFoundError:
        pass


def check_trail_path(trail: str, files: list[str]) -> None:
    """The trail must not be one of the inputs, and its folder must exist (checked before any work is done)."""
    here = os.path.abspath(trail)
    if any(os.path.abspath(name) == here for name in files):
        raise InputError(f"the trail file {trail} is one of the input files")
    if not os.path.isdir(os.path.dirname(here)):
        raise InputError(
            f"cannot write the trail {trail}: its folder does not exist"
        )


def _by_relative_path(root: str, files: list[str]) -> dict[str, str]:
    """Each file by its path relative to the root, with `/` separators; a file outside the root, or the root itself, is refused."""
    by_path: dict[str, str] = {}
    for name in files:
        relative = os.path.relpath(name, root).replace(os.sep, "/")
        if relative == ".." or relative.startswith("../"):
            raise InputError(f"{name} is outside root {root}")
        if relative == ".":
            raise InputError(f"{name} is the root itself, not a file")
        by_path[relative] = name
    return by_path


def load(
    root: str, files: list[str], reader: Reader = read_file
) -> list[SourceFile]:
    """Read the declared files. Paths are made relative to the root with
    `/` separators, repeated paths are read once, and the result is
    sorted by path in byte order, so output never depends on the order
    the files were given or on the file system (PRD section 10)."""
    if not files:
        raise InputError("no input files given")
    by_path = _by_relative_path(root, files)
    sources = []
    for relative in sorted(by_path, key=lambda item: item.encode("utf-8")):
        try:
            sources.append(SourceFile(relative, reader(by_path[relative])))
        except OSError as error:
            raise InputError(
                f"cannot read {relative}: {error.strerror or error}"
            ) from error
    return sources
