#!/usr/bin/env python3
# python-kind: script
"""Check the single file before a release.

Usage:
    python3.12 -B -m tools.release_check

The file is built twice into separate folders, and the bytes and the
checksum must be the same. Then the first copy is run with only the
interpreter (`python3 -I`), from a folder of its own, on the reference
files. It must exit with 0, and every file must conform.

Exit codes:
    0  the build is reproducible and it runs alone.
    1  the two builds differ, or the file does not run as it should.
"""

__all__ = [
    "ARCHIVE",
    "COMFORT",
    "CONFORMS",
    "EXIT_OK",
    "EXIT_PROBLEM",
    "PREFIX",
    "ROOT",
    "RUN_SECONDS",
    "SHOWN",
    "fail",
    "main",
    "run_alone",
]

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

from tools import build_zipapp
from tools.release_common import reference_files

EXIT_OK = 0
EXIT_PROBLEM = 1
ROOT = build_zipapp.ROOT
COMFORT = ROOT / "testdata" / "comfort"
ARCHIVE = build_zipapp.ARCHIVE
RUN_SECONDS = 120
CONFORMS = "conforms to"
PREFIX = "release-check: "
SHOWN = 16


def fail(message: str) -> int:
    """Say what is wrong.

    Args:
        message: The words.

    Returns:
        The exit code for a problem.
    """
    print(f"{PREFIX}{message}", file=sys.stderr)
    return EXIT_PROBLEM


def run_alone(archive: Path, folder: Path, names: list[str]) -> str:
    """Run the file with only the interpreter, in another folder.

    Args:
        archive: The file.
        folder: The folder to run in.
        names: The reference files, relative to the comfort folder.

    Returns:
        An empty string when it ran well, and the reason otherwise.
    """
    done = subprocess.run(
        [
            sys.executable,
            "-I",
            str(archive),
            "check",
            "--root",
            str(COMFORT),
            *names,
        ],
        cwd=folder,
        capture_output=True,
        text=True,
        check=False,
        timeout=RUN_SECONDS,
    )
    if done.returncode != 0:
        output = done.stdout + done.stderr
        return f"the file exited {done.returncode}:\n{output}"
    if done.stdout.count(CONFORMS) != len(names):
        return f"expected {len(names)} files to conform:\n{done.stdout}"
    return ""


def main() -> int:
    """Build twice, compare, and run the first build alone.

    Returns:
        The exit code.
    """
    names = reference_files(COMFORT, ".java")
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        first = build_zipapp.build(base / "one")
        second = build_zipapp.build(base / "two")
        if first != second:
            return fail("two builds give different checksums")
        archive = base / "one" / ARCHIVE
        if hashlib.sha256(archive.read_bytes()).hexdigest() != first:
            return fail("the checksum does not match the bytes")
        reason = run_alone(archive, base, names)
        if reason:
            return fail(reason)
    print(f"{PREFIX}reproducible ({first[:SHOWN]}...), and it runs alone")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
