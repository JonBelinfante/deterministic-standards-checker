#!/usr/bin/env python3
# python-kind: script
"""Write the most common words of a text file.

Usage:
    word_frequency.py [--top N] FILE

Exit codes:
    0  the words were written.
    1  the file could not be read.
    2  the arguments were not valid.
"""

import argparse
import collections
from collections.abc import Sequence
import logging
import pathlib
import re
import sys

EXIT_OK = 0
EXIT_UNREADABLE = 1
ENCODING = "utf-8"
DEFAULT_TOP = 10
WORD = re.compile(r"[a-z']+")

logger = logging.getLogger(__name__)


def common_words(text: str, top: int) -> list[tuple[str, int]]:
    """Find the most common words of a text.

    Args:
        text: The text.
        top: How many words to give.

    Returns:
        Each word with its count, the most common first.
    """
    counts = collections.Counter(WORD.findall(text.lower()))
    return counts.most_common(top)


def main(argv: Sequence[str] | None = None) -> int:
    """Write the most common words of the named file.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Count words.")
    parser.add_argument("--top", type=int, default=DEFAULT_TOP)
    parser.add_argument("file", type=pathlib.Path)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    logging.basicConfig(level=logging.INFO)
    try:
        text = arguments.file.read_text(encoding=ENCODING)
    except OSError:
        logger.exception("cannot read %s", arguments.file)
        return EXIT_UNREADABLE
    for word, count in common_words(text, arguments.top):
        print(f"{count:6d}  {word}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
