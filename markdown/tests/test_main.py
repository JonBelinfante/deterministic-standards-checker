# python-kind: test
"""The module that runs the checker as a program."""

import contextlib
import io
import runpy
import unittest
from unittest import mock

from markdowncheck import version


class TheProgram(unittest.TestCase):
    def test_it_exits_with_the_code_of_the_command_line(self):
        with contextlib.ExitStack() as stack:
            stack.enter_context(
                mock.patch("sys.argv", ["markdowncheck", "version"])
            )
            raw = io.BytesIO()
            out = io.TextIOWrapper(raw, encoding="ascii")
            stack.enter_context(mock.patch("sys.stdout", out))
            stack.enter_context(
                mock.patch("sys.stderr", io.TextIOWrapper(io.BytesIO()))
            )
            caught = stack.enter_context(self.assertRaises(SystemExit))
            runpy.run_module("markdowncheck", run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
        out.flush()
        self.assertEqual(
            raw.getvalue(),
            f"markdowncheck {version.__version__}\n".encode("utf-8"),
        )
        self.assertEqual(out.encoding, "utf-8")
