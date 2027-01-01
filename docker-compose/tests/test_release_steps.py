# python-kind: test
"""The release pack and the release steps (Compose decision 015).

They are tested without git or gh: the commands are run against fakes.
"""

from __future__ import annotations

import contextlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from unittest import mock
import unittest

from tools import (
    build_plugin,
    bump_version,
    release,
    release_common,
    release_pack,
)

DOCKER = Path(bump_version.ROOT)
CURRENT = bump_version.current_version(DOCKER)
TIMEOUT = 120


def _run_tool(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-B", "-m", *arguments],
        cwd=DOCKER,
        capture_output=True,
        text=True,
        check=False,
        timeout=TIMEOUT,
    )


def _relative_to_root(folder: Path) -> str:
    # The folder as a path from the root of the flavour, which may be
    # outside it.
    root = Path(bump_version.ROOT).resolve()
    steps = [".."] * len(root.parts[1:])
    return str(Path(*steps, *folder.resolve().parts[1:]))


@contextlib.contextmanager
def _fake_git(answers):
    # The git commands answer from the table.
    def fake_run(command, cwd=None, capture=False):
        keys = {
            ("git", "rev-parse", "--abbrev-ref"): "branch",
            ("git", "status"): "dirty",
            ("git", "rev-parse", "HEAD"): "head",
            ("git", "rev-parse"): "remote",
            ("git", "fetch"): None,
        }
        for length in (3, 2):
            start = tuple(command[:length])
            if start in keys:
                key = keys[start]
                return "" if key is None else answers[key]
        return answers["tagged_there"]

    def fake_subprocess(command, **kwargs):
        return subprocess.CompletedProcess(command, answers["tagged_here"])

    run = mock.patch.object(release, "run", fake_run)
    process = mock.patch.object(release.subprocess, "run", fake_subprocess)
    with run, process:
        yield


def _fake_steps(calls):
    # The release steps that touch git and the build are replaced; the
    # commands that are run are recorded.
    return mock.patch.multiple(
        release,
        check_versions=mock.DEFAULT,
        check_git_state=mock.DEFAULT,
        run=lambda command, **kw: calls.append(command) or "",
        archive_plugin=mock.Mock(return_value="dist/a.tar.gz"),
        release_ci=mock.Mock(),
    )


def _fake_pack(files):
    return mock.patch.object(
        release.release_pack, "build", return_value=files
    )


def _built_root(root: Path) -> Path:
    (root / "dist").mkdir()
    (root / "composecheck").mkdir()
    (root / "composecheck" / "version.py").write_text("", encoding="utf-8")
    (root / "dist" / "composecheck.pyz.sha256").write_text(
        "abc  composecheck.pyz\n", encoding="utf-8"
    )
    return root


