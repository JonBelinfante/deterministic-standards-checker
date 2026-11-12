"""Run every test with each test named, and keep the output in a log.

    python3 -B -m tools.test_log [LOG-FOLDER]          (make py-test-log)

The output is shown as it happens and is also written to LOG-FOLDER/py-test-<UTC time>.log, and copied to
LOG-FOLDER/py-test-latest.log. The default folder is `logs`, which git does not keep. The exit status is the tests' own:
0 if every test passed, 1 if not.

This is a developer's record of a test run, with the time it started. It is not part of the checker, and it is not the
checker's trail (`check --trail`), which holds no times.
"""
from __future__ import annotations

import contextlib
import datetime
import os
import sys
import unittest

from bashcheck import version


class Tee:
    """Writes to the screen and to the log."""

    def __init__(self, *streams) -> None:
        self.streams = streams

    def write(self, text: str) -> int:
        for stream in self.streams:
            stream.write(text)
            stream.flush()
        return len(text)

    def flush(self) -> None:
        for stream in self.streams:
            stream.flush()


def main(argv: list) -> int:
    folder = argv[0] if argv else "logs"
    os.makedirs(folder, exist_ok=True)
    started = datetime.datetime.now(datetime.timezone.utc)
    name = os.path.join(folder, "py-test-" + started.strftime("%Y%m%dT%H%M%SZ") + ".log")
    with open(name, "w", encoding="utf-8") as log:
        tee = Tee(sys.stdout, log)
        tee.write(f"started: {started.strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
        tee.write(f"python: {sys.version.split()[0]}\n")
        tee.write(f"checker: {version.NAME} {version.VERSION}\n\n")
        suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
        with contextlib.redirect_stdout(tee), contextlib.redirect_stderr(tee):
            result = unittest.TextTestRunner(stream=tee, verbosity=2).run(suite)
        status = 0 if result.wasSuccessful() else 1
        tee.write(f"\nexit status: {status}\n")
    with open(name, encoding="utf-8") as log, open(os.path.join(folder, "py-test-latest.log"), "w", encoding="utf-8") as latest:
        latest.write(log.read())
    print(f"log: {name}")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
