#!/usr/bin/env python3
# python-kind: script
"""List the places outside the flavour folders that name a flavour.

Usage:
    python3 -B -m tools.agent_tools.touchpoints --like OLD [--new NEW]

OLD and NEW are flavours in flavours.json. The answer is JSON: each
tracked file that names OLD, with the lines that do, and,
with --new, whether the file names NEW yet. A new flavour has no record
until it is scaffolded, so planning runs without --new.

Exit codes:
    0  the list was made.
    2  an unknown flavour.
    3  git could not list the files.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterator, Sequence
import json
from pathlib import Path
import re
import sys

from tools.agent_tools import common

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_USAGE = 2
EXIT_CANNOT = 3
SECONDS = 60
WORD = re.compile(r"[\w-]+")
FOLDER = "folder"
# The agents' own files name flavours as examples, and are no part of
# adding one.
OWN = (
    "tools/agent_tools/", ".claude/", "docs/agents/", "docs/flavour-builds/",
)
# A tag prefix as short as Bash's "v" would match any version number.
SHORTEST_TAG = 3
MANUAL = [
    "Jon: add the new tag pattern to the GitHub repository rule "
    '"Release tags are fixed", which is not in the repository.'
]


def _names(record: dict[str, object], line: str) -> bool:
    keys = (
        "package", "rule_prefix", "plugin", "test_workflow",
        "release_workflow",
    )
    parts = [str(record[key]) for key in keys]
    tag = str(record["tag_prefix"])
    if len(tag) > SHORTEST_TAG:
        parts.append(tag)
    words = {str(record[FOLDER]), str(record["title"])}
    named = any(part in line for part in parts)
    return named or not words.isdisjoint(WORD.findall(line))


def _tracked(root: Path) -> list[str]:
    done = common.run(["git", "ls-files", "-z"], root, SECONDS)
    if done.code:
        message = "git could not list the files"
        raise common.CannotRunError(message)
    return sorted(name for name in done.output.split("\0") if name)


def _text(path: Path) -> str:
    # A deleted file, or one that is not text, names nothing.
    data = path.read_bytes() if path.is_file() else b""
    return data.decode(ENCODING, errors="replace")


def _found(
    root: Path, records: dict[str, dict[str, object]], like: str, new: str
) -> Iterator[dict[str, object]]:
    folders = tuple(f"{one[FOLDER]}/" for one in records.values())
    for name in _tracked(root):
        if name.startswith(folders + OWN):
            continue
        text = _text(root / name)
        lines = [
            number for number, line in enumerate(text.splitlines(), 1)
            if _names(records[like], line)
        ]
        if not lines:
            continue
        entry: dict[str, object] = {"file": name, "lines": lines}
        if new:
            entry["names_new"] = _names(records[new], text)
        yield entry


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> int:
    """List the places that name a flavour.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        root: The root of the repository.

    Returns:
        The exit code.
    """
    text = common.FLAVOURS_FILE.read_text(encoding=ENCODING)
    records = json.loads(text)
    parser = argparse.ArgumentParser(
        prog="touchpoints", description="List the places that name a flavour."
    )
    parser.add_argument("--like", required=True, choices=sorted(records))
    parser.add_argument("--new", default="", choices=["", *sorted(records)])
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        files = list(_found(root, records, arguments.like, arguments.new))
    except common.CannotRunError as error:
        print(f"touchpoints: {error}", file=sys.stderr)
        return EXIT_CANNOT
    sys.stdout.write(common.render({"files": files, "manual": MANUAL}))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
