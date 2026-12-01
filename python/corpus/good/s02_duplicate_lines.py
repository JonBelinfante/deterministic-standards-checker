#!/usr/bin/env python3
# python-kind: script
"""List the lines that occur more than once in a text file.

Usage:
    duplicate_lines.py FILE

Exit codes:
    0  no line is repeated.
    1  a line is repeated, or the file could not be read.
    2  the arguments were not valid.
"""

import argparse
import collections
from collections.abc import Sequence
import logging
import pathlib
import sys

EXIT_OK = 0
EXIT_FOUND = 1
ENCODING = "utf-8"

logger = logging.getLogger(__name__)


def repeated(lines: Sequence[str]) -> dict[str, int]:
    """Find the lines that occur more than once.

    Args:
        lines: The lines of a text.

    Returns:
        The count of each repeated line, for the lines that repeat.
    """
    counts = collections.Counter(line for line in lines if line.strip())
    return {line: count for line, count in counts.items() if count > 1}


def main(argv: Sequence[str] | None = None) -> int:
    """Report the repeated lines of the named file.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Find repeated lines.")
    parser.add_argument("file", type=pathlib.Path)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    logging.basicConfig(level=logging.INFO)
    try:
        text = arguments.file.read_text(encoding=ENCODING)
    except OSError:
        logger.exception("cannot read %s", arguments.file)
        return EXIT_FOUND
    found = repeated(text.splitlines())
    for line, count in found.items():
        print(f"{count}  {line}")
    return EXIT_FOUND if found else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
