# python-kind: test
"""Surveying two commits of a repository and comparing them."""

import io
import json
import runpy
import subprocess
import unittest
from unittest import mock

from survey import cli, history
from survey.tests.helpers import Folder, lines_of

GIT_SECONDS = 60
BEFORE = lines_of(
    "def f(a, b):",
    "    x = '%s' % a",
    "    return x",
)
AFTER = lines_of(
    "def f(a):",
    "    return f'{a}'",
)


def git(folder: Folder, *arguments: str) -> None:
    """Run git in a test's folder.

    Args:
        folder: The folder.
        *arguments: The arguments after `git`.
    """
    subprocess.run(
        ["git", "-C", str(folder.root), *arguments],
        check=True, capture_output=True, timeout=GIT_SECONDS,
    )


class TheChange(unittest.TestCase):
    def test_counts_change_by_whole_numbers(self):
        self.assertEqual(history.change(3, 5), "+2")
        self.assertEqual(history.change(5, 3), "-2")

    def test_rates_change_by_tenths(self):
        self.assertEqual(history.change("1.5", "0.2"), "-1.3")
        self.assertEqual(history.change("0.2", "10.0"), "+9.8")

    def test_the_family_of_a_rule(self):
        self.assertEqual(history.family("PYT-PERF-006"), "PYT-PERF")


class TheHistory(unittest.TestCase):
    def setUp(self):
        self.folder = Folder()
        self.addCleanup(self.folder.close)
        git(self.folder, "init", "-q")
        git(self.folder, "config", "user.email", "survey@example.invalid")
        git(self.folder, "config", "user.name", "Survey")
        for tag, source in (("before", BEFORE), ("after", AFTER)):
            self.folder.write("pkg/a.py", source)
            git(self.folder, "add", ".")
            git(self.folder, "commit", "-q", "-m", tag)
            git(self.folder, "tag", tag)

    def arguments(self) -> list[str]:
        """Give the arguments of a history run on the test repository.

        Returns:
            The arguments.
        """
        return [
            "history", "--repo", str(self.folder.root),
            "--before", "before", "--after", "after", "pkg",
        ]

    def test_the_comparison_shows_the_change(self):
        out = io.StringIO()
        self.assertEqual(cli.main(self.arguments(), out), 0)
        text = out.getvalue()
        self.assertIn("| Unused parameters | 1 | 0 | -1 |", text)
        self.assertIn("| PYT-IDIOM |", text)

    def test_the_json_holds_both_summaries(self):
        target = self.folder.root / "out.json"
        markdown = self.folder.root / "out.md"
        out = io.StringIO()
        cli.main([*self.arguments(), "--json", str(target),
                  "--markdown", str(markdown)], out)
        document = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(sorted(document), [
            "after", "before", "tool", "version",
        ])
        self.assertEqual(out.getvalue(), "")
        self.assertTrue(markdown.read_text(encoding="utf-8").startswith("#"))

    def test_an_unknown_commit_stops_the_run(self):
        with self.assertRaises(subprocess.CalledProcessError):
            history.extract(self.folder.root, "nothing", ["pkg"],
                            self.folder.root / "out")


class TheCommandLine(unittest.TestCase):
    def setUp(self):
        self.folder = Folder()
        self.addCleanup(self.folder.close)
        self.folder.write("pkg/a.py", BEFORE)

    def test_a_survey_writes_markdown_by_default(self):
        out = io.StringIO()
        code = cli.main(
            ["python", "--root", str(self.folder.root), "pkg"], out
        )
        self.assertEqual(code, 0)
        self.assertTrue(out.getvalue().startswith("# Survey of Python code"))

    def test_a_survey_writes_json_when_asked(self):
        target = self.folder.root / "out.json"
        cli.main(["python", "--root", str(self.folder.root),
                  "--json", str(target), "pkg"], io.StringIO())
        document = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(len(document["unused"]["parameters"]), 1)

    def test_the_module_runs_as_a_script(self):
        argv = ["survey", "python", "--root", str(self.folder.root), "pkg"]
        with (
            mock.patch("sys.argv", argv),
            mock.patch("sys.stdout"),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_module("survey", run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
