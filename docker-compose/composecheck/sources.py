# python-kind: library
"""The input files: each declared file read once, with its path relative to the root, sorted in byte order, and its
kind taken from line 1 (PRD section 10; Compose design section 5).

This module and catalogue.py are the only ones that read files. Nothing in a file is executed, sourced or followed
(PRD F9). A file outside the root, a missing file and an unreadable file are input errors (exit 2).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
import re
from typing import Any, Sequence, Tuple

from composecheck.exits import InputError
from composecheck.values import parse as parse_env
from composecheck.yaml.errors import ParseError
from composecheck.yaml.parser import parse

KIND_LINE = re.compile(rb"# compose-kind: (complete|component)")


@dataclass(frozen=True)
class SourceFile:
    path: str  # relative to the root, with '/' separators
    raw: bytes  # the bytes as read
    # "complete", "component", or None when line 1 declares neither
    kind: str | None
    tree: Any = None  # the parsed tree; None when the file does not parse
    # why the file does not parse (STRUCT-001)
    parse_error: ParseError | None = None
    # anchors, aliases, merge keys and a second document (STRUCT-007)
    marks: Tuple = ()
    # the values of the env file given with --env-file
    env: dict = field(default_factory=dict)

    @property
    def text(self) -> str | None:
        """The text, or None when the bytes are not UTF-8."""
        try:
            return self.raw.decode("utf-8")
        except UnicodeDecodeError:
            return None


def _parsed(raw: bytes) -> tuple[Any, ParseError | None, Tuple]:
    try:
        document = parse(raw)
    except ParseError as error:
        return None, error, ()
    return document.tree, None, document.marks


def kind_of(raw: bytes) -> str | None:
    """The kind declared on line 1 only. A CRLF line, or a declaration on any other line, declares nothing."""
    first = raw.split(b"\n", 1)[0]
    match = KIND_LINE.fullmatch(first)
    return match.group(1).decode("ascii") if match else None


def resolve(root: Path, name: str) -> tuple[str, Path]:
    """The root-relative path of `name` and its resolved location. A name outside the root is an input error."""
    base = root.resolve()
    target = (base / name).resolve()
    try:
        relative = target.relative_to(base)
    except ValueError:
        raise InputError(f"{name} is outside the root")
    return relative.as_posix(), target


def load(root: Path, names: Sequence[str], env: dict | None = None) -> list:
    """Read the named files, which are relative to `root`. A name given twice is read once.

    The result is sorted by path in byte order, so the same files give the same order on every machine.
    """
    found = {}
    for name in names:
        path, target = resolve(root, name)
        if path in found:
            continue
        if not target.is_file():
            raise InputError(f"{name} is missing or is not a file")
        try:
            raw = target.read_bytes()
        except OSError:
            raise InputError(f"{name} cannot be read")
        tree, error, marks = _parsed(raw)
        found[path] = SourceFile(
            path, raw, kind_of(raw), tree, error, marks, dict(env or {})
        )
    return [
        found[path] for path
        in sorted(found, key=lambda path: path.encode("utf-8"))
    ]


def environment_for(
    root: Path, path: str, override: str | None
) -> tuple[str | None, dict]:
    """The env file a checked file uses, and its values (decision 013): the override if given, else .env beside the
    file, else default.env beside it, else none (no values). Returns the root-relative path, or None."""
    if override is not None:
        return load_env(root, override)
    parent = str(PurePosixPath(path).parent)
    folder = "" if parent == "." else parent
    for name in (".env", "default.env"):
        candidate = f"{folder}/{name}" if folder else name
        _, target = resolve(root, candidate)
        if target.is_file():
            return load_env(root, candidate)
    return None, {}


def load_env(root: Path, name: str) -> tuple[str, dict]:
    """The env file given with --env-file: its root-relative path and its values."""
    path = require_env_file(root, name)
    _, target = resolve(root, path)
    return path, parse_env(target.read_bytes())


def require_env_file(root: Path, name: str) -> str:
    """The env file given with --env-file: inside the root, and readable (decision 007). Returns its root-relative
    path. Its values are read by values.py when ENV-005 is built; nothing else reads it."""
    path, target = resolve(root, name)
    if not target.is_file():
        raise InputError(f"the env file {name} is missing")
    try:
        with target.open("rb"):
            pass
    except OSError:
        raise InputError(f"the env file {name} cannot be read")
    return path
