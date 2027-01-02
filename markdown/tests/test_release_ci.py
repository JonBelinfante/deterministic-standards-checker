# python-kind: test
"""The comparison with the CI build's checksum, run against fakes."""

from pathlib import Path
import tempfile
import unittest

from tools import release_ci
from tools.release_common import ReleaseError

HEAD = "abc123"
RUN_ID = "987"


class TheCiComparison(unittest.TestCase):
    def setUp(self):
        self._folder = tempfile.TemporaryDirectory()
        self.addCleanup(self._folder.cleanup)
        self.folder = Path(self._folder.name)
        self.local = self.folder / "local.sha256"
        self.local.write_text("aaaa  javacheck.pyz\n", encoding="utf-8")
        self.commands: list[list[str]] = []

    def _run(self, ci_sum: str, listed: str = RUN_ID):
        def run(command, *, capture=False):
            self.commands.append(command)
            if command[:2] == ["git", "rev-parse"]:
                return HEAD
            if command[:3] == ["gh", "run", "list"]:
                return listed
            (self.folder / release_ci.CHECKSUM_FILE).write_text(
                f"{ci_sum}  javacheck.pyz\n", encoding="utf-8"
            )
            return ""
        return run

    def test_the_same_checksum_passes(self):
        got = release_ci.check_against_ci(
            self.local, self.folder, self._run("aaaa")
        )
        self.assertEqual(got, "aaaa")
        self.assertIn(HEAD, self.commands[1])
        self.assertIn(RUN_ID, self.commands[2])

    def test_a_different_checksum_is_refused(self):
        with self.assertRaises(ReleaseError) as caught:
            release_ci.check_against_ci(
                self.local, self.folder, self._run("bbbb")
            )
        self.assertIn("bbbb", str(caught.exception))

    def test_no_green_run_is_refused(self):
        for listed in ("", "null"):
            with self.subTest(listed=listed):
                with self.assertRaises(ReleaseError) as caught:
                    release_ci.check_against_ci(
                        self.local, self.folder, self._run("aaaa", listed)
                    )
                self.assertIn(HEAD, str(caught.exception))
