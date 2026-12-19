# python-kind: library
"""A small fake repository for the tests of the rule-loop tools."""

from __future__ import annotations

__all__ = ["Repository"]

import contextlib
import io
import json
from pathlib import Path
import tempfile
from types import ModuleType
import unittest
from unittest import mock

ENCODING = "utf-8"


class Repository:
    """A temporary folder that stands in for the repository root.

    Attributes:
        root: The temporary folder.
    """

    def __init__(self, case: unittest.TestCase, tool: ModuleType) -> None:
        """Make the folder and point the tool under test at it.

        Args:
            case: The test, which removes the folder when it ends.
            tool: The module whose ROOT is replaced.
        """
        folder = tempfile.TemporaryDirectory()
        case.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self._tool = tool
        patcher = mock.patch.object(tool, "ROOT", self.root)
        patcher.start()
        case.addCleanup(patcher.stop)

    def write(self, name: str, text: str) -> Path:
        """Write a file under the root.

        Args:
            name: The path from the root.
            text: What the file holds.

        Returns:
            The path of the file.
        """
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding=ENCODING)
        return path

    def call(self, *arguments: str) -> tuple[int, object, str]:
        """Run the tool under test.

        Args:
            *arguments: Its command-line arguments.

        Returns:
            The exit code, the JSON printed or None, and the messages.
        """
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self._tool.main(list(arguments))
        text = out.getvalue()
        return code, json.loads(text) if text else None, err.getvalue()
