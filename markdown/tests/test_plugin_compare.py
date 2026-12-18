# python-kind: test
"""Test the plugin comparison tool (PRD AC16)."""
import contextlib
import io
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

from tools import build_plugin, build_zipapp, plugin_compare

ROOT = Path(__file__).resolve().parent.parent
COMFORT = Path(ROOT, "testdata", "comfort")
SCRIPT = "project-guide.md"


class Comparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        base = Path(cls.folder.name)
        build_plugin.build(base / "plugin")
        cls.plugin = base / "plugin" / build_plugin.NAME
        build_zipapp.build(base / "checker")
        cls.checker = base / "checker" / build_zipapp.ARCHIVE
        cls.samples = base / "samples"
        (cls.samples / "one").mkdir(parents=True)
        shutil.copy(COMFORT / SCRIPT, cls.samples / "one" / SCRIPT)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_the_folders_with_scripts_are_listed(self):
        found = plugin_compare.sample_folders(self.samples)
        self.assertEqual(found, [self.samples / "one"])

    def test_the_two_routes_agree(self):
        problems = plugin_compare.compare(
            self.plugin, self.checker, self.samples)
        self.assertEqual(problems, [])

    def test_a_different_checker_file_is_reported(self):
        other = Path(self.folder.name, "other.pyz")
        other.write_bytes(self.checker.read_bytes() + b"x")
        problems = plugin_compare.compare(self.plugin, other, self.samples)
        self.assertTrue(problems[0].endswith(f"as {other}"))

    def test_runs_that_differ_are_named(self):
        found = plugin_compare.differences(
            plugin_compare.Run(0, "a", ""), plugin_compare.Run(1, "b", ""))
        self.assertEqual(
            found, ["exit code differs", "standard output differs"])

    def test_main_says_when_the_routes_agree(self):
        out = io.StringIO()
        with (
            mock.patch.object(plugin_compare, "SAMPLES", self.samples),
            contextlib.redirect_stdout(out),
        ):
            code = plugin_compare.main(
                ["--plugin", str(self.plugin),
                 "--checker", str(self.checker)])
        self.assertEqual(code, 0)
        self.assertIn("agree on 1 folders", out.getvalue())

    def test_main_builds_what_it_is_not_given_and_reports_a_difference(self):
        err = io.StringIO()
        with (
            mock.patch.object(plugin_compare, "SAMPLES", self.samples),
            mock.patch.object(
                plugin_compare, "compare", return_value=["a problem"]),
            contextlib.redirect_stderr(err),
        ):
            code = plugin_compare.main([])
        self.assertEqual(code, 1)
        self.assertIn("plugin-compare: a problem", err.getvalue())
