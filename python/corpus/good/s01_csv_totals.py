#!/usr/bin/env python3
# python-kind: script
"""Add up one numeric column of a comma-separated file.

Usage:
    csv_totals.py FILE COLUMN

Exit codes:
    0  the total was written.
    1  the file or the column could not be read.
    2  the arguments were not valid.
"""

import argparse
from collections.abc import Sequence
import csv
import logging
import pathlib
import sys

EXIT_OK = 0
EXIT_UNREADABLE = 1
ENCODING = "utf-8"

logger = logging.getLogger(__name__)


def total(path: pathlib.Path, column: str) -> float:
    """Add up a column of a file.

    Args:
        path: The file to read.
        column: The name of the column.

    Returns:
        The sum of the values in the column.

    Raises:
        KeyError: The file has no such column.
    """
    with path.open(encoding=ENCODING, newline="") as handle:
        rows = csv.DictReader(handle)
        return sum(float(row[column]) for row in rows)


def parse_arguments(argv: Sequence[str]) -> argparse.Namespace:
    """Read the command line.

    Args:
        argv: The arguments after the program name.

    Returns:
        The file and the column.
    """
    parser = argparse.ArgumentParser(description="Total a column.")
    parser.add_argument("file", type=pathlib.Path)
    parser.add_argument("column")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Write the total of the column.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    arguments = parse_arguments(sys.argv[1:] if argv is None else argv)
    logging.basicConfig(level=logging.INFO)
    try:
        print(total(arguments.file, arguments.column))
    except (OSError, KeyError, ValueError):
        logger.exception("cannot total %s", arguments.file)
        return EXIT_UNREADABLE
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
