#!/usr/bin/env python3
# python-kind: script
"""Show how the files of a folder would be renamed to lower case.

Nothing is renamed. The plan is written for a person to read.

Usage:
    rename_plan.py FOLDER

Exit codes:
    0  the plan was written.
    1  the folder could not be read.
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


def plan(folder: pathlib.Path) -> list[tuple[str, str]]:
    """List the renames that give lower-case names.

    Args:
        folder: The folder to look in.

    Returns:
        The old and the new name of each file that would change.
    """
    names = sorted(path.name for path in folder.iterdir() if path.is_file())
    return [(name, name.lower()) for name in names if name != name.lower()]


def main(argv: Sequence[str] | None = None) -> int:
    """Write the plan for the named folder.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Plan lower-case names.")
    parser.add_argument("folder", type=pathlib.Path)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    logging.basicConfig(level=logging.INFO)
    try:
        renames = plan(arguments.folder)
    except OSError:
        logger.exception("cannot read %s", arguments.folder)
        return EXIT_UNREADABLE
    for old, new in renames:
        print(f"{old} -> {new}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
