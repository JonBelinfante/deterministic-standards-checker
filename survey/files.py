# python-kind: library
"""Find, read and parse the files of a survey.

Every path is relative to the declared root, with `/` separators, and
the files are sorted in byte order of their paths, so the same files
give the same order on every machine.
"""

__all__ = ["TEST", "Module", "discover", "load", "profile_of"]

import ast
from dataclasses import dataclass
from pathlib import Path
import re

from survey.fingerprint import is_docstring

DECLARATION = re.compile(
    r"""
    \#\s*python-kind:\s*        # the marker
    (script|library|test)\s*$   # the profile
    """,
    re.VERBOSE,
)
ENCODING = "utf-8"
TEST = "test"
SKIPPED_FOLDERS = frozenset({"__pycache__", ".git"})


@dataclass(frozen=True)
class Module:
    """One Python file of the survey.

    Attributes:
        path: The path relative to the root, with `/` separators.
        group: The path argument the file was found under.
        data: The bytes as read.
        tree: The syntax tree, or None when the file does not parse.
        profile: The declared profile, or the one inferred.
        declared: True when the file declares its profile.
        lines: The text of each line.
        measured: True for a measured file, False for a file read only
            for its references.
        code: The numbers of the lines of code: lines that are not
            blank, not only a comment and not part of a docstring.
    """

    path: str
    group: str
    data: bytes
    tree: ast.Module | None
    profile: str
    declared: bool
    lines: tuple[str, ...]
    measured: bool
    code: frozenset[int]

    @property
    def text_lines(self) -> int:
        """Count the lines that are not blank.

        Returns:
            The number of lines with any text but white space.
        """
        return sum(1 for line in self.lines if line.strip())


def code_line_numbers(
    tree: ast.Module | None, lines: tuple[str, ...]
) -> frozenset[int]:
    """Give the numbers of the lines of code of a file.

    Args:
        tree: The syntax tree, or None.
        lines: The lines of the file.

    Returns:
        The numbers of the lines that are not blank, not only a comment
        and not part of a docstring or other bare string.
    """
    strings = docstring_lines(tree)
    return frozenset(
        number for number, text in enumerate(lines, start=1)
        if is_code(text) and number not in strings
    )


def docstring_lines(tree: ast.Module | None) -> set[int]:
    """Give the numbers of the lines of the bare strings of a tree.

    Args:
        tree: The syntax tree, or None.

    Returns:
        The lines of every docstring and other bare string.
    """
    found: set[int] = set()
    if tree is None:
        return found
    for node in ast.walk(tree):
        if is_docstring(node):
            found.update(range(node.lineno, (node.end_lineno or 0) + 1))
    return found


def is_code(text: str) -> bool:
    """Say whether a line holds more than white space and a comment.

    Args:
        text: The line.

    Returns:
        True for a line of code.
    """
    return bool(text.strip()) and not text.lstrip().startswith("#")


def declared_profile(lines: tuple[str, ...]) -> str | None:
    """Read the profile a file declares in its first two lines.

    Args:
        lines: The lines of the file.

    Returns:
        The declared profile, or None.
    """
    for line in lines[:2]:
        found = DECLARATION.match(line)
        if found:
            return found.group(1)
    return None


def profile_of(path: str, lines: tuple[str, ...]) -> tuple[str, bool]:
    """Give a file's profile, declared or inferred.

    A file named `test_*.py`, or in a `tests` folder, is a test. A file
    with a main guard is a script. Any other file is a library.

    Args:
        path: The path relative to the root.
        lines: The lines of the file.

    Returns:
        The profile, and True when it was declared.
    """
    declared = declared_profile(lines)
    if declared is not None:
        return declared, True
    parts = path.split("/")
    if parts[-1].startswith("test_") or "tests" in parts[:-1]:
        return TEST, False
    if any(line.startswith("if __name__ ==") for line in lines):
        return "script", False
    return "library", False


def parse(data: bytes) -> tuple[ast.Module | None, tuple[str, ...]]:
    """Decode and parse the bytes of a file.

    Args:
        data: The bytes.

    Returns:
        The tree, or None when the file is not UTF-8 or does not parse,
        and the lines of the text.
    """
    try:
        text = data.decode(ENCODING)
    except UnicodeDecodeError:
        return None, ()
    lines = tuple(text.replace("\r\n", "\n").split("\n"))
    try:
        return ast.parse(text), lines
    except (SyntaxError, ValueError):
        return None, lines


def discover(root: Path, name: str) -> list[str]:
    """List the Python files under one path argument.

    Args:
        root: The declared root.
        name: A file or folder, relative to the root.

    Returns:
        The paths of the files relative to the root, sorted.
    """
    target = root / name
    if target.is_file():
        return [name]
    found = []
    for path in target.rglob("*.py"):
        relative = path.relative_to(root)
        if not SKIPPED_FOLDERS.intersection(relative.parts):
            found.append(relative.as_posix())
    return sorted(found, key=lambda item: item.encode(ENCODING))


def load(
    root: Path, measured: list[str], context: list[str]
) -> tuple[Module, ...]:
    """Read every file under the measured and context paths.

    A file under both is measured.

    Args:
        root: The declared root.
        measured: The paths whose files are measured.
        context: The paths whose files are read only for references.

    Returns:
        The modules, sorted by path in byte order.
    """
    found: dict[str, Module] = {}
    arguments = [(name, True) for name in measured]
    arguments += [(name, False) for name in context]
    for name, is_measured in arguments:
        for path in discover(root, name):
            if path not in found:
                data = (root / path).read_bytes()
                tree, lines = parse(data)
                profile, declared = profile_of(path, lines)
                found[path] = Module(
                    path, name, data, tree, profile, declared, lines,
                    is_measured, code_line_numbers(tree, lines),
                )
    ordered = sorted(found, key=lambda item: item.encode(ENCODING))
    return tuple(found[path] for path in ordered)
