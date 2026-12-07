#!/usr/bin/env python3
# python-kind: script
"""Write a JSON file again with a fixed layout.

Usage:
    json_pretty.py FILE

Exit codes:
    0  the layout was written.
    1  the file could not be read as JSON.
    2  the arguments were not valid.
"""

import argparse
from collections.abc import Sequence
import json
import logging
import pathlib
import sys

EXIT_OK = 0
EXIT_BAD_FILE = 1
ENCODING = "utf-8"
INDENT = 2

logger = logging.getLogger(__name__)


def layout(text: str) -> str:
    """Give a JSON text with sorted keys and a fixed indent.

    Args:
        text: The JSON text.

    Returns:
        The same data in the fixed layout, ending in a newline.
    """
    data = json.loads(text)
    return json.dumps(data, indent=INDENT, sort_keys=True) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    """Write the file again in the fixed layout.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Lay out a JSON file.")
    parser.add_argument("file", type=pathlib.Path)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    logging.basicConfig(level=logging.INFO)
    try:
        text = arguments.file.read_text(encoding=ENCODING)
        arguments.file.write_text(layout(text), encoding=ENCODING)
    except (OSError, ValueError):
        logger.exception("cannot lay out %s", arguments.file)
        return EXIT_BAD_FILE
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
