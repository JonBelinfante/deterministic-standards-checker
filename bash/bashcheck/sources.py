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
import contextlib
from functools import cached_property
import hashlib
import os
from pathlib import Path
from typing import Protocol

from bashcheck.layout import IndentPlan
from bashcheck.outline.document import Outline
from bashcheck.outline.parser import parse
from bashcheck.outline.pieces import ParseError

UTF8_BOM = b"\xef\xbb\xbf"


_UTF8 = "utf-8"
_NEWLINE = "\n"
_PARENT = ".."


class InputError(Exception):
    """A declared input cannot be used.

    It is unreadable or outside the root, or none is given.
    """


class SourceFile:
    """One file to be checked.

    Attributes:
        path: The path relative to the root, with `/` separators.
        raw: The bytes of the file.
        checkpoint: Set by the orchestrator: called while parsing, it
            may raise to stop the run (time limit).
    """

    def __init__(self, path: str, raw: bytes) -> None:
        """Hold the bytes of one file.

        Args:
            path: The path relative to the root, with `/` separators.
            raw: The bytes of the file.
        """
        self.path = path  # relative to the root, with `/` separators
        self.raw = raw
        # Set by the orchestrator: called while parsing, it may raise to
        # stop the run (time limit).
        self.checkpoint = None

    # -- the text
    @cached_property
    def sha256(self) -> str:
        """The SHA-256 of the file's bytes.

        It says which bytes were judged (the optional trail).

        Returns:
            The digest in hexadecimal.
        """
        return hashlib.sha256(self.raw).hexdigest()

    @cached_property
    def has_bom(self) -> bool:
        """Whether the file starts with a byte-order mark.

        Returns:
            True if it does.
        """
        return self.raw.startswith(UTF8_BOM)

    @cached_property
    def text(self) -> str:
        """The text that the parser sees.

        It has no byte-order mark, LF line endings, and invalid bytes
        replaced. PRS-002 reports all three, so none of them stops the
        other rules (design section 5).

        Returns:
            The text.
        """
        body = self.raw[len(UTF8_BOM) :] if self.has_bom else self.raw
        return body.decode(_UTF8, errors="replace").replace("\r\n", _NEWLINE)

    @cached_property
    def lines(self) -> list[str]:
        """The text split on newlines, so line N is lines[N - 1].

        A final newline leaves an empty last item.

        Returns:
            The lines.
        """
        return self.text.split(_NEWLINE)

    @cached_property
    def line_starts(self) -> list[int]:
        """The offset in the text at which each line starts.

        Returns:
            The offsets.
        """
        starts, offset = [], 0
        for line in self.lines:
            starts.append(offset)
            offset += len(line) + 1
        return starts

    @cached_property
    def real_lines(self) -> list[tuple[int, str]]:
        """The lines that exist, with their numbers.

        A final newline does not start another.

        Returns:
            (number, text) of each line.
        """
        lines = self.lines[:-1] if self.text.endswith(_NEWLINE) else self.lines
        return (
            [(index + 1, line) for index, line in enumerate(lines)]
            if self.text
            else []
        )

    def position(self, offset: int) -> tuple[int, int]:
        """Find the line and column of a place in the text.

        Args:
            offset: A character offset into the text.

        Returns:
            The line and byte column, both counted from 1.
        """
        line = bisect.bisect_right(self.line_starts, offset)
        return (
            line,
            len(self.text[self.line_starts[line - 1] : offset].encode(_UTF8))
            + 1,
        )

    def offset_of(self, line: int, column: int) -> int:
        """Find the place in the text of a line and column.

        Args:
            line: The line, counted from 1.
            column: The byte column, counted from 1.

        Returns:
            The character offset.
        """
        text = (
            self.lines[line - 1]
            .encode(_UTF8)[: column - 1]
            .decode(_UTF8, errors="ignore")
        )
        return self.line_starts[line - 1] + len(text)

    def raw_position(self, offset: int) -> tuple[int, int]:
        """Find the line and column of a place in the raw bytes.

        Args:
            offset: An offset into the bytes.

        Returns:
            The line and byte column, both counted from 1.
        """
        line = self.raw.count(b"\n", 0, offset) + 1
        column = offset - (self.raw.rfind(b"\n", 0, offset) + 1) + 1
        return line, column

    # -- the outline
    @cached_property
    def _parsed(
        self,
    ) -> tuple[Outline | None, ParseError | None]:
        """Parse the file once.

        Returns:
            The outline, or why the file does not parse.
        """
        try:
            self.raw.decode(_UTF8)
        except UnicodeDecodeError as bad:
            # Bytes that are not text cannot be parsed (PRS-002 reports
            # them too).
            line, column = self.raw_position(bad.start)
            return None, ParseError(line, column, "invalid UTF-8 encoding")
        try:
            return parse(self.text, self.checkpoint), None
        except ParseError as error:
            return None, error

    @property
    def outline(self) -> Outline | None:
        """The outline, or None if the file does not parse.

        PRS-001 reports that.

        Returns:
            The outline, or None.
        """
        return self._parsed[0]

    @property
    def parse_error(self) -> ParseError | None:
        """Why the file does not parse.

        Returns:
            The error, or None if the file parses.
        """
        return self._parsed[1]

    @cached_property
    def indent_plan(self) -> IndentPlan | None:
        """Where each line of the file belongs.

        FMT-001, 002, 004 and 005 share it.

        Returns:
            The plan, or None if the file does not parse.
        """
        return (
            IndentPlan(self.outline, self.lines)
            if self.outline is not None
            else None
        )


