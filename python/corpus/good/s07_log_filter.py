#!/usr/bin/env python3
# python-kind: script
"""Write the lines of a log file that hold a level word.

Usage:
    log_filter.py LEVEL FILE

Exit codes:
    0  the lines were written.
    1  the file could not be read.
    2  the arguments were not valid.
"""

import argparse
from collections.abc import Iterable, Iterator, Sequence
import logging
import pathlib
import sys

EXIT_OK = 0
EXIT_UNREADABLE = 1
ENCODING = "utf-8"
LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")

logger = logging.getLogger(__name__)


def with_level(lines: Iterable[str], level: str) -> Iterator[str]:
    """Pick the lines that hold a level word.

    Args:
        lines: The lines of a log.
        level: The level word to look for.

    Yields:
        Each line that holds the word.
    """
    for line in lines:
        if level in line:
            yield line


def main(argv: Sequence[str] | None = None) -> int:
    """Write the lines of the named file that hold the level.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Filter a log.")
    parser.add_argument("level", choices=LEVELS)
    parser.add_argument("file", type=pathlib.Path)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    logging.basicConfig(level=logging.INFO)
    try:
        text = arguments.file.read_text(encoding=ENCODING)
    except OSError:
        logger.exception("cannot read %s", arguments.file)
        return EXIT_UNREADABLE
    for line in with_level(text.splitlines(), arguments.level):
        print(line)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
