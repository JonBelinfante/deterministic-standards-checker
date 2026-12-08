# python-kind: library
"""Run a fixer in a temporary folder."""

__all__ = ["InFolder", "need_black"]

from collections.abc import Callable
import contextlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import textwrap
import unittest

SECONDS = 60


def need_black(case: unittest.TestCase) -> None:
    """Skip without black on a developer machine; fail in CI.

    Args:
        case: The test that needs black.
    """
    if shutil.which("black"):
        return
    if os.environ.get("CI"):
        case.fail("black is not on PATH; CI must install it")
    case.skipTest("black is not on PATH")


class InFolder(unittest.TestCase):
    """A test that works in its own empty folder.

    The folder is made, and becomes the current one, at the first `put`.
    """

    _folder = None

    def _enter(self) -> None:
        # Move into a new folder for the rest of the test.
        if self._folder is None:
            self._folder = tempfile.TemporaryDirectory()
            self.addCleanup(self._folder.cleanup)
            self.addCleanup(os.chdir, Path.cwd())
            os.chdir(self._folder.name)

    def put(self, name: str, text: str) -> str:
        """Write a file, taking the common indent off its text.

        Args:
            name: The file name, with any folders.
            text: Its text.

        Returns:
            The name.
        """
        self._enter()
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")
        return name

    def got(self, name: str) -> str:
        """Read a file of the folder.

        Args:
            name: The file name.

        Returns:
            Its text.
        """
        return Path(name).read_text(encoding="utf-8")

    def call(self, main: Callable[[list[str]], int],
             *arguments: str) -> tuple[int, str, str]:
        """Run a fixer's main function.

        Args:
            main: The function.
            *arguments: Its command line.

        Returns:
            The exit code, and what went to each stream.
        """
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(arguments))
        return code, out.getvalue(), err.getvalue()

    def git(self) -> None:
        """Make the folder a git repository holding its files."""
        for arguments in (("init", "-q"), ("add", "-A")):
            subprocess.run(["git", *arguments], check=True, timeout=SECONDS)
