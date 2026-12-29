#!/usr/bin/env python3
# python-kind: script
"""Parse every `.java` file under a folder and report the failures.

A development tool (delivery plan P-12). It reads the files under the
folder it is given and nothing else: a symbolic link, to a file or to a
folder, is not followed, and is counted and named as skipped. It never
writes into the folder. It runs no rule: the mode that does is added
later (A-6).

Usage:
    python3.12 -B -m tools.parse_files FOLDER

Output, on standard output: one line for each file that is not
"parsed", as `PATH: STATE: KIND` with the path relative to the folder,
then the counts.

Exit codes:
    0  every file parsed.
    1  at least one file did not parse.
    2  the folder is not a folder, or a file could not be read.
"""

__all__ = [
    "EXIT_FAILED",
    "EXIT_OK",
    "EXIT_USAGE",
    "SUFFIX",
    "failure",
    "find",
    "main",
    "run",
]

import argparse
from collections.abc import Sequence
import os
from pathlib import Path
import sys
from typing import TextIO

from javacheck.syntax.parse import parse

SUFFIX = ".java"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2


def find(folder: Path) -> tuple[list[Path], list[Path]]:
    """List the files to parse and the links that are skipped.

    Args:
        folder: The folder to look under.

    Returns:
        The `.java` files and the symbolic links named `.java` or
        pointing anywhere, each in sorted order, as paths below folder.
    """
    files: list[Path] = []
    links: list[Path] = []
    for top, dirs, names in os.walk(folder, followlinks=False):
        here = Path(top)
        dirs.sort()
        links.extend(
            here / directory
            for directory in dirs
            if (here / directory).is_symlink()
        )
        for name in sorted(names):
            path = here / name
            if path.is_symlink():
                links.append(path)
            elif name.endswith(SUFFIX):
                files.append(path)
    return sorted(files), sorted(links)


def failure(data: bytes) -> tuple[str, str] | None:
    """Parse one file.

    Args:
        data: The bytes of the file.

    Returns:
        The state and the kind of error, or None when it parsed.
    """
    result = parse(data)
    if result.error is None:
        return None
    return result.state, result.error.kind


def _scan(folder: Path, files: Sequence[Path], out: TextIO) -> int | None:
    # Parse each file and print each failure. Give the number of files
    # that failed, or None when a file cannot be read.
    failed = 0
    for path in files:
        try:
            found = failure(path.read_bytes())
        except OSError as error:
            print(
                f"{path.relative_to(folder).as_posix()}: {error.strerror}",
                file=sys.stderr,
            )
            return None
        if found is not None:
            failed += 1
            print(
                f"{path.relative_to(folder).as_posix()}: "
                f"{found[0]}: {found[1]}",
                file=out,
            )
    return failed


def run(folder: Path, out: TextIO) -> int:
    """Parse the files under a folder and print the report.

    Args:
        folder: The folder.
        out: Where the report is written.

    Returns:
        The exit code.
    """
    if folder.is_symlink() or not folder.is_dir():
        print(f"{folder}: not a folder", file=sys.stderr)
        return EXIT_USAGE
    files, links = find(folder)
    failed = _scan(folder, files, out)
    if failed is None:
        return EXIT_USAGE
    for path in links:
        print(
            f"{path.relative_to(folder).as_posix()}: skipped: symbolic link",
            file=out,
        )
    print(f"files: {len(files)}", file=out)
    print(f"parsed: {len(files) - failed}", file=out)
    print(f"failed: {failed}", file=out)
    print(f"skipped: {len(links)}", file=out)
    return EXIT_FAILED if failed else EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    """Run the tool.

    Args:
        argv: The arguments, or None for the command line.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(
        prog="parse_files", description=__doc__.split("\n")[0]
    )
    parser.add_argument("folder", type=Path, help="the folder to look under")
    args = parser.parse_args(argv)
    return run(args.folder, sys.stdout)


if __name__ == "__main__":
    sys.exit(main())
