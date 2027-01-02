# python-kind: test
"""The release pack and the release tool, run against fakes.

Nothing here uses git, gh or make: the commands are replaced.
"""

import contextlib
import io
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

from tools import bump_version, release, release_pack
from tools.release_common import ReleaseError

ROOT = bump_version.ROOT
CURRENT = bump_version.current_version(ROOT)
NEXT = f"{int(CURRENT.split('.')[0]) + 1}.0.0"


class TheReleasePack(unittest.TestCase):
    def setUp(self):
        self._folder = tempfile.TemporaryDirectory()
        self.out = Path(self._folder.name)

    def tearDown(self):
        self._folder.cleanup()

    def build_files(self):
        (self.out / "markdowncheck.pyz").write_bytes(b"checker")
        (self.out / "markdowncheck.pyz.sha256").write_text(
            "x  y\n", encoding="utf-8")
        archive = self.out / f"markdown-standard-plugin-{NEXT}.tar.gz"
        archive.write_bytes(b"p")

    def test_the_pack_holds_the_record_the_checksums_and_the_trail(self):
        self.build_files()
        records = self.out / "records"
        records.mkdir()
        (records / f"{NEXT}.md").write_text("# Release\n", encoding="utf-8")
        pack, trail = release_pack.build(ROOT, NEXT, self.out, records)
        text = pack.read_text(encoding="utf-8")
        self.assertIn("# Release", text)
        digest = release_pack.sha256_of(self.out / "markdowncheck.pyz")
        self.assertIn(f"| `markdowncheck.pyz` | `{digest}` |", text)
        self.assertIn("markdown-v", text)
        self.assertIn(CURRENT, trail.read_text(encoding="utf-8"))

    def test_a_missing_record_or_build_is_refused(self):
        with self.assertRaises(ReleaseError):
            release_pack.build(ROOT, NEXT, self.out, self.out)
        (self.out / f"{NEXT}.md").write_text("x", encoding="utf-8")
        with self.assertRaises(ReleaseError):
            release_pack.build(ROOT, NEXT, self.out, self.out)

    def test_reference_files_that_do_not_conform_give_no_trail(self):
        with tempfile.TemporaryDirectory() as folder:
            comfort = Path(folder) / "testdata" / "comfort"
            comfort.mkdir(parents=True)
            bad = comfort / "bad.md"
            bad.write_text("no heading here\n", encoding="utf-8")
            with self.assertRaises(ReleaseError):
                release_pack.write_trail(Path(folder), self.out / "t.json")

    def test_an_unknown_commit_is_named_unknown(self):
        text = release_pack.pack_text("r", NEXT, {
            "files": [], "commit": "", "python": "3", "platform": "p"})
        self.assertIn("Commit: `unknown`", text)

    def run_tool(self, *arguments: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with (
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
            mock.patch.object(sys, "argv", ["pack", *arguments]),
        ):
            code = release_pack.main()
        return code, out.getvalue(), err.getvalue()

    def test_the_command_line_reports_a_problem_or_the_paths(self):
        code, _, err = self.run_tool("--version", NEXT, "--out",
                                     str(self.out))
        self.assertEqual(code, 1)
        self.assertIn("release_pack:", err)
        with mock.patch.object(release_pack, "build",
                               return_value=[Path("a"), Path("b")]):
            code, out, _ = self.run_tool("--version", NEXT)
        self.assertEqual((code, out), (0, "a\nb\n"))


class TheRelease(unittest.TestCase):
    def test_a_tag_names_its_version(self):
        self.assertEqual(release.version_of("markdown-v1.2.3"), "1.2.3")
        for tag in ("v1.2.3", "markdown-v1.2", "markdown-v1.2.3-rc"):
            with self.subTest(tag=tag), self.assertRaises(ReleaseError):
                release.version_of(tag)

    def test_the_tag_must_match_the_package_version(self):
        with mock.patch.object(release.bump_version, "check",
                               return_value=[]):
            release.check_versions(f"markdown-v{CURRENT}")
            with self.assertRaises(ReleaseError):
                release.check_versions(f"markdown-v{NEXT}")
        with (
            mock.patch.object(release.bump_version, "check",
                              return_value=["a fault"]),
            self.assertRaises(ReleaseError),
        ):
            release.check_versions(f"markdown-v{CURRENT}")

    def test_a_command_that_fails_is_refused(self):
        self.assertEqual(release.run([sys.executable, "-c", "pass"]), "")
        self.assertEqual(release.run(
            [sys.executable, "-c", "print('x')"], capture=True), "x")
        for capture in (False, True):
            with (
                self.subTest(capture=capture),
                self.assertRaises(ReleaseError),
            ):
                release.run([sys.executable, "-c", "raise SystemExit(3)"],
                            capture=capture)

    def state(self, answers: dict[str, str]):
        def fake(command, *, capture=False, cwd=ROOT):
            return answers.get(" ".join(command), "")
        return mock.patch.object(release, "run", side_effect=fake)

    def test_a_repository_that_is_ready_passes(self):
        ready = {"git rev-parse --abbrev-ref HEAD": "main",
                 "git rev-parse HEAD": "a",
                 "git rev-parse origin/main": "a"}
        with self.state(ready), mock.patch.object(
                release, "tag_exists", return_value=False):
            release.check_git_state("markdown-v1.0.0")

    def test_a_repository_that_is_not_ready_is_refused(self):
        ready = {"git rev-parse --abbrev-ref HEAD": "main",
                 "git rev-parse HEAD": "a",
                 "git rev-parse origin/main": "a"}
        cases = {
            "branch": ({**ready, "git rev-parse --abbrev-ref HEAD": "x"},
                       False),
            "dirty": ({**ready, "git status --porcelain": " M a"}, False),
            "behind": ({**ready, "git rev-parse origin/main": "b"}, False),
            "tag here": (ready, True),
            "tag there": ({**ready, "git ls-remote --tags origin "
                           "refs/tags/markdown-v1.0.0": "abc"}, False),
        }
        for name, (answers, exists) in cases.items():
            with (
                self.subTest(name),
                self.state(answers),
                mock.patch.object(release, "tag_exists",
                                  return_value=exists),
                self.assertRaises(ReleaseError),
            ):
                release.check_git_state("markdown-v1.0.0")

    def test_a_tag_is_found_in_the_repository(self):
        self.assertFalse(release.tag_exists("markdown-v0.0.0-none"))

    def test_the_plugin_archive_has_the_files_and_the_licence(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "markdown"
            plugin = root / "dist" / "plugin" / "a"
            plugin.mkdir(parents=True)
            (plugin / "f.txt").write_text("f", encoding="utf-8")
            for name in release.LICENCE_FILES:
                (Path(folder) / name).write_text(name, encoding="utf-8")
            with mock.patch.object(release, "ROOT", root):
                path = release.archive_plugin("1.0.0")
            with tarfile.open(path) as archive:
                names = archive.getnames()
        self.assertEqual(names, ["a/f.txt", "LICENSE", "NOTICE"])

    def test_a_dry_run_stops_before_the_tag(self):
        with (
            mock.patch.object(release, "check_versions"),
            mock.patch.object(release, "check_git_state"),
            mock.patch.object(release, "run") as run,
            mock.patch.object(release, "archive_plugin"),
            mock.patch.object(release.release_pack, "build",
                              return_value=[Path("p")]),
            mock.patch.object(release, "publish") as publish,
            mock.patch.object(release.release_ci, "check_against_ci"),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            release.release(f"markdown-v{CURRENT}", dry_run=True)
        run.assert_called_once_with(["make", "py-release"])
        publish.assert_not_called()
        self.assertIn("dry run", out.getvalue())

    def test_a_real_release_is_published(self):
        with (
            mock.patch.object(release, "check_versions"),
            mock.patch.object(release, "check_git_state"),
            mock.patch.object(release, "run"),
            mock.patch.object(release, "archive_plugin"),
            mock.patch.object(release.release_pack, "build",
                              return_value=[]),
            mock.patch.object(release, "publish") as publish,
            mock.patch.object(release.release_ci, "check_against_ci"),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            release.release(f"markdown-v{CURRENT}", dry_run=False)
        publish.assert_called_once()

    def test_publishing_tags_pushes_and_creates_the_release(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "dist").mkdir()
            (root / "dist" / "markdowncheck.pyz.sha256").write_text(
                "abc  markdowncheck.pyz\n", encoding="utf-8")
            with (
                mock.patch.object(release, "ROOT", root),
                mock.patch.object(release, "run") as run,
                contextlib.redirect_stdout(io.StringIO()),
            ):
                release.publish("markdown-v1.0.0", "1.0.0", Path("a.tgz"))
        commands = [call.args[0][:3] for call in run.call_args_list]
        self.assertEqual(commands, [["git", "tag", "-a"],
                                    ["git", "push", "origin"],
                                    ["gh", "release", "create"]])

    def test_the_command_line_reports_the_outcome(self):
        for effect, code in ((None, 0), (ReleaseError("no"), 1)):
            with (
                self.subTest(code=code),
                mock.patch.object(release, "release",
                                  side_effect=effect),
                mock.patch.object(sys, "argv",
                                  ["r", "--tag", "markdown-v1.0.0"]),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(release.main(), code)

    def test_the_folder_is_checked(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(release, "ROOT", Path(folder)),
            self.assertRaises(ReleaseError),
        ):
            release.release("markdown-v1.0.0", dry_run=True)
