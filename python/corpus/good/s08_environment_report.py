#!/usr/bin/env python3
# python-kind: script
"""Write which of the named environment variables are set.

Only the names are written, never the values.

Usage:
    environment_report.py NAME...

Exit codes:
    0  every named variable is set.
    1  a named variable is not set.
    2  the arguments were not valid.
"""

import argparse
from collections.abc import Mapping, Sequence
import logging
import os
import sys

EXIT_OK = 0
EXIT_MISSING = 1

logger = logging.getLogger(__name__)


def missing(names: Sequence[str], environment: Mapping[str, str]) -> list[str]:
    """Find the names that are not set.

    Args:
        names: The names to look for.
        environment: The variables of the process.

    Returns:
        The names that are not set, in the order given.
    """
    return [name for name in names if name not in environment]


def main(argv: Sequence[str] | None = None) -> int:
    """Write the state of each named variable.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Report variables.")
    parser.add_argument("names", nargs="+")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    logging.basicConfig(level=logging.INFO)
    absent = missing(arguments.names, os.environ)
    for name in arguments.names:
        print(f"{name}: {'missing' if name in absent else 'set'}")
    return EXIT_MISSING if absent else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