class Reader(Protocol):
    """Something that reads a file, as `read_file` does."""

    def __call__(self, name: str, /) -> bytes:
        """Read the bytes of a file.

        Args:
            name: The name of the file.

        Returns:
            The bytes.
        """


class Writer(Protocol):
    """Something that writes a file, as `write_file` does."""

    def __call__(self, name: str, data: bytes, /) -> None:
        """Write a file.

        Args:
            name: The name of the file.
            data: The bytes to write.
        """


class Remover(Protocol):
    """Something that removes a file, as `remove_file` does."""

    def __call__(self, name: str, /) -> None:
        """Remove a file.

        Args:
            name: The name of the file.
        """


def read_file(name: str) -> bytes:
    """Read the bytes of a file.

    Args:
        name: The name of the file.

    Returns:
        The bytes.
    """
    with open(name, "rb") as handle:
        return handle.read()


def write_file(name: str, data: bytes) -> None:
    """Write the optional trail.

    The file is whole or absent: if the write fails part-way it is
    removed.

    Args:
        name: The name of the file.
        data: The bytes to write.

    Raises:
        OSError: The file cannot be written.
    """
    try:
        with open(name, "wb") as handle:
            handle.write(data)
    except OSError:
        with contextlib.suppress(OSError):
            os.remove(name)
        raise


def remove_file(name: str) -> None:
    """Remove a trail left by an earlier run.

    A run which stops early then leaves none. Nothing to remove is fine.

    Args:
        name: The name of the file.
    """
    with contextlib.suppress(FileNotFoundError):
        os.remove(name)


def _lexical_absolute(name: str) -> str:
    """Make a path absolute and drop each `..` with the part before it.

    It works on the text alone: no link is followed.

    Args:
        name: A path.

    Returns:
        The absolute path.
    """
    path = Path(name).absolute()
    kept: list[str] = []
    for part in path.parts[1:]:
        if part != _PARENT:
            kept.append(part)
        elif kept:
            kept.pop()
    return str(Path(path.anchor, *kept))


def _is_folder(path: Path) -> bool:
    """Say whether a path names a folder, links followed.

    A path that cannot be looked up for any reason is not a folder.

    Args:
        path: The path.

    Returns:
        True if it is a folder.
    """
    try:
        return path.is_dir()
    except (OSError, ValueError):
        return False


def check_trail_path(trail: str, files: list[str]) -> None:
    """Check the trail's path before any work is done.

    The trail must not be one of the inputs, and its folder must exist.

    Args:
        trail: The name of the trail file.
        files: The names of the input files.

    Raises:
        InputError: The path cannot be used.
    """
    here = _lexical_absolute(trail)
    if any(_lexical_absolute(name) == here for name in files):
        raise InputError(f"the trail file {trail} is one of the input files")
    if not _is_folder(Path(here).parent):
        raise InputError(
            f"cannot write the trail {trail}: its folder does not exist"
        )


def _relative_name(name: str, root: str) -> str:
    """Write a path relative to a root, with `/` separators.

    It works on the text alone: both are made absolute, and no link is
    followed.

    Args:
        name: A path.
        root: The directory that it is to be relative to.

    Returns:
        The relative path; `.` if both are the same.

    Raises:
        ValueError: The path is empty.
    """
    if not name:
        raise ValueError("no path specified")
    target = Path(_lexical_absolute(name)).parts[1:]
    start = Path(_lexical_absolute(root)).parts[1:]
    common = min(len(target), len(start))
    shared = next(
        (index for index in range(common) if target[index] != start[index]),
        common,
    )
    parts = [_PARENT] * (len(start) - shared) + list(target[shared:])
    return "/".join(parts) or "."


def _by_relative_path(root: str, files: list[str]) -> dict[str, str]:
    """Index the files by their paths relative to the root.

    Args:
        root: The directory that paths are relative to.
        files: The names of the input files.

    Returns:
        Each file name by relative path, with `/` separators.

    Raises:
        InputError: A file is outside the root, or is the root itself.
    """
    by_path: dict[str, str] = {}
    for name in files:
        relative = _relative_name(name, root)
        if relative == _PARENT or relative.startswith("../"):
            raise InputError(f"{name} is outside root {root}")
        if relative == ".":
            raise InputError(f"{name} is the root itself, not a file")
        by_path[relative] = name
    return by_path


def load(
    root: str, files: list[str], reader: Reader = read_file
) -> list[SourceFile]:
    """Read the declared files.

    Paths are made relative to the root with `/` separators, repeated
    paths are read once, and the result is sorted by path in byte order,
    so output never depends on the order the files were given or on the
    file system (PRD section 10).

    Args:
        root: The directory that paths are relative to.
        files: The names of the input files.
        reader: The function that reads a file.

    Returns:
        The files.

    Raises:
        InputError: No files are given, or one cannot be used.
    """
    if not files:
        raise InputError("no input files given")
    by_path = _by_relative_path(root, files)
    sources = []
    for relative in sorted(by_path, key=lambda item: item.encode(_UTF8)):
        try:
            sources.append(SourceFile(relative, reader(by_path[relative])))
        except OSError as error:
            raise InputError(
                f"cannot read {relative}: {error.strerror or error}"
            ) from error
    return sources
