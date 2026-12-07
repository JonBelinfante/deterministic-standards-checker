# python-kind: library
"""Run a program with a list."""

__all__ = ["TIMEOUT", "version"]

import subprocess

TIMEOUT = 10


def version() -> str:
    """Ask git for its version.

    Returns:
        The text that git wrote.
    """
    done = subprocess.run(
        ["git", "--version"],
        capture_output=True, text=True, check=True, timeout=TIMEOUT,
    )
    return done.stdout
