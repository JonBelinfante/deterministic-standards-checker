# python-kind: library
"""The input files: each named file read once and parsed once.

This module and the catalogue are the only ones that read files. Nothing
in a file is run, imported or followed (PRD F9). A file outside the
root, a file that is missing and a file that cannot be read are input
errors, and the command line gives them exit 2. A fault in the parser
is a defect of the checker, so the run stops with exit 3 (Markdown
decision 004), and so does a file that reaches the time limit.
"""

__all__ = ["InputError", "Source", "load"]

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
import stat

from markdowncheck import deadline
from markdowncheck.exits import DidNotRunError
from markdowncheck.syntax import parse

UTF_8 = "utf-8"
ESCAPE = "surrogateescape"


class InputError(Exception):
    """A named file cannot be used.

    The message names the file.
    """


@dataclass(frozen=True)
class Source:
    """One input file, read and parsed.

    Attributes:
        path: The path relative to the root, with `/` separators.
        data: The bytes as read.
        parsed: The result of reading its syntax.
    """

    path: str
    data: bytes
    parsed: parse.Parsed

    @property
    def text(self) -> str:
        """The text, with LF line endings.

        Empty when not valid UTF-8.

        Returns:
            The decoded text, or an empty string when the bytes are not
            valid UTF-8.
        """
        return self.parsed.decoded.text

    @property
    def lines(self) -> tuple[str, ...]:
        """The lines of the text, without line endings.

        Returns:
            The lines, in order.
        """
        found = self.text.split("\n")
        if found[-1] == "":
            found.pop()
        return tuple(found)


def portable_name(text: str) -> str:
    """Write a path as a process with a UTF-8 file system would see it.

    Where the file system encoding is not UTF-8 (the C locale on Linux
    with UTF-8 mode off), the bytes of a name outside ASCII arrive as
    lone surrogates. They are decoded again as UTF-8, so the name is
    written and sorted the same on every machine (PRD section 10, AC1).

    Args:
        text: The name, as the operating system gave it to Python.

    Returns:
        The name decoded from its own bytes as UTF-8, with a byte that
        is not UTF-8 left as a lone surrogate. A name that cannot be
        turned into bytes is returned as it is.
    """
    try:
        raw = text.encode(UTF_8, ESCAPE)
        return raw.decode(UTF_8, ESCAPE)
    except UnicodeEncodeError:
        return text


def resolve(root: Path, name: str) -> tuple[str, Path]:
    """Find the root-relative path and the real location of a name.

    Args:
        root: The declared root.
        name: A file name, relative to the root or absolute.

    Returns:
        The path with `/` separators, and the resolved location.

    Raises:
        InputError: The name is outside the root, or is a loop of
            links.
    """
    try:
        base = root.resolve()
        target = (base / name).resolve()
        relative = target.relative_to(base)
    except RuntimeError as error:
        # Python 3.12 raises this for a loop of links. Later versions
        # leave the loop to the read, which gives the same message.
        raise InputError(f"{name} cannot be read") from error
    except (ValueError, OSError) as error:
        raise InputError(f"{name} is outside the root") from error
    return portable_name(relative.as_posix()), target


def read(name: str, target: Path) -> bytes:
    """Read the bytes of a file.

    Args:
        name: The name as the caller wrote it, for the message.
        target: The location of the file.

    Returns:
        The bytes.

    Raises:
        InputError: The file is missing, is not a file or cannot be
            read.
    """
    missing = f"{name} is missing or is not a file"
    try:
        mode = target.stat().st_mode
    except (FileNotFoundError, NotADirectoryError) as error:
        raise InputError(missing) from error
    except OSError as error:
        raise InputError(f"{name} cannot be read") from error
    if not stat.S_ISREG(mode):
        raise InputError(missing)
    try:
        return target.read_bytes()
    except OSError as error:
        raise InputError(f"{name} cannot be read") from error


def parsed_of(path: str, data: bytes) -> parse.Parsed:
    """Read the syntax of one file.

    Args:
        path: The path relative to the root, for the message.
        data: The bytes of the file.

    Returns:
        The result of the parser.

    Raises:
        DidNotRunError: The parser raised. The message names the file
            and the kind of fault, and never a value from the file.
    """
    try:
        return parse.parse(data)
    except Exception as error:
        kind = type(error).__name__
        raise DidNotRunError(
            f"the parser failed on {path} ({kind})"
        ) from error


def load(
    root: Path,
    names: list[str],
    deadline_factory: Callable[[], deadline.Deadline] | None = None,
) -> tuple[Source, ...]:
    """Read and parse the named files.

    A file named twice is read once.

    Args:
        root: The declared root. Every name is relative to it.
        names: The file names, in any order.
        deadline_factory: Starts a deadline for each file. When it is
            given, reading and parsing a file must take less than the
            limit.

    Returns:
        The sources, sorted by path in byte order, so the same files
        give the same order on every machine.

    Raises:
        InputError: A name is outside the root, or its file cannot be
            used.
        DidNotRunError: The parser raised on a file.
        deadline.TimeLimitError: A file took more than the limit to read
            and parse.
    """
    found: dict[str, Source] = {}
    for name in names:
        path, target = resolve(root, name)
        if path not in found:
            limit = deadline_factory() if deadline_factory else None
            data = read(name, target)
            found[path] = Source(path, data, parsed_of(path, data))
            if limit:
                limit.check(path)
    order = sorted(found, key=lambda path: path.encode("utf-8"))
    return tuple(found[path] for path in order)
