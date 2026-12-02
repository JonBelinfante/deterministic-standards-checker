# python-kind: library
"""The input files: each declared file read once and parsed once.

Each path is relative to the root, and the files are sorted in byte
order (PRD section 10; design section 5). This module and catalogue.py
are the only ones that read files. Nothing in a file is executed, built
or followed (PRD F9). A file outside the root, a missing file and an
unreadable file are input errors (exit 2).
"""

from __future__ import annotations

__all__ = ["SourceFile", "load", "parsed", "resolve"]

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from dockerfilecheck.deadline import Deadline
from dockerfilecheck.exits import InputError
from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.parser import no_checkpoint, parse
from dockerfilecheck.parser.tree import Dockerfile

ENCODING = "utf-8"
REPLACE = "replace"


@dataclass(frozen=True)
class SourceFile:
    """One input file, read and parsed.

    Attributes:
        path: The path relative to the root, with `/` separators.
        raw: The bytes as read.
        tree: The parsed tree, or None when the file does not parse.
        parse_error: Why the file does not parse (STRUCT-001), or None.
    """

    path: str
    raw: bytes
    tree: Dockerfile | None = None
    parse_error: ParseError | None = None

    @property
    def text(self) -> str:
        """The text, with any byte that is not UTF-8 replaced.

        STRUCT-002 judges the bytes themselves.

        Returns:
            The decoded text.
        """
        return self.raw.decode(ENCODING, errors=REPLACE)


def parsed(
    raw: bytes, checkpoint: Callable[[], None] = no_checkpoint
) -> tuple[Dockerfile | None, ParseError | None]:
    """Parse the bytes, which give a tree or an error (design 8a).

    Args:
        raw: The bytes of the file.
        checkpoint: Called at the points where the time limit is read.

    Returns:
        The tree and None, or None and the error.
    """
    try:
        return parse(raw.decode(ENCODING, errors=REPLACE), checkpoint), None
    except ParseError as error:
        return None, error


def resolve(root: Path, name: str) -> tuple[str, Path]:
    """Find the root-relative path of a name and its location.

    Args:
        root: The root.
        name: The name of a file, relative to the root.

    Returns:
        The root-relative path and the resolved location.

    Raises:
        InputError: The name is outside the root.
    """
    base = root.resolve()
    target = (base / name).resolve()
    try:
        relative = target.relative_to(base)
    except ValueError:
        raise InputError(f"{name} is outside the root") from None
    return relative.as_posix(), target


def read_source(
    path: str,
    target: Path,
    name: str,
    deadline_factory: Callable[[], Deadline] | None,
) -> SourceFile:
    """Read and parse one file.

    Args:
        path: The root-relative path.
        target: The location of the file.
        name: The name as given, for the messages.
        deadline_factory: Starts a time limit for the file, or None.

    Returns:
        The file.

    Raises:
        InputError: The file is missing or cannot be read.
    """
    if not target.is_file():
        raise InputError(f"{name} is missing or is not a file")
    try:
        raw = target.read_bytes()
    except OSError:
        raise InputError(f"{name} cannot be read") from None
    if deadline_factory is None:
        checkpoint = no_checkpoint
    else:
        deadline = deadline_factory()

        def checkpoint() -> None:
            deadline.check(path)

    tree, error = parsed(raw, checkpoint)
    return SourceFile(path, raw, tree, error)


def load(
    root: Path,
    names: Sequence[str],
    deadline_factory: Callable[[], Deadline] | None = None,
) -> list[SourceFile]:
    """Read the named files, which are relative to the root.

    A name given twice is read once. The result is sorted by path in
    byte order, so the same files give the same order on every machine.
    When a deadline factory is given, each file is parsed under its own
    time limit.

    Args:
        root: The root.
        names: The names of the files.
        deadline_factory: Starts a time limit for each file, or None.

    Returns:
        The files, in byte order of their paths.
    """
    found: dict[str, SourceFile] = {}
    for name in names:
        path, target = resolve(root, name)
        if path not in found:
            found[path] = read_source(path, target, name, deadline_factory)
    ordered = sorted(found, key=lambda path: path.encode(ENCODING))
    return [found[path] for path in ordered]
