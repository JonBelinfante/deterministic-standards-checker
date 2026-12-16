#!/usr/bin/env python3
# python-kind: script
"""Pin the sources that a standard rests on.

Usage:
    python3 -B -m tools.agent_tools.source_register add REGISTER
        --id ID --url URL --retrieved YYYY-MM-DD --file SAVED.txt
    python3 -B -m tools.agent_tools.source_register check REGISTER

REGISTER and SAVED.txt are paths from the root of the repository. `add`
records the address, the date, and the SHA-256 and size of the saved
text, and creates the register if it is not there. `check` compares
every saved text with its record. The date is given, so no clock is
read, and the page is never fetched.

Exit codes:
    0  the source was added, or every saved text is unchanged.
    1  a saved text is missing or has changed, each one printed.
    2  an ID used twice, a date in another form, or a path outside the
       repository.
    3  a file could not be read.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterator, Sequence
import datetime
import hashlib
import json
from pathlib import Path
import re
import sys

from tools.agent_tools import common

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
SOURCES = "sources"
ID = "id"
FILE = "file"
DIGEST = "sha256"
ADD = "add"
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def _read(path: Path) -> list[dict[str, object]]:
    try:
        value = json.loads(path.read_text(encoding=ENCODING))
        entries = value[SOURCES]
        named = [entry[ID] for entry in entries]
    except (OSError, ValueError, TypeError, KeyError) as error:
        message = f"cannot read {path.name} as a source register"
        raise common.CannotRunError(message) from error
    return sorted(entries, key=lambda entry: str(entry[ID])) if named else []


def _digest(path: Path) -> tuple[str, int]:
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def _date(text: str) -> str:
    message = f"the date is not in the form YYYY-MM-DD: {text}"
    if not DATE.fullmatch(text):
        raise common.UsageError(message)
    try:
        datetime.date.fromisoformat(text)
    except ValueError as error:
        raise common.UsageError(message) from error
    return text


def _add(arguments: argparse.Namespace, root: Path) -> list[str]:
    register = common.inside(root, arguments.register)
    saved = common.inside(root, arguments.file)
    date = _date(arguments.retrieved)
    entries = _read(register) if register.exists() else []
    if any(entry[ID] == arguments.id for entry in entries):
        message = f"the id is already in the register: {arguments.id}"
        raise common.UsageError(message)
    try:
        digest, size = _digest(saved)
    except OSError as error:
        message = f"cannot read the saved text: {arguments.file}"
        raise common.CannotRunError(message) from error
    entries.append({
        ID: arguments.id, "url": arguments.url, "retrieved": date,
        FILE: saved.relative_to(root.resolve()).as_posix(),
        DIGEST: digest, "size": size,
    })
    entries.sort(key=lambda entry: str(entry[ID]))
    register.parent.mkdir(parents=True, exist_ok=True)
    register.write_text(common.render({SOURCES: entries}), encoding=ENCODING)
    return []


def _check(entries: list[dict[str, object]], root: Path) -> Iterator[str]:
    for entry in entries:
        saved = common.inside(root, str(entry.get(FILE, "")))
        if not saved.is_file():
            yield f"{entry[ID]}: the saved text is missing"
        elif _digest(saved)[0] != entry.get(DIGEST):
            yield f"{entry[ID]}: the saved text has changed"


def _parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="source_register", description="Pin a standard's sources."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser(ADD)
    add.add_argument("register")
    for name in ("--id", "--url", "--retrieved", "--file"):
        add.add_argument(name, required=True)
    commands.add_parser("check").add_argument("register")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> int:
    """Add a source to a register, or check a register.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        root: The root of the repository.

    Returns:
        The exit code.
    """
    arguments = _parse(sys.argv[1:] if argv is None else argv)
    try:
        if arguments.command == ADD:
            problems = _add(arguments, root)
        else:
            entries = _read(common.inside(root, arguments.register))
            problems = list(_check(entries, root))
    except common.UsageError as error:
        print(f"source_register: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"source_register: {error}", file=sys.stderr)
        return EXIT_CANNOT
    report = {"passed": not problems, "problems": problems}
    sys.stdout.write(common.render(report))
    return EXIT_FAILED if problems else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
