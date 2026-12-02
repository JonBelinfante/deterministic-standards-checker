#!/usr/bin/env python3
# python-kind: script
"""Run every test with each test named, and keep the output in a log.

Usage:
    python3 -B -m tools.test_log [LOG-FOLDER]

The output is shown as it happens. It is also written to
LOG-FOLDER/py-test-<UTC time>.log, and copied to
LOG-FOLDER/py-test-latest.log. The default folder is `logs`, which git
does not keep.

This is a developer's record of a test run, with the time it started.
It is not part of the checker, and it is not the trail of the checker
(`check --trail`), which holds no times.

Exit codes:
    0  every test passed.
    1  a test failed.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
from pathlib import Path
import sys
from typing import TextIO
import unittest

from bashcheck import version

ENCODING = "utf-8"
NEWLINE = "\n"
DEFAULT_FOLDER = "logs"
EXIT_OK = 0
EXIT_FAILED = 1
STAMP = "%Y%m%dT%H%M%SZ"
ISO = "%Y-%m-%dT%H:%M:%SZ"
VERBOSITY = 2


class Tee:
    """Write to the screen and to the log.

    Attributes:
        streams: The streams that are written to.
    """

    def __init__(self, *streams: TextIO) -> None:
        """Keep the streams that are written to.

        Args:
            *streams: The streams.
        """
        self.streams = streams

    def write(self, text: str) -> int:
        """Write the text to every stream.

        Args:
            text: The text.

        Returns:
            The number of characters.
        """
        for stream in self.streams:
            stream.write(text)
            stream.flush()
        return len(text)

    def flush(self) -> None:
        """Flush every stream."""
        for stream in self.streams:
            stream.flush()


def run_tests(tee: Tee) -> bool:
    """Run every test, showing and logging the output.

    Args:
        tee: Where the output goes.

    Returns:
        True when every test passed.
    """
    suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
    with contextlib.redirect_stdout(tee), contextlib.redirect_stderr(tee):
        runner = unittest.TextTestRunner(stream=tee, verbosity=VERBOSITY)
        return runner.run(suite).wasSuccessful()


def main() -> int:
    """Run the tests and keep the log.

    Returns:
        The exit code of the tests.
    """
    parser = argparse.ArgumentParser(prog="test_log")
    parser.add_argument("folder", nargs="?", default=DEFAULT_FOLDER)
    folder = Path(parser.parse_args().folder)
    folder.mkdir(parents=True, exist_ok=True)
    started = datetime.datetime.now(datetime.timezone.utc)
    name = folder / f"py-test-{started.strftime(STAMP)}.log"
    with name.open("w", encoding=ENCODING) as log:
        tee = Tee(sys.stdout, log)
        tee.write(f"started: {started.strftime(ISO)}{NEWLINE}")
        tee.write(f"python: {sys.version.split()[0]}{NEWLINE}")
        tee.write(f"checker: {version.NAME} {version.VERSION}{NEWLINE}"
                  f"{NEWLINE}")
        status = EXIT_OK if run_tests(tee) else EXIT_FAILED
        tee.write(f"{NEWLINE}exit status: {status}{NEWLINE}")
    latest = folder / "py-test-latest.log"
    latest.write_text(name.read_text(encoding=ENCODING), encoding=ENCODING)
    print(f"log: {name}")
    return status


if __name__ == "__main__":
    sys.exit(main())
