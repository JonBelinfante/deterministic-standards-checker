# python-kind: test
"""Test that a trail which cannot be kept is an error, never half one.

Part of the trail tests (decision 017, PRD F11 and AC22); see the test
strategy, section 8.2.
"""
from __future__ import annotations

import builtins
import io
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from bashcheck import cli
from bashcheck.sources import remove_file, write_file
from tests.trail_support import BAD, SMALL, go, inputs


def _refuse_removal(path):
    """Refuse to remove a file.

    Args:
        path: The file.

    Raises:
        PermissionError: Always.
    """
    raise PermissionError(13, "Permission denied", path)


class ATrailThatCannotBeKeptIsAnError(unittest.TestCase):
    def test_a_folder_that_does_not_exist(self):
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(
            [
                "check",
                "--root",
                "/r",
                "--trail",
                "/no/such/folder/out.trail",
                "/r/a.sh",
            ],
            out,
            err,
            reader=lambda path: SMALL,
        )
        self.assertEqual((code, out.getvalue()), (2, ""))
        self.assertIn("its folder does not exist", err.getvalue())

    def test_the_trail_may_not_be_one_of_the_inputs(self):
        ran = go(inputs(a_sh=SMALL), trail="/r/a.sh")
        self.assertEqual((ran.code, ran.out), (2, ""))
        self.assertIn("is one of the input files", ran.err)
        self.assertEqual(
            (ran.written, ran.removed), ({}, [])
        )  # nothing touched

    def test_a_pass_still_fails_the_run_when_the_trail_cannot_be_written(self):
        ran = go(inputs(a_sh=SMALL), fail_write="No space left on device")
        self.assertEqual((ran.code, ran.out), (2, ""))
        self.assertIn("cannot write the trail", ran.err)
        self.assertIn("No space left on device", ran.err)

    def test_no_verdict_is_printed_when_the_trail_cannot_be_kept(self):
        ran = go(inputs(a_sh=BAD), fail_write="Permission denied")
        self.assertEqual(ran.out, "")

    def test_an_old_trail_is_removed_before_the_work_starts(self):
        ran = go(inputs(a_sh=SMALL))
        self.assertEqual(ran.removed, ["/t/out.trail"])

    def test_a_trail_that_cannot_be_removed_is_an_error(self):
        out, err = io.StringIO(), io.StringIO()

        with mock.patch("bashcheck.sources.os.path.isdir", return_value=True):
            code = cli.main(
                [
                    "check",
                    "--root",
                    "/r",
                    "--trail",
                    "/t/out.trail",
                    "/r/a.sh",
                ],
                out,
                err,
                reader=lambda name: SMALL,
                remover=_refuse_removal,
            )
        self.assertEqual((code, out.getvalue()), (2, ""))
        self.assertIn("cannot write the trail", err.getvalue())


class AFileIsWholeOrAbsent(unittest.TestCase):
    def test_a_write_that_fails_part_way_leaves_no_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder, "out.trail"))
            real_open = builtins.open

            class Failing:
                """A file whose write fails part way.

                Attributes:
                    handle: The real file.
                """

                def __init__(self, handle):
                    self.handle = handle

                def __enter__(self):
                    return self

                def __exit__(self, *exc):
                    self.handle.close()

                def write(self, data):
                    self.handle.write(data[:5])
                    raise OSError(28, "No space left on device")

            def spy(file, mode="r", *args, **kwargs):
                handle = real_open(file, mode, *args, **kwargs)
                return Failing(handle) if "w" in mode else handle

            with mock.patch("builtins.open", spy), self.assertRaises(OSError):
                write_file(path, b"0123456789")
            self.assertFalse(Path(path).exists())

    def test_a_write_that_works_leaves_the_whole_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder, "out.trail"))
            write_file(path, b"0123456789")
            with open(path, "rb") as handle:
                self.assertEqual(handle.read(), b"0123456789")

    def test_removing_what_is_not_there_is_fine(self):
        with tempfile.TemporaryDirectory() as folder:
            remove_file(str(Path(folder, "nothing")))
