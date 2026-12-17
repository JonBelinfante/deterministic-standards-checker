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
            out = stack.enter_context(mock.patch("sys.stdout", io.StringIO()))
            caught = stack.enter_context(self.assertRaises(SystemExit))
            runpy.run_module("markdowncheck", run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
        self.assertEqual(
            out.getvalue(), f"markdowncheck {version.__version__}\n"
        )
