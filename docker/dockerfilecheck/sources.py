"""The input files: each declared file read once, with its path relative to the root, sorted in byte order, and parsed once
(PRD section 10; design section 5).

This module and catalogue.py are the only ones that read files. Nothing in a file is executed, built or followed
(PRD F9). A file outside the root, a missing file and an unreadable file are input errors (exit 2).
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence

from .deadline import Deadline
from .exits import InputError
from .parser.errors import ParseError
from .parser.parser import parse
from .parser.tree import Dockerfile


@dataclass(frozen=True)
class SourceFile:
    path: str  # relative to the root, with '/' separators
    raw: bytes  # the bytes as read
    tree: Optional[Dockerfile] = None  # the parsed tree; None when the file does not parse
    parse_error: Optional[ParseError] = None  # why the file does not parse (STRUCT-001)

    @property
    def text(self) -> str:
        """The text, with any byte that is not UTF-8 replaced (STRUCT-002 judges the bytes themselves)."""
        return self.raw.decode("utf-8", errors="replace")


def parsed(raw: bytes, checkpoint: Callable[[], None] = lambda: None):
    """(tree, error) for the bytes. Any bytes give one or the other (design 8a)."""
    try:
        return parse(raw.decode("utf-8", errors="replace"), checkpoint), None
    except ParseError as error:
        return None, error


def resolve(root: Path, name: str):
    """The root-relative path of `name` and its resolved location. A name outside the root is an input error."""
    base = root.resolve()
    target = (base / name).resolve()
    try:
        relative = target.relative_to(base)
    except ValueError:
        raise InputError(f"{name} is outside the root")
    return relative.as_posix(), target


def load(root: Path, names: Sequence[str], deadline_factory: Optional[Callable[[], Deadline]] = None) -> List[SourceFile]:
    """Read the named files, which are relative to `root`. A name given twice is read once.

    The result is sorted by path in byte order, so the same files give the same order on every machine. When a deadline
    factory is given, each file is parsed under its own time limit.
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
        deadline = deadline_factory() if deadline_factory is not None else None
        checkpoint = (lambda: deadline.check(path)) if deadline is not None else (lambda: None)
        tree, error = parsed(raw, checkpoint)
        found[path] = SourceFile(path, raw, tree, error)
    return [found[path] for path in sorted(found, key=lambda path: path.encode("utf-8"))]
