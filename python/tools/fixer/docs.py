#!/usr/bin/env python3
# python-kind: script
"""Lay out Google docstrings from wording that you supply.

Usage:
    python3.12 -B -m tools.fixer.docs list FILE...
    python3.12 -B -m tools.fixer.docs apply TEXT.json

`list` shows what needs wording. TEXT.json is {file: {name: entry}},
where name is "<module>", "Class", "function" or "Class.method". An
entry has "summary", and optionally "body", "args", "returns" or
"yields", "raises" and "attributes". Nothing is invented: a parameter or
result with no wording is refused. Only docstrings may differ.

Exit codes:
    0  the list was printed, or every file was written.
    1  a file was refused.
    2  the arguments were not valid.
"""

import argparse
from collections.abc import Sequence
import json
import sys

from tools.fixer import common, docstrings

EXIT_OK = 0
EXIT_REFUSED = 1


def _list(paths: Sequence[str]) -> int:
    # Print what needs wording in each file.
    for path in paths:
        rows = docstrings.rows(common.read(path))
        if rows:
            print(path)
            print(common.NEWLINE.join(rows))
    return EXIT_OK


def _apply(table_path: str) -> int:
    # Write the docstrings of the text file.
    table = json.loads(common.read(table_path))
    failed = 0
    for path, entries in table.items():
        try:
            new = docstrings.apply_entries(common.read(path), entries)
        except (common.FixerError, SyntaxError) as problem:
            print(f"REFUSED {path}: {problem}")
            failed += 1
        else:
            common.write(path, new)
    print(f"{len(table) - failed} of {len(table)} files written")
    return EXIT_REFUSED if failed else EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    """List or apply.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="docs")
    parser.add_argument("command", choices=("list", "apply"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if arguments.command == "list":
        return _list(arguments.paths)
    return _apply(arguments.paths[0])


if __name__ == "__main__":
    sys.exit(main())
