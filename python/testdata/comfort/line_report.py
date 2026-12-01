#!/usr/bin/env python3
# python-kind: script
"""Report the lines and words of each named text file.

Usage:
    line_report.py [--verbose] FILE...

Exit codes:
    0  every file was read.
    1  a file could not be read.
    2  the arguments were not valid.
"""

import argparse
from collections.abc import Sequence
import logging
import pathlib
import sys

EXIT_OK = 0
EXIT_UNREADABLE = 1

logger = logging.getLogger(__name__)


def count(path: pathlib.Path) -> tuple[int, int]:
    """Count the lines and the words of a file.

    Args:
        path: The file to read.

    Returns:
        The number of lines and the number of words.
    """
    text = path.read_text(encoding="utf-8")
    return len(text.splitlines()), len(text.split())


def parse_arguments(argv: Sequence[str]) -> argparse.Namespace:
    """Read the command line.

    Args:
        argv: The arguments after the program name.

    Returns:
        The files to read, and whether to log in detail.
    """
    parser = argparse.ArgumentParser(description="Count lines and words.")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("files", nargs="+", type=pathlib.Path)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Report each named file.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    arguments = parse_arguments(sys.argv[1:] if argv is None else argv)
    level = logging.DEBUG if arguments.verbose else logging.INFO
    logging.basicConfig(level=level)
    status = EXIT_OK
    for path in arguments.files:
        try:
            lines, words = count(path)
        except OSError:
            logger.exception("cannot read %s", path)
            status = EXIT_UNREADABLE
        else:
            print(f"{path}: {lines} lines, {words} words")
    return status


if __name__ == "__main__":
    sys.exit(main())
