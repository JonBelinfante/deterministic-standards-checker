#!/usr/bin/env python3
# python-kind: script
"""Write the SHA-256 checksum of each named file.

Usage:
    checksums.py FILE...

Exit codes:
    0  every checksum was written.
    1  a file could not be read.
    2  the arguments were not valid.
"""

import argparse
from collections.abc import Sequence
import hashlib
import logging
import pathlib
import sys

EXIT_OK = 0
EXIT_UNREADABLE = 1
CHUNK = 65536

logger = logging.getLogger(__name__)


def checksum(path: pathlib.Path) -> str:
    """Compute the SHA-256 checksum of a file.

    Args:
        path: The file to read.

    Returns:
        The checksum as lower-case hexadecimal.
    """
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv: Sequence[str] | None = None) -> int:
    """Write the checksum of each named file.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Checksum files.")
    parser.add_argument("files", nargs="+", type=pathlib.Path)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    logging.basicConfig(level=logging.INFO)
    status = EXIT_OK
    for path in arguments.files:
        try:
            print(f"{checksum(path)}  {path}")
        except OSError:
            logger.exception("cannot read %s", path)
            status = EXIT_UNREADABLE
    return status


if __name__ == "__main__":
    sys.exit(main())
