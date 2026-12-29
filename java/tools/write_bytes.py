#!/usr/bin/env python3
# python-kind: script
"""Write samples from hexadecimal (Java decision 011).

A `bytes.json` under `testdata/golden/` or `corpus/` is a JSON object
that maps the path of a file to its bytes in hexadecimal. A path is
relative to the folder that holds the `bytes.json`, with `/` between
its parts. A path that is absolute, that has a `.` or `..` part or that
leads outside that folder, by a symbolic link too, is refused. Every
entry is read before the first file is written, so a malformed entry
means nothing is written.

Usage:
    python3.12 -B -m tools.write_bytes [--check]

With `--check` nothing is written, and each file that is missing or
differs from its entry is named.

Run from java/.

Exit codes:
    0  every file is written, or with `--check` equals its entry.
    1  with `--check`, a file is missing or differs from its entry.
    2  a `bytes.json`, an entry of one or a file is not valid.
"""

__all__ = [
    "ENCODING",
    "EXIT_DIFFERS",
    "EXIT_OK",
    "EXIT_USAGE",
    "FOLDERS",
    "NAME",
    "ROOT",
    "add",
    "check",
    "content",
    "difference",
    "entries",
    "main",
    "plain",
    "planned",
    "shown",
    "target",
    "unique",
    "write",
]

import argparse
from collections.abc import Sequence
import json
from pathlib import Path, PurePosixPath
import sys

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = (ROOT / "testdata" / "golden", ROOT / "corpus")
NAME = "bytes.json"
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_DIFFERS = 1
EXIT_USAGE = 2

type Pairs = list[tuple[str, object]]
type Plan = dict[Path, bytes]


def unique(pairs: Pairs) -> dict[str, object]:
    """Build one JSON object, refusing a key that appears twice.

    Args:
        pairs: The keys and values of the object, as they are written.

    Returns:
        The object.

    Raises:
        ValueError: A key appears twice.
    """
    found = dict(pairs)
    if len(found) != len(pairs):
        raise ValueError("a key appears twice")
    return found


def entries(path: Path) -> dict[str, object]:
    """Read the entries of one `bytes.json`.

    Args:
        path: The `bytes.json`.

    Returns:
        The entries, by the path each names.

    Raises:
        OSError: The file cannot be read.
        ValueError: The file is a symbolic link, or is not a JSON object
            in UTF-8 with each key once.
    """
    if path.is_symlink():
        raise ValueError(f"{shown(path)}: a symbolic link")
    try:
        text = path.read_bytes().decode(ENCODING)
        data = json.loads(text, object_pairs_hook=unique)
    except (ValueError, RecursionError) as error:
        raise ValueError(f"{shown(path)}: not valid JSON in UTF-8") from error
    if not isinstance(data, dict):
        raise ValueError(f"{shown(path)}: not a JSON object")
    return data


def plain(name: str) -> PurePosixPath:
    """Read the path of one entry, as text.

    Args:
        name: The path as the entry writes it.

    Returns:
        The path.

    Raises:
        ValueError: The path is absolute or is not in its plain form.
    """
    pure = PurePosixPath(name)
    if pure.is_absolute():
        raise ValueError(f"{name}: an absolute path")
    if not pure.parts or ".." in pure.parts or pure.as_posix() != name:
        raise ValueError(f"{name}: not a plain path inside its folder")
    return pure


def target(folder: Path, name: str) -> Path:
    """Find the file that one entry names, inside its folder.

    Args:
        folder: The folder of the `bytes.json`, resolved.
        name: The path as the entry writes it.

    Returns:
        The path of the file.

    Raises:
        ValueError: The path is absolute, is not in its plain form,
            goes through a symbolic link, is under a file or names
            something that is not a file.
    """
    path = folder / plain(name)
    if path.resolve() != path:
        raise ValueError(f"{name}: goes through a symbolic link")
    if path.exists() and not path.is_file():
        raise ValueError(f"{name}: exists and is not a file")
    if any(part.is_file() for part in path.parents):
        raise ValueError(f"{name}: is under a file")
    return path


def content(name: str, value: object) -> bytes:
    """Read the bytes of one entry.

    Args:
        name: The path as the entry writes it.
        value: The value of the entry.

    Returns:
        The bytes.

    Raises:
        ValueError: The value is not a string of hexadecimal.
    """
    if not isinstance(value, str):
        raise ValueError(f"{name}: the value is not a string")
    try:
        return bytes.fromhex(value)
    except ValueError as error:
        raise ValueError(f"{name}: the value is not hexadecimal") from error


def add(plan: Plan, path: Path) -> None:
    """Add the files of one `bytes.json` to the plan.

    Args:
        plan: The bytes to write, by file. It is changed.
        path: The `bytes.json`.

    Raises:
        OSError: The file cannot be read.
        ValueError: The file or one of its entries is not valid, or an
            entry names a file that another entry names.
    """
    folder = path.parent.resolve()
    for name, value in entries(path).items():
        file = target(folder, name)
        if file in plan:
            raise ValueError(f"{name}: named by more than one entry")
        plan[file] = content(name, value)


def planned(folders: Sequence[Path]) -> Plan:
    """Read every `bytes.json` under some folders.

    Args:
        folders: The folders to search. One that does not exist holds
            nothing.

    Returns:
        The bytes of each named file, by the file's path.

    Raises:
        OSError: A file cannot be read.
        ValueError: A `bytes.json` or an entry of one is not valid.
    """
    plan: Plan = {}
    for folder in folders:
        for path in sorted(folder.rglob(NAME)):
            add(plan, path)
    return plan


def write(plan: Plan) -> int:
    """Write every file of the plan.

    Args:
        plan: The bytes to write, by file.

    Returns:
        The exit code.

    Raises:
        OSError: A file or its folder cannot be written.
    """
    for path, data in plan.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return EXIT_OK


def shown(path: Path) -> str:
    """Name a file for a report.

    Args:
        path: The file.

    Returns:
        The path from the flavour's folder, or the whole path of a file
        outside it.
    """
    if path.is_relative_to(ROOT):
        return path.relative_to(ROOT).as_posix()
    return path.as_posix()


def difference(path: Path, data: bytes) -> str | None:
    """Say how one file differs from its entry.

    Args:
        path: The file.
        data: The bytes of its entry.

    Returns:
        One line for the report, or None when the file equals its entry.

    Raises:
        OSError: The file exists and cannot be read.
    """
    if not path.exists():
        return f"{shown(path)}: missing"
    if path.read_bytes() != data:
        return f"{shown(path)}: differs from its entry"
    return None


def check(plan: Plan) -> int:
    """Name every file of the plan that is not as its entry says.

    Args:
        plan: The bytes each file should hold, by file.

    Returns:
        The exit code.

    Raises:
        OSError: A file exists and cannot be read.
    """
    found = [difference(path, data) for path, data in plan.items()]
    problems = [line for line in found if line]
    for line in problems:
        print(f"write_bytes: {line}", file=sys.stderr)
    return EXIT_DIFFERS if problems else EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    """Write the named files, or check them.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="write_bytes")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    action = check if args.check else write
    try:
        return action(planned(FOLDERS))
    except (OSError, ValueError) as error:
        print(f"write_bytes: {error}", file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
