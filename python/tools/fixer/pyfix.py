#!/usr/bin/env python3
# python-kind: script
"""Make the mechanical fixes towards the Python standard.

Usage:
    python3.12 -B -m tools.fixer.pyfix fix FILE...
    python3.12 -B -m tools.fixer.pyfix names FILE...
    python3.12 -B -m tools.fixer.pyfix rename MAP.json

`fix` adds the kind line, makes imports absolute, runs black and reflows
comments and docstrings. `names` lists the one-letter names. `rename`
renames them from a map {file: {function: {old: new}}}. A file whose
meaning would differ is left as it was.

Exit codes:
    0  every file was changed or kept as asked.
    1  a file was refused, or black is missing.
    2  the arguments were not valid.
"""

import argparse
from collections.abc import Sequence
import json
import sys

from tools.fixer import common, layout, rename

EXIT_OK = 0
EXIT_REFUSED = 1
REFUSED = "REFUSED (differs):"


def _save(path: str, new: str | None) -> bool:
    # Write the new text, or say that the file was refused.
    if new is None:
        print(REFUSED, path)
        return False
    common.write(path, new)
    return True


def _fix(paths: Sequence[str]) -> list[bool]:
    # Fix each file.
    return [_save(path, layout.fix_text(path, common.read(path)))
            for path in paths]


def _rename(table_path: str) -> list[bool]:
    # Rename the names that the map file asks for.
    table = json.loads(common.read(table_path))
    results = []
    for path, wanted in table.items():
        new, skipped = rename.rename_text(path, common.read(path), wanted)
        for line in skipped:
            print(line)
        results.append(_save(path, new))
    return results


def _list_names(paths: Sequence[str]) -> None:
    # Print the one-letter names of each file.
    for path in paths:
        rows = rename.short_names(common.read(path))
        if rows:
            print(path)
            print(common.NEWLINE.join(rows))


def main(argv: Sequence[str] | None = None) -> int:
    """Run one command.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="pyfix")
    parser.add_argument("command", choices=("fix", "names", "rename"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if arguments.command == "names":
        _list_names(arguments.paths)
        return EXIT_OK
    try:
        if arguments.command == "fix":
            results = _fix(arguments.paths)
        else:
            results = _rename(arguments.paths[0])
    except common.FixerError as problem:
        print(f"pyfix: {problem}", file=sys.stderr)
        return EXIT_REFUSED
    print(f"{sum(results)} of {len(results)} files changed or kept")
    return EXIT_OK if all(results) else EXIT_REFUSED


if __name__ == "__main__":
    sys.exit(main())
