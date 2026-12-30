# python-kind: test
"""The module that runs as a script (A-5; reading 29; PRD AC1).

Standard output and standard error are UTF-8 whatever the locale, so
the bytes of a verdict do not depend on it. A character UTF-8 cannot
write comes out as a backslash escape.
"""

import contextlib
import io
import os
import runpy
import subprocess
import sys
import unittest
from unittest import mock
import warnings

from javacheck import __main__ as entry
from tests.test_system_support import JAVA_FOLDER, WithFolder

NOT_UTF_8 = "en_US.ISO8859-1"


def _stream() -> io.TextIOWrapper:
    # Make a text stream that a Latin-1 locale would give.
    #
    # Returns:
    #     A stream over bytes that is not UTF-8, as under
    #     `en_US.ISO8859-1`.
    return io.TextIOWrapper(io.BytesIO(), encoding="latin-1")


def _speak(argv: list[str]) -> int:
    # Write a lone surrogate and a Chinese character, as `cli.main`.
    #
    # Args:
    #     argv: The arguments, not used.
    #
    # Returns:
    #     The exit code 1.
    print("a\ud800b \u4e2d", file=sys.stdout)
    print("c\ud800d", file=sys.stderr)
    return 1 + 0 * len(argv)


class TheModuleAsAScript(unittest.TestCase):
    """The entry point sets both streams to UTF-8."""

    def _run(self, *argv: str) -> tuple[int, bytes, bytes]:
        out = _stream()
        err = _stream()
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch("sys.argv", ["javacheck", *argv]))
            stack.enter_context(mock.patch("sys.stdout", out))
            stack.enter_context(mock.patch("sys.stderr", err))
            stack.enter_context(warnings.catch_warnings())
            warnings.simplefilter("ignore", RuntimeWarning)
            caught = stack.enter_context(self.assertRaises(SystemExit))
            runpy.run_module("javacheck", run_name="__main__")
        out.flush()
        err.flush()
        return (
            caught.exception.code,
            out.buffer.getvalue(),
            err.buffer.getvalue(),
        )

    def test_the_module_runs_as_a_script(self):
        code, out, err = self._run("version")
        self.assertEqual((code, err), (0, b""))
        self.assertIn(b"javacheck", out)

    def test_both_streams_are_set_to_utf_8(self):
        out = _stream()
        err = _stream()
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch("sys.stdout", out))
            stack.enter_context(mock.patch("sys.stderr", err))
            stack.enter_context(
                mock.patch("javacheck.cli.main", return_value=0)
            )
            self.assertEqual(entry.main(), 0)
        self.assertEqual((out.encoding, err.encoding), ("utf-8", "utf-8"))
        self.assertEqual((out.errors, err.errors), ("backslashreplace",) * 2)

    def test_a_character_utf_8_cannot_write_is_escaped(self):
        out = _stream()
        err = _stream()
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch("sys.stdout", out))
            stack.enter_context(mock.patch("sys.stderr", err))
            stack.enter_context(mock.patch("javacheck.cli.main", _speak))
            self.assertEqual(entry.main(), 1)
            out.flush()
            err.flush()
        self.assertEqual(out.buffer.getvalue(), b"a\\ud800b \xe4\xb8\xad\n")
        self.assertEqual(err.buffer.getvalue(), b"c\\ud800d\n")


class TheOutputUnderAnotherLocale(WithFolder):
    """A process under a locale that is not UTF-8 writes UTF-8."""

    populate = False

    def _process(self, name: str, form: str) -> tuple[int, bytes, bytes]:
        environment = {
            "PATH": os.environ.get("PATH", ""),
            "PYTHONPATH": str(JAVA_FOLDER),
            "LC_ALL": NOT_UTF_8,
            "LANG": NOT_UTF_8,
        }
        done = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "javacheck",
                "check",
                "--root",
                str(self.root),
                "--format",
                form,
                name,
            ],
            capture_output=True,
            env=environment,
            cwd=str(self.root),
            check=False,
            timeout=120,
        )
        return done.returncode, done.stdout, done.stderr

    def test_a_name_that_is_not_ascii_is_written_as_utf_8(self):
        name = "caf\u00e9/\u4e2d\u6587.java"
        self.write(name, b"// java-kind: library\nclass A {}\n")
        for form in ("json", "text"):
            with self.subTest(form=form):
                code, out, err = self._process(name, form)
                self.assertEqual((code, err), (1, b""))
                self.assertIn(name.encode("utf-8"), out)
