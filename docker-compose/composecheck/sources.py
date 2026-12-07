# python-kind: library
"""The input files, each declared file read once.

Each has its path relative to the root, the files are sorted in byte
order, and the kind is taken from line 1 (PRD section 10; Compose design
section 5). This module and catalogue.py are the only ones that read
files. Nothing in a file is executed, sourced or followed (PRD F9). A
file outside the root, a missing file and an unreadable file are input
errors (exit 2).
"""

from __future__ import annotations

__all__ = [
    "KIND_LINE",
    "SourceFile",
    "environment_for",
    "kind_of",
    "load",
    "load_env",
    "require_env_file",
    "resolve",
]

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
import re

from composecheck.exits import InputError
from composecheck.values import parse as parse_env
from composecheck.yaml.errors import ParseError
from composecheck.yaml.marks import Mark
from composecheck.yaml.parser import parse
from composecheck.yaml.tree import Node

KIND_LINE = re.compile(rb"# compose-kind: (complete|component)")
ENCODING = "utf-8"
ENV_NAMES = (".env", "default.env")


@dataclass(frozen=True)
class SourceFile:
    """One input file, read and parsed.

    Attributes:
        path: The path relative to the root, with `/` separators.
        raw: The bytes as read.
        kind: `complete`, `component`, or None when line 1 declares
            neither.
        tree: The parsed tree, or None when the file does not parse.
        parse_error: Why the file does not parse (STRUCT-001).
        marks: The anchors, aliases, merge keys and second document
            (STRUCT-007).
        env: The values of the env file.
    """

    path: str
    raw: bytes
    kind: str | None
    tree: Node | None = None
    parse_error: ParseError | None = None
    marks: tuple[Mark, ...] = ()
    env: dict[str, str] = field(default_factory=dict)

    @property
    def text(self) -> str | None:
        """Give the text of the file.

        Returns:
            The text, or None when the bytes are not UTF-8.
        """
        try:
            return self.raw.decode(ENCODING)
        except UnicodeDecodeError:
            return None


def _parsed(
    raw: bytes,
) -> tuple[Node | None, ParseError | None, tuple[Mark, ...]]:
    # The tree and marks of a file, or the reason it does not parse.
    try:
        document = parse(raw)
    except ParseError as error:
        return None, error, ()
    return document.tree, None, document.marks


def kind_of(raw: bytes) -> str | None:
    """Read the kind declared on line 1.

    A CRLF line, or a declaration on any other line, declares nothing.

    Args:
        raw: The bytes of the file.

    Returns:
        `complete`, `component`, or None.
    """
    first = raw.split(b"\n", 1)[0]
    match = KIND_LINE.fullmatch(first)
    return match.group(1).decode("ascii") if match else None


def resolve(root: Path, name: str) -> tuple[str, Path]:
    """Find a file under the root.

    Args:
        root: The root directory.
        name: A name relative to the root.

    Returns:
        The path relative to the root, and the resolved location.

    Raises:
        InputError: The name is outside the root.
    """
    base = root.resolve()
    target = (base / name).resolve()
    try:
        relative = target.relative_to(base)
    except ValueError as error:
        raise InputError(f"{name} is outside the root") from error
    return relative.as_posix(), target


def load(
    root: Path, names: Sequence[str], env: dict[str, str] | None = None
) -> list[SourceFile]:
    """Read the named files; a name given twice is read once.

    The result is sorted by path in byte order, so the same files give
    the same order on every machine.

    Args:
        root: The root directory.
        names: The names, relative to the root.
        env: The values of an env file, for every file.

    Returns:
        The files.

    Raises:
        InputError: A file is outside the root, missing or unreadable.
    """
    found: dict[str, SourceFile] = {}
    for name in names:
        path, target = resolve(root, name)
        if path not in found:
            found[path] = _read(name, path, target, env or {})
    ordered = sorted(found, key=lambda path: path.encode(ENCODING))
    return [found[path] for path in ordered]


def _read(
    name: str, path: str, target: Path, env: dict[str, str]
) -> SourceFile:
    # One declared file, read and parsed.
    if not target.is_file():
        raise InputError(f"{name} is missing or is not a file")
    try:
        raw = target.read_bytes()
    except OSError as error:
        raise InputError(f"{name} cannot be read") from error
    tree, parse_error, marks = _parsed(raw)
    return SourceFile(
        path, raw, kind_of(raw), tree, parse_error, marks, dict(env)
    )


def environment_for(
    root: Path, path: str, override: str | None
) -> tuple[str | None, dict[str, str]]:
    """Find the env file a checked file uses (decision 013).

    It is the override if given, else .env beside the file, else
    default.env beside it, else none, which gives no values.

    Args:
        root: The root directory.
        path: The checked file, relative to the root.
        override: The env file given with --env-file, if any.

    Returns:
        The env file's root-relative path, or None, and its values.
    """
    if override is not None:
        return load_env(root, override)
    parent = str(PurePosixPath(path).parent)
    folder = "" if parent == "." else parent
    for name in ENV_NAMES:
        candidate = f"{folder}/{name}" if folder else name
        _, target = resolve(root, candidate)
        if target.is_file():
            return load_env(root, candidate)
    return None, {}


def load_env(root: Path, name: str) -> tuple[str, dict[str, str]]:
    """Read an env file.

    Args:
        root: The root directory.
        name: The env file, relative to the root.

    Returns:
        Its root-relative path and its values.
    """
    path = require_env_file(root, name)
    _, target = resolve(root, path)
    return path, parse_env(target.read_bytes())


def require_env_file(root: Path, name: str) -> str:
    """Require that an env file is inside the root and readable.

    See decision 007.

    Args:
        root: The root directory.
        name: The env file, relative to the root.

    Returns:
        Its root-relative path.

    Raises:
        InputError: The file is outside the root, missing or unreadable.
    """
    path, target = resolve(root, name)
    if not target.is_file():
        raise InputError(f"the env file {name} is missing")
    try:
        with target.open("rb"):
            pass
    except OSError as error:
        raise InputError(f"the env file {name} cannot be read") from error
    return path
