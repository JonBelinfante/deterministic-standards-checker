# python-kind: library
"""The input files: each named file read once and parsed once.

This module and the catalogue are the only ones that read files. Nothing
in a file is run, imported or followed (PRD F9). A file outside the
root, a file that is missing and a file that cannot be read are input
errors, and the command line gives them exit 2.
"""

__all__ = [
    "InputError",
    "Source",
    "check_trail_path",
    "load",
    "read_config",
    "remove_trail",
    "write_trail",
]

from collections.abc import Callable
import contextlib
from dataclasses import dataclass
import os
from pathlib import Path
import stat

from javacheck import deadline
from javacheck.exits import DidNotRunError
from javacheck.syntax import parse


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
        """The text, with its line endings as they are.

        Empty when not valid UTF-8.

        Returns:
            The decoded text, or an empty string when the bytes are not
            valid UTF-8.
        """
        return self.parsed.decoded.text

    @property
    def lines(self) -> tuple[str, ...]:
        """The lines of the text, without line endings.

        Lines end at CR, LF and CR LF (Java decision 013). The table of
        lines is made by `syntax/decode.py` alone. A text that ends with
        a line end has no empty last line.

        Returns:
            The lines, in order.
        """
        text = self.text
        table = self.parsed.decoded.lines
        if not self.parsed.decoded.valid:
            return ()
        starts = table.starts + (len(text) + len(table.ends[-1]),)
        found = [
            text[start : following - len(end)]
            for start, following, end in zip(
                starts, starts[1:], table.ends, strict=False
            )
        ]
        if found[-1] == "":
            found.pop()
        return tuple(found)

    @property
    def profile(self) -> str | None:
        """The profile the file declares, or None.

        Returns:
            The name of the profile, or None.
        """
        return self.parsed.profile


def resolve(root: Path, name: str) -> tuple[str, Path]:
    """Find the root-relative path and the real location of a name.

    Args:
        root: The declared root.
        name: A file name, relative to the root or absolute.

    Returns:
        The path with `/` separators, and the resolved location.

    Raises:
        InputError: The name is outside the root.
    """
    try:
        base = root.resolve()
        target = (base / name).resolve()
        relative = target.relative_to(base)
    except (ValueError, OSError, RuntimeError) as error:
        raise InputError(f"{name} is outside the root") from error
    return relative.as_posix(), target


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


def parsed_of(
    path: str, data: bytes, poll: Callable[[str], None] | None
) -> parse.Parsed:
    """Read the syntax of one file.

    Args:
        path: The path relative to the root, for the message and for
            the parser, which reads `module-info.java` as a module.
        data: The bytes of the file.
        poll: Called by the parser to check the time limit, or None.

    Returns:
        The result of the parser.

    Raises:
        deadline.TimeLimitError: The file took more than the limit.
        DidNotRunError: The parser raised. The message names the file
            and the kind of fault, and never a value from the file.
    """
    try:
        return parse.parse(data, poll, path)
    except deadline.TimeLimitError:
        raise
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
        deadline.TimeLimitError: A file took more than the limit to
            parse.
        DidNotRunError: The parser raised.
    """
    found: dict[str, Source] = {}
    for name in names:
        path, target = resolve(root, name)
        if path not in found:
            limit = deadline_factory() if deadline_factory else None
            data = read(name, target)
            poll = limit.check if limit else None
            found[path] = Source(path, data, parsed_of(path, data, poll))
            if limit:
                limit.check(path)
    order = sorted(found, key=lambda path: path.encode("utf-8"))
    return tuple(found[path] for path in order)


def read_config(name: str) -> str:
    """Read the configuration file (Java decision 010).

    Args:
        name: The path of the file, as the caller wrote it.

    Returns:
        The text. Bytes that are not UTF-8 stay as lone surrogates, so
        `config.parse` refuses them.

    Raises:
        InputError: The file is missing, is not a file or cannot be
            read.
    """
    data = read(name, Path(name))
    return data.decode("utf-8", "surrogateescape")


def lexical_absolute(name: str) -> str:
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
        if part != "..":
            kept.append(part)
        elif kept:
            kept.pop()
    return str(Path(path.anchor, *kept))


def is_folder(path: Path) -> bool:
    """Say whether a path names a folder, links followed.

    A path that cannot be looked up for any reason is not a folder.

    Args:
        path: The path.

    Returns:
        True if it is a folder.
    """
    try:
        return path.is_dir()
    except OSError:
        return False


def check_trail_path(trail: str, root: str, files: list[str]) -> None:
    """Check the path of the trail before any work is done.

    The trail must not be one of the inputs, whether it is spelled as
    one or is a link to one, and its folder must exist.

    Args:
        trail: The name of the trail file.
        root: The root that the input names are relative to.
        files: The names of the input files, as the caller wrote them.

    Raises:
        InputError: The path cannot be used.
    """
    here = lexical_absolute(trail)
    named = [lexical_absolute(str(Path(root) / name)) for name in files]
    if here in named or _linked(here) in {_linked(name) for name in named}:
        raise InputError(f"the trail file {trail} is one of the input files")
    if not is_folder(Path(here).parent):
        raise InputError(
            f"cannot write the trail {trail}: its folder does not exist"
        )


def _linked(name: str) -> str:
    """Give the location of a path with its links followed.

    Args:
        name: An absolute path.

    Returns:
        The location, or the path itself when it cannot be followed.
    """
    try:
        return str(Path(name).resolve())
    except (OSError, RuntimeError):
        return name


def write_trail(name: str, data: bytes) -> None:
    """Write the optional trail, the one file the checker writes.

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


def remove_trail(name: str) -> None:
    """Remove a trail left by an earlier run.

    A run that stops early then leaves none. Nothing to remove is fine.

    Args:
        name: The name of the file.
    """
    with contextlib.suppress(FileNotFoundError):
        os.remove(name)
