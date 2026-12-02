# python-kind: test
"""The reference results for the schema validator (section 4).

For 30 invalid files, the checker reports the same failing paths as the
official JSON Schema validator did in one run (tools/reference_run.py).
The official run is not repeated here; its results are recorded in
testdata/reference/expected.json.
"""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
from unittest import mock
import unittest

from composecheck.schema import pin
from composecheck.schema.validator import tree_problems
from composecheck.yaml.parser import parse
from tools import reference_current, reference_digest

REFERENCE = Path(__file__).resolve().parent.parent / "testdata" / "reference"


def checker_paths(path: Path):
    """The failing paths as the checker reports them.

    They are normalised as in tools/reference_run.py.
    """
    tree = parse(path.read_bytes()).tree
    found = set()
    for problem in tree_problems(tree):
        if problem.message.startswith(
            ("is not allowed here", "duplicates an earlier item")
        ):
            found.add(
                problem.path.rsplit("/", 1)[0] if "/" in problem.path else ""
            )
        else:
            found.add(problem.path)
    return sorted(found)


class TheReferenceResults(unittest.TestCase):
    def setUp(self):
        self.recorded = json.loads(
            (REFERENCE / "expected.json").read_text(encoding="utf-8")
        )

    def test_the_run_used_the_pinned_schema(self):
        self.assertEqual(self.recorded["versions"]["schemaSha256"], pin.SHA256)

    def test_there_are_thirty_invalid_files_and_each_is_invalid(self):
        self.assertEqual(len(self.recorded["failingPaths"]), 30)
        for name, paths in self.recorded["failingPaths"].items():
            with self.subTest(file=name):
                self.assertTrue(paths)

    def test_the_checker_reports_the_same_failing_paths_as_the_official_validator(self):
        for name, paths in self.recorded["failingPaths"].items():
            with self.subTest(file=name):
                self.assertEqual(
                    checker_paths(REFERENCE / "invalid" / name), paths
                )


class TheRecordIsCurrent(unittest.TestCase):
    """The recorded official results name a digest of their inputs.

    A changed schema or invalid file therefore cannot pass with stale
    results; the rerun itself needs two third-party packages and is
    `make py-reference`.
    """

    def test_the_recorded_digest_is_the_digest_of_the_inputs_now(self):
        self.assertEqual(
            reference_digest.recorded_inputs_sha256(),
            reference_digest.inputs_sha256()
        )

    def test_both_recorded_files_state_the_same_digest(self):
        official = json.loads(
            (REFERENCE / "official.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            official["versions"]["inputsSha256"],
            reference_digest.recorded_inputs_sha256()
        )

    def run_current(self, recorded):
        out = io.StringIO()
        with mock.patch.object(
            reference_digest, "recorded_inputs_sha256", return_value=recorded
        ), contextlib.redirect_stdout(out):
            return reference_current.main(), out.getvalue()

    def test_the_current_check_says_whether_a_rerun_is_needed(self):
        self.assertEqual(
            self.run_current(reference_digest.inputs_sha256())[0], 0
        )
        code, text = self.run_current("")
        self.assertEqual(code, 1)
        self.assertIn("out of date", text)

    def test_a_changed_input_changes_the_digest(self):
        before = reference_digest.inputs_sha256()
        with mock.patch.object(
            reference_digest,
            "REFERENCE",
            REFERENCE.parent / "reference-elsewhere"
        ):
            self.assertNotEqual(reference_digest.inputs_sha256(), before)
