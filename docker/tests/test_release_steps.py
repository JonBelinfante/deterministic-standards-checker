# python-kind: test
"""The steps of the release (Dockerfile decision 007).

They are tested without git or gh: the commands are run against fakes.
"""
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from unittest import mock
import unittest

from tools import build_plugin, bump_version, release

DOCKER = Path(bump_version.ROOT)
CURRENT = bump_version.current_version(DOCKER)
# a version above the current one, whatever it is


GIT_ANSWERS = (
    (["git", "rev-parse", "--abbrev-ref"], "branch"),
    (["git", "status"], "dirty"),
    (["git", "fetch"], "fetched"),
    (["git", "rev-parse", "HEAD"], "head"),
    (["git", "rev-parse"], "remote"),
)


def _git_answer(answers, command):
    key = next(
        (
            name
            for prefix, name in GIT_ANSWERS
            if command[:len(prefix)] == prefix
        ),
        "tagged_there",
    )
    return answers[key]


class TheReleaseSteps(unittest.TestCase):
    def test_the_tag_must_be_compose_v_and_a_version(self):
        self.assertEqual(release.version_of("dockerfile-v1.2.3"), "1.2.3")
        for bad in ("v1.2.3", "compose-1.2.3", "dockerfile-v1.2"):
            with self.assertRaises(release.ReleaseError, msg=bad):
                release.version_of(bad)

    def test_the_tag_and_the_version_files_must_agree(self):
        release.check_versions("dockerfile-v" + CURRENT)
        with self.assertRaises(release.ReleaseError):
            release.check_versions("dockerfile-v9.9.9")

    def test_disagreeing_places_are_named_before_the_tag_is_compared(self):
        with mock.patch.object(
            release.bump_version,
            "check",
            return_value=["somewhere: says 9, not 1"],
        ), self.assertRaises(release.ReleaseError) as caught:
            release.check_versions("dockerfile-v" + CURRENT)
        self.assertIn("somewhere", str(caught.exception))

    def test_a_failing_command_raises_with_its_output(self):
        with self.assertRaises(release.ReleaseError) as caught:
            release.run(["git", "no-such-command"], capture=True)
        self.assertIn("failed", str(caught.exception))

    def _assert_refused(self, message):
        with self.assertRaisesRegex(release.ReleaseError, message):
            release.check_git_state("dockerfile-v9.9.9")

    def test_the_git_state_is_checked_step_by_step(self):
        answers = {
            "branch": "feature/x",
            "dirty": "",
            "head": "a",
            "remote": "a",
            "tagged_here": 0,
            "tagged_there": "",
            "fetched": "",
        }

        def fake_run(command, cwd=None, capture=False):
            return _git_answer(answers, command)

        def fake_subprocess(command, **kwargs):
            return subprocess.CompletedProcess(command, answers["tagged_here"])

        with mock.patch.object(release, "run", fake_run), mock.patch.object(
            release.subprocess, "run", fake_subprocess
        ):
            self._assert_refused("not main")
            answers["branch"] = "main"
            answers["dirty"] = " M x"
            self._assert_refused("uncommitted")
            answers["dirty"] = ""
            answers["remote"] = "b"
            self._assert_refused("not the same")
            answers["remote"] = "a"
            self._assert_refused("already exists here")
            answers["tagged_here"] = 128
            answers["tagged_there"] = "abc refs/tags/dockerfile-v9.9.9"
            self._assert_refused("already exists on")
            answers["tagged_there"] = ""
            release.check_git_state("dockerfile-v9.9.9")

    def test_the_plugin_archive_holds_the_marketplace(self):
        with tempfile.TemporaryDirectory(dir=bump_version.ROOT) as out:
            relative = str(Path(out).relative_to(bump_version.ROOT))
            build_plugin.build(Path(out) / "plugin")
            path = release.archive_plugin("9.9.9", relative)
            with tarfile.open(Path(bump_version.ROOT) / path) as tar:
                names = tar.getnames()
        self.assertIn(".claude-plugin/marketplace.json", names)
        self.assertIn("dockerfile-standard/bin/dockerfilecheck.pyz", names)

    def test_a_dry_run_builds_and_stops_before_the_tag(self):
        calls = []
        with mock.patch.object(release, "check_versions"), mock.patch.object(
            release, "check_git_state"
        ), mock.patch.object(
            release, "run", lambda command, **kw: calls.append(command) or ""
        ), mock.patch.object(
            release, "archive_plugin", return_value="dist/a.tar.gz"
        ), mock.patch.object(
            release.release_pack, "build", return_value=["p"]
        ), mock.patch.object(release.release_ci, "check_against_ci"):
            release.release("dockerfile-v0.1.0", dry_run=True)
        self.assertEqual(calls, [["make", "py-release"]])

    def test_a_real_run_tags_pushes_and_publishes(self):
        calls = []
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "dist").mkdir()
            (root / "dockerfilecheck").mkdir()
            (root / "dockerfilecheck" / "version.py").write_text(
                "", encoding="utf-8"
            )
            (root / "dist" / "dockerfilecheck.pyz.sha256").write_text(
                "abc  dockerfilecheck.pyz\n", encoding="utf-8"
            )
            with mock.patch.object(
                release, "check_versions"
            ), mock.patch.object(
                release, "check_git_state"
            ), mock.patch.object(
                release,
                "run",
                lambda command, **kw: calls.append(command) or "",
            ), mock.patch.object(
                release,
                "archive_plugin",
                return_value="dist/dockerfile-standard-plugin-0.1.0.tar.gz",
            ), mock.patch.object(
                release.release_pack, "build", return_value=[]
            ), mock.patch.object(
                release.release_ci, "check_against_ci"
            ), mock.patch.object(release, "ROOT", root):
                release.release("dockerfile-v0.1.0", dry_run=False)
        self.assertEqual(
            [call[:2] for call in calls],
            [
                ["make", "py-release"],
                ["git", "tag"],
                ["git", "push"],
                ["gh", "release"],
            ],
        )
        self.assertIn("dockerfilecheck.pyz SHA-256: abc", calls[-1])

    def test_the_command_line_reports_a_problem(self):
        done = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "tools.release",
                "--tag",
                "v1.0.0",
                "--dry-run",
            ],
            cwd=DOCKER,
            capture_output=True,
            text=True,
         check=False, timeout=120)
        self.assertEqual(done.returncode, 1)
        self.assertIn("dockerfile-v", done.stderr)