class ThePack(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.out = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def test_the_pack_text_lists_the_files_and_the_build(self):
        build = {
            "files": [("a.pyz", "abc")],
            "commit": "",
            "python": "3.9",
            "platform": "test",
        }
        text = release_pack.pack_text("# Release 9.9.9\n", "9.9.9", build)
        self.assertIn("compose-v9.9.9", text)
        self.assertIn("| `a.pyz` | `abc` |", text)
        self.assertIn("Commit: `unknown`", text)

    def test_a_missing_record_or_build_is_named(self):
        with self.assertRaises(release_pack.ReleaseError) as caught:
            release_pack.build(DOCKER, "9.9.9", self.out)
        self.assertIn("9.9.9.md is missing", str(caught.exception))
        records = self.out / "records"
        records.mkdir()
        (records / "9.9.9.md").write_text(
            "# Release 9.9.9\n", encoding="utf-8"
        )
        with self.assertRaises(release_pack.ReleaseError) as caught:
            release_pack.build(DOCKER, "9.9.9", self.out, records)
        self.assertIn("not built yet", str(caught.exception))

    def test_the_pack_is_written_with_a_trail(self):
        records = self.out / "records"
        records.mkdir()
        (records / "9.9.9.md").write_text(
            "# Release 9.9.9\n", encoding="utf-8"
        )
        for name in (
            "composecheck.pyz",
            "composecheck.pyz.sha256",
            "compose-standard-plugin-9.9.9.tar.gz"
        ):
            (self.out / name).write_bytes(b"x")
        pack, trail = release_pack.build(DOCKER, "9.9.9", self.out, records)
        self.assertIn("## The build", Path(pack).read_text(encoding="utf-8"))
        self.assertEqual(
            json.loads(Path(trail).read_text(encoding="utf-8"))["result"],
            "conforms"
        )

    def test_a_trail_that_does_not_conform_stops_the_pack(self):
        root = self.out / "root"
        (root / "testdata/comfort").mkdir(parents=True)
        (
            root / "testdata/comfort/.env.example"
        ).write_text("", encoding="utf-8")
        (root / "testdata/comfort/bad.yaml").write_bytes(b"services: [\n")
        with mock.patch.object(release_pack.subprocess, "run") as run:
            run.return_value = subprocess.CompletedProcess(
                [], 1, "findings", ""
            )
            with self.assertRaises(release_pack.ReleaseError):
                release_pack.write_trail(root, self.out / "t.json")

    def test_the_command_line_reports_a_problem(self):
        done = _run_tool(
            "tools.release_pack", "--version", "9.9.9", "--out", self._dir.name
        )
        self.assertEqual(done.returncode, 1)
        self.assertIn("release_pack:", done.stderr)

    def test_run_gives_nothing_when_a_command_fails(self):
        done = release_common.git(DOCKER, "no-such-command")
        self.assertNotEqual(done.returncode, 0)


class TheReleaseSteps(unittest.TestCase):
    def test_the_tag_must_be_compose_v_and_a_version(self):
        self.assertEqual(release.version_of("compose-v1.2.3"), "1.2.3")
        for bad in ("v1.2.3", "compose-1.2.3", "compose-v1.2"):
            with self.assertRaises(release.ReleaseError, msg=bad):
                release.version_of(bad)

    def test_the_tag_and_the_version_files_must_agree(self):
        release.check_versions("compose-v" + CURRENT)
        with self.assertRaises(release.ReleaseError):
            release.check_versions("compose-v9.9.9")

    def test_disagreeing_places_are_named_before_the_tag_is_compared(self):
        patched = mock.patch.object(
            release.bump_version,
            "check",
            return_value=["somewhere: says 9, not 1"]
        )
        refusal = self.assertRaises(release.ReleaseError)
        with patched, refusal as caught:
            release.check_versions("compose-v" + CURRENT)
        self.assertIn("somewhere", str(caught.exception))

    def test_a_failing_command_raises_with_its_output(self):
        with self.assertRaises(release.ReleaseError) as caught:
            release.run(["git", "no-such-command"], capture=True)
        self.assertIn("failed", str(caught.exception))

    def test_the_git_state_is_checked_step_by_step(self):
        answers = {
            "branch": "feature/x",
            "dirty": "",
            "head": "a",
            "remote": "a",
            "tagged_here": 0,
            "tagged_there": "",
        }
        with _fake_git(answers):
            self._refused("not main")
            answers.update(branch="main", dirty=" M x")
            self._refused("uncommitted")
            answers.update(dirty="", remote="b")
            self._refused("not the same")
            answers.update(remote="a")
            self._refused("already exists here")
            answers.update(
                tagged_here=128, tagged_there="abc refs/tags/compose-v9.9.9"
            )
            self._refused("already exists on")
            answers.update(tagged_there="")
            release.check_git_state("compose-v9.9.9")

    def _refused(self, words):
        with self.assertRaisesRegex(release.ReleaseError, words):
            release.check_git_state("compose-v9.9.9")

    def test_the_plugin_archive_holds_the_marketplace(self):
        with tempfile.TemporaryDirectory() as out:
            relative = _relative_to_root(Path(out))
            build_plugin.build(str(Path(out) / "plugin"))
            path = release.archive_plugin("9.9.9", relative)
            with tarfile.open(Path(bump_version.ROOT) / path) as tar:
                names = tar.getnames()
        self.assertIn(".claude-plugin/marketplace.json", names)
        self.assertIn("compose-standard/bin/composecheck.pyz", names)

    def test_a_dry_run_builds_and_stops_before_the_tag(self):
        calls = []
        with _fake_steps(calls), _fake_pack(["p"]):
            release.release("compose-v0.1.0", dry_run=True)
        self.assertEqual(calls, [["make", "py-release"]])

    def test_a_real_run_tags_pushes_and_publishes(self):
        calls = []
        with tempfile.TemporaryDirectory() as folder:
            root = _built_root(Path(folder))
            patched_too = mock.patch.object(release, "ROOT", root)
            with _fake_steps(calls), _fake_pack([]), patched_too:
                release.release("compose-v0.1.0", dry_run=False)
        self.assertEqual(
            [call[:2] for call in calls],
            [
                ["make", "py-release"],
                ["git", "tag"],
                ["git", "push"],
                ["gh", "release"],
            ]
        )
        self.assertIn("composecheck.pyz SHA-256: abc", calls[-1])

    def test_the_command_line_reports_a_problem(self):
        done = _run_tool("tools.release", "--tag", "v1.0.0", "--dry-run")
        self.assertEqual(done.returncode, 1)
        self.assertIn("compose-v", done.stderr)
