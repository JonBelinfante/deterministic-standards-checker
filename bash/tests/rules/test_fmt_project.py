# python-kind: test
"""Tests of the FMT rules against the project's own scripts."""

import glob
from pathlib import Path
import unittest

from tests.helpers import DATA, ROOT, TESTDATA, run_rules
from tests.rules.fmt_support import F1, F2, FMT, found, where


def read(*parts):
    """Return the text of a file.

    Args:
        *parts: The parts of the path.

    Returns:
        The file text.
    """
    return Path(*parts).read_text(encoding="utf-8")


def golden_cases():
    """Yield each golden case of the eight rules.

    Yields:
        The rule identifier and the path of the case.
    """
    for number in range(1, 9):
        rule = f"FMT-00{number}"
        for kind in ("pass", "fail"):
            pattern = Path(TESTDATA, "golden", f"BSH-{rule}", kind, "*.sh")
            for path in sorted(glob.glob(str(pattern))):
                yield rule, path


def mangled_cases():
    """Yield each reformatted variant.

    Yields:
        The kind of change and the path of the file.
    """
    for kind in ("indent4", "case-not-indented", "tabs"):
        pattern = Path(TESTDATA, "mangled", f"*.{kind}.sh")
        for path in sorted(glob.glob(str(pattern))):
            yield kind, path


class AgainstTheProject(unittest.TestCase):
    """The golden cases and reference scripts decide what is meant."""

    root = ROOT

    def test_golden_cases_of_all_eight_rules(self):
        seen = 0
        for rule, path in golden_cases():
            seen += 1
            want = [
                tuple(int(number) for number in word.split(":"))
                for word in read(path[:-3] + ".expected").split()
            ]
            with self.subTest(case=str(Path(path).relative_to(self.root))):
                self.assertEqual(where(read(path), rule), want)
        self.assertGreaterEqual(seen, 20)

    def test_reference_scripts_have_no_findings(self):
        paths = sorted(glob.glob(str(Path(TESTDATA, "comfort", "*.sh"))))
        paths.append(str(Path(TESTDATA, "format", "constructs.sh")))
        self.assertEqual(
            len(paths), 9
        )  # seven comfort scripts, runtime.sh and the constructs file
        for path in paths:
            with self.subTest(file=Path(path).name):
                self.assertEqual(found(read(path)), [])

    def test_layout_scenarios_snapshot(self):
        expected = {
            "brace-next-line": [(F1, 7), (F2, 8)],
            "case-forms": [(F1, 7), (F2, 8), (F1, 9)],
            "comments": [],
            "deep": [],
            "multiline-string": [],
            "one-liners": [],
            "pipeline": [],
            "semicolon-bodies": [],
            "elif-chain": [(F2, 3), (F2, 5)],
            "group-redirect": [(F1, 4), (F1, 10)],
            "heredoc": [(F1, 7)],
            "nested-subshell": [(F1, 8), (F1, 9)],
            "substitution": [(F1, 7)],
            "then-on-next-line": [(F2, 4), (F1, 7)],
            "top-level": [(F1, 1), (F1, 5)],
        }
        for name, want in expected.items():
            with self.subTest(file=name):
                self.assertEqual(
                    found(read(str(Path(DATA, "layout", name + ".sh")))), want
                )

    def test_reformatted_variants_are_all_caught_where_indentation_differs(
        self,
    ):
        for kind, path in mangled_cases():
            with self.subTest(file=Path(path).name):
                text = read(path)
                result = found(text)
                if kind == "tabs":
                    self.assertEqual(result, [])  # LAY-001 owns tabs
                else:
                    self.assertTrue(result)


class IsolatedCases(unittest.TestCase):
    """One construct per file, so each result stands alone.

    The results are in tests/data/cases/expected.txt.
    """

    def test_every_case_matches_the_reviewed_results(self):
        with open(
            str(Path(DATA, "cases", "expected.txt")), encoding="utf-8"
        ) as handle:
            expected = dict(
                line.rstrip("\n").split(": ", 1)
                for line in handle
                if line.strip()
            )
        names = sorted(
            Path(path).name[:-3]
            for path in glob.glob(str(Path(DATA, "cases", "*.sh")))
        )
        self.assertEqual(names, sorted(expected))
        self.assertGreaterEqual(len(names), 81)
        for name in names:
            text = read(str(Path(DATA, "cases", name + ".sh")))
            got = " ".join(
                f"{finding.rule}@{finding.line}:{finding.col}"
                for finding in run_rules(list(FMT.values()), text)
            )
            with self.subTest(case=name):
                self.assertEqual(got, expected[name])
