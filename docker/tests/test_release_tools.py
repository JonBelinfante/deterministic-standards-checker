# python-kind: test
"""The release tools (Dockerfile decision 007).

bump_version, release_pack, release and plugin_install. They are tested
without git, gh or claude: the tools take the folder to work in, and the
commands are run against fakes.
"""
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from unittest import mock
import unittest

from tools import (
    build_plugin,
    bump_version,
    plugin_install,
    release,
    release_common,
    release_pack,
    release_text,
)

DOCKER = Path(bump_version.ROOT)
CURRENT = bump_version.current_version(DOCKER)
# a version above the current one, whatever it is
NEXT = str(int(CURRENT.split(".")[0]) + 1) + ".0.0"


def make_root(directory: Path) -> Path:
    """A small copy of docker/ holding what the bump reads and writes.
    """
    for relative, _, _ in bump_version.PLACES + bump_version.README_PLACES:
        target = directory / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(DOCKER / relative, target)
    (directory / "dockerfilecheck" / "data").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(
        DOCKER / "dockerfilecheck/data/rules.json",
        directory / "dockerfilecheck/data/rules.json",
    )
    golden = directory / "testdata/golden/CMP-ENV-001"
    golden.mkdir(parents=True)
    (golden / "clauses.txt").write_text(
        "a\tb\tc\td\n\ne\tf\tg\th\n", encoding="utf-8"
    )
    (directory / "CHANGELOG.md").write_text(
        "# Changelog\n\n## Unreleased\n\n- Something changed.\n\n## "
        + CURRENT + " (1 January 2026)\n\nOld.\n",
        encoding="utf-8",
    )
    return directory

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


class TheRootReadme(unittest.TestCase):
    """The root README states the Dockerfile version in three places.

    The bump raises them (they are places of its own, and the plan test
    above proves it), so this test fails if a place is missing or out of
    date.
    """

    def test_it_names_the_current_compose_release_and_example_output(self):
        text = (DOCKER.parent / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"`dockerfile-v{CURRENT}`", text)
        self.assertIn(f"dockerfilecheck {CURRENT};", text)


class TheBump(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        # beside a copy of the root README
        self.root = make_root(Path(self._dir.name) / "flavour")

    def tearDown(self):
        self._dir.cleanup()

    def test_the_plan_raises_the_root_readme_and_the_date_of_its_release_row(
        self
    ):
        readme = bump_version.plan(self.root, NEXT, "2026-12-01", 7, "")[
            "../README.md"
        ]
        self.assertIn(f"`dockerfile-v{NEXT}` (1 December 2026)", readme)
        self.assertIn(f"dockerfilecheck {NEXT};", readme)
        self.assertIn(
            f"`dockerfile-v{NEXT}` (Dockerfile standard version", readme
        )

    def test_a_first_release_dates_its_heading_and_keeps_the_version(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## Unreleased\n\nNothing yet.\n\n## "
            + CURRENT + " (in preparation; the date is set later)\n\nFirst.\n",
            encoding="utf-8",
        )
        changes = bump_version.plan(
            self.root, CURRENT, "2026-12-01", 7, "", first=True
        )
        self.assertEqual(
            sorted(changes), ["CHANGELOG.md", f"docs/releases/{CURRENT}.md"]
        )
        self.assertIn(
            f"## {CURRENT} (1 December 2026)\n\nFirst.",
            changes["CHANGELOG.md"],
        )
        self.assertIn(
            "Previous release: none", changes[f"docs/releases/{CURRENT}.md"]
        )

    def test_a_first_release_is_refused_after_one_or_at_another_version(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## " + CURRENT + " (in preparation)\n\nFirst.\n",
            encoding="utf-8",
        )
        for version, tag in ((CURRENT, "dockerfile-v0.0.1"), (NEXT, "")):
            with self.assertRaises(
                bump_version.ReleaseError, msg=(version, tag)
            ):
                bump_version.plan(
                    self.root, version, "2026-12-01", 7, tag, first=True
                )

    def test_a_first_release_needs_its_in_preparation_heading(self):
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(
                self.root, CURRENT, "2026-12-01", 7, "", first=True
            )

    def test_the_real_places_agree(self):
        self.assertEqual(bump_version.check(DOCKER), [])

    def test_a_place_that_disagrees_is_named(self):
        path = self.root / "plugin/.claude-plugin/plugin.json"
        path.write_text(
            path.read_text(encoding="utf-8").replace(CURRENT, "0.0.9"),
            encoding="utf-8",
        )
        [problem] = bump_version.check(self.root)
        self.assertIn(f"says 0.0.9, not {CURRENT}", problem)

    def test_a_missing_changelog_heading_is_named(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n", encoding="utf-8"
        )
        self.assertIn(
            f"no heading for {CURRENT}", bump_version.check(self.root)[0]
        )

    def test_the_plan_changes_every_place_and_rolls_the_changelog(self):
        changes = bump_version.plan(self.root, NEXT, "2026-12-01", 7, "")
        for relative, _, _ in bump_version.PLACES:
            self.assertIn(NEXT, changes[relative])
        self.assertIn(
            f"## Unreleased\n\nNothing yet.\n\n## {NEXT} (1 December 2026)",
            changes["CHANGELOG.md"],
        )
        record = changes[f"docs/releases/{NEXT}.md"]
        self.assertIn("Previous release: none", record)
        self.assertIn("- Something changed.", record)
        self.assertIn("52 rules · 2 clauses · 7 tests", record)
        self.assertIn("- None.", record)

    def test_a_version_that_is_not_higher_or_not_three_numbers_is_refused(
        self
    ):
        for bad in (CURRENT, "0.0.9", "1.0", "x"):
            with self.assertRaises(bump_version.ReleaseError, msg=bad):
                bump_version.plan(self.root, bad, "2026-12-01", 1, "")

    def test_an_empty_unreleased_section_is_refused(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## Unreleased\n\nNothing yet.\n\n## "
            + CURRENT + " (x)\n",
            encoding="utf-8",
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(self.root, NEXT, "2026-12-01", 1, "")

    def test_two_unreleased_sections_or_an_existing_heading_are_refused(self):
        with self.assertRaises(bump_version.ReleaseError):
            release_text.roll_changelog(
                "## Unreleased\n\nx\n\n## Unreleased\n\ny\n",
                NEXT,
                "2026-12-01",
            )
        with self.assertRaises(bump_version.ReleaseError):
            release_text.roll_changelog(
                f"## Unreleased\n\nx\n\n## {NEXT} (d)\n", NEXT, "2026-12-01"
            )

    def test_an_existing_record_is_refused(self):
        (self.root / "docs/releases").mkdir(parents=True)
        (self.root / f"docs/releases/{NEXT}.md").write_text(
            "x", encoding="utf-8"
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(self.root, NEXT, "2026-12-01", 1, "")

    def test_disagreeing_places_stop_the_plan(self):
        path = self.root / "dockerfilecheck/version.py"
        path.write_text(
            f'__version__ = "{CURRENT}"\n# again: __version__ = "{CURRENT}"\n',
            encoding="utf-8",
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(self.root, NEXT, "2026-12-01", 1, "")

    def test_a_dev_version_is_not_a_release(self):
        (self.root / "dockerfilecheck/version.py").write_text(
            f'__version__ = "{NEXT}-dev"\n', encoding="utf-8"
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.current_version(self.root)

    def test_write_all_writes_every_file(self):
        bump_version.write_all(self.root, {"a/b.txt": "x", "c.txt": "y"})
        self.assertEqual(
            (self.root / "a/b.txt").read_text(encoding="utf-8"), "x"
        )
        self.assertEqual(
            (self.root / "c.txt").read_text(encoding="utf-8"), "y"
        )
        self.assertFalse((self.root / "c.txt.bump").exists())

    def test_write_all_leaves_nothing_when_a_write_fails(self):
        (self.root / "blocked").write_text(
            "a file, not a folder", encoding="utf-8"
        )
        with self.assertRaises(OSError):
            bump_version.write_all(
                self.root, {"first.txt": "x", "blocked/second.txt": "y"}
            )
        self.assertFalse((self.root / "first.txt.bump").exists())

    def test_the_command_line_checks_and_dry_runs(self):
        done = subprocess.run(
            [sys.executable, "-B", "-m", "tools.bump_version", "--check"],
            cwd=DOCKER,
            capture_output=True,
            text=True,
         check=False, timeout=120)
        self.assertEqual(
            (done.returncode, done.stdout.strip()),
            (0, f"every place states {bump_version.current_version(DOCKER)}"),
        )
        done = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "tools.bump_version",
                "--version",
                "0.0.1",
                "--dry-run",
            ],
            cwd=DOCKER,
            capture_output=True,
            text=True,
         check=False, timeout=120)
        self.assertEqual(done.returncode, 1)
        self.assertIn("not higher", done.stderr)

    def test_the_dates_read_in_words(self):
        self.assertEqual(
            release_text.long_date("2026-11-20"), "20 November 2026"
        )


class ThePack(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.out = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def test_the_pack_text_lists_the_files_and_the_build(self):
        text = release_pack.pack_text(
            "# Release 9.9.9\n",
            "9.9.9",
            {
                "files": [("a.pyz", "abc")],
                "commit": "",
                "python": "3.9",
                "platform": "test",
            },
        )
        self.assertIn("dockerfile-v9.9.9", text)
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
            "dockerfilecheck.pyz",
            "dockerfilecheck.pyz.sha256",
            "dockerfile-standard-plugin-9.9.9.tar.gz",
        ):
            (self.out / name).write_bytes(b"x")
        pack, trail = release_pack.build(DOCKER, "9.9.9", self.out, records)
        self.assertIn("## The build", Path(pack).read_text(encoding="utf-8"))
        self.assertEqual(
            json.loads(Path(trail).read_text(encoding="utf-8"))["result"],
            "conforms",
        )

    def test_a_trail_that_does_not_conform_stops_the_pack(self):
        root = self.out / "root"
        (root / "testdata/comfort").mkdir(parents=True)
        (root / "testdata/comfort/bad.Dockerfile").write_bytes(
            b"services: [\n"
        )
        with mock.patch.object(release_pack.subprocess, "run") as run:
            run.return_value = subprocess.CompletedProcess(
                [], 1, "findings", ""
            )
            with self.assertRaises(release_pack.ReleaseError):
                release_pack.write_trail(root, self.out / "t.json")

    def test_the_command_line_reports_a_problem(self):
        done = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "tools.release_pack",
                "--version",
                "9.9.9",
                "--out",
                self._dir.name,
            ],
            cwd=DOCKER,
            capture_output=True,
            text=True,
         check=False, timeout=120)
        self.assertEqual(done.returncode, 1)
        self.assertIn("release_pack:", done.stderr)

    def test_run_gives_nothing_when_a_command_fails(self):
        done = release_common.git(DOCKER, "no-such-command")
        self.assertNotEqual(done.returncode, 0)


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
            with self.assertRaisesRegex(release.ReleaseError, "not main"):
                release.check_git_state("dockerfile-v9.9.9")
            answers["branch"] = "main"
            answers["dirty"] = " M x"
            with self.assertRaisesRegex(release.ReleaseError, "uncommitted"):
                release.check_git_state("dockerfile-v9.9.9")
            answers["dirty"] = ""
            answers["remote"] = "b"
            with self.assertRaisesRegex(release.ReleaseError, "not the same"):
                release.check_git_state("dockerfile-v9.9.9")
            answers["remote"] = "a"
            with self.assertRaisesRegex(
                release.ReleaseError, "already exists here"
            ):
                release.check_git_state("dockerfile-v9.9.9")
            answers["tagged_here"] = 128
            answers["tagged_there"] = "abc refs/tags/dockerfile-v9.9.9"
            with self.assertRaisesRegex(
                release.ReleaseError, "already exists on"
            ):
                release.check_git_state("dockerfile-v9.9.9")
            answers["tagged_there"] = ""
            release.check_git_state("dockerfile-v9.9.9")

    def test_the_plugin_archive_holds_the_marketplace(self):
        with tempfile.TemporaryDirectory() as out:
            relative = os.path.relpath(out, bump_version.ROOT)
            build_plugin.build(os.path.join(out, "plugin"))
            path = release.archive_plugin("9.9.9", relative)
            with tarfile.open(os.path.join(bump_version.ROOT, path)) as tar:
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
        ):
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


FAKE_CLAUDE = """#!/bin/sh
echo "$@" >> "$FAKE_LOG"
case "$1 $2 $3" in
  "plugin list --json") cat "$FAKE_LIST" ;;
  "plugin marketplace list") cat "$FAKE_MARKETS" ;;
esac
exit "${FAKE_EXIT:-0}"
"""


class ThePluginInstall(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.dir = Path(self._dir.name)
        claude = self.dir / "claude"
        claude.write_text(FAKE_CLAUDE, encoding="utf-8")
        claude.chmod(claude.stat().st_mode | stat.S_IEXEC)
        (self.dir / "list.json").write_text("[]", encoding="utf-8")
        (self.dir / "markets.json").write_text("[]", encoding="utf-8")
        self.env = {
            "PATH": f"{self.dir}:{os.environ['PATH']}",
            "FAKE_LOG": str(self.dir / "log"),
            "FAKE_LIST": str(self.dir / "list.json"),
            "FAKE_MARKETS": str(self.dir / "markets.json"),
            "MARKETPLACE_ROOT": str(self.dir / "home"),
        }

    def tearDown(self):
        self._dir.cleanup()

    def installed(self, enabled=True):
        path = (
            self.dir /
            "home/.claude/local-marketplaces/dockerfilecheck/dockerfile-standa"
            "rd"
        )
        return json.dumps(
            [
                {
                    "id": plugin_install.PLUGIN_ID,
                    "installPath": str(path),
                    "enabled": enabled,
                }
            ]
        )

    def test_the_marketplace_folder_is_under_the_root(self):
        with mock.patch.dict(os.environ, self.env):
            self.assertTrue(
                str(plugin_install.marketplace_dir()).endswith(
                    ".claude/local-marketplaces/dockerfilecheck"
                )
            )

    def test_the_entry_of_the_plugin_is_found_or_none(self):
        self.assertIsNone(plugin_install.entry_of_plugin("[]"))
        self.assertEqual(
            plugin_install.entry_of_plugin(self.installed())["enabled"], True
        )

    def test_a_failing_claude_command_is_a_problem(self):
        with mock.patch.dict(
            os.environ, dict(self.env, FAKE_EXIT="1")
        ), self.assertRaises(plugin_install.InstallError):
            plugin_install.claude("plugin", "list")

    def test_a_fresh_install_adds_the_marketplace_and_the_plugin(self):
        (self.dir / "list.json").write_text(self.installed(), encoding="utf-8")
        with mock.patch.dict(os.environ, self.env):
            plugin_install.install()
        log = (self.dir / "log").read_text(encoding="utf-8")
        self.assertIn("plugin marketplace add", log)
        self.assertIn(
            "plugin install dockerfile-standard@dockerfilecheck", log
        )
        self.assertIn("plugin uninstall", log)

    def test_known_marketplace_is_refreshed_and_new_plugin_not_removed(self):
        (self.dir / "markets.json").write_text(
            '[{"name": "dockerfilecheck"}]', encoding="utf-8"
        )
        listings = iter(["[]", self.installed()])
        real = plugin_install.claude

        def fake(*args):
            return next(listings) if args[:2] == ("plugin", "list") else real(
                *args
            )

        with mock.patch.dict(os.environ, self.env), mock.patch.object(
            plugin_install, "claude", fake
        ):
            plugin_install.install()
        log = (self.dir / "log").read_text(encoding="utf-8")
        self.assertIn("marketplace update dockerfilecheck", log)
        self.assertNotIn("uninstall", log)

    def test_a_plugin_that_is_not_listed_or_not_enabled_is_a_problem(self):
        with mock.patch.dict(os.environ, self.env), self.assertRaisesRegex(
            plugin_install.InstallError, "not in claude plugin list"
        ):
            plugin_install.install()
        (self.dir / "list.json").write_text(
            self.installed(enabled=False), encoding="utf-8"
        )
        with mock.patch.dict(os.environ, self.env), self.assertRaisesRegex(
            plugin_install.InstallError, "not enabled"
        ):
            plugin_install.install()

    def test_the_installed_check_must_accept_the_sample(self):
        with tempfile.TemporaryDirectory() as empty, self.assertRaises(
            plugin_install.InstallError
        ):
            plugin_install.run_installed_check(empty)

    def test_main_reports_a_problem_and_success(self):
        with mock.patch.object(
            plugin_install,
            "install",
            side_effect=plugin_install.InstallError("boom"),
        ):
            self.assertEqual(plugin_install.main(), 1)
        with mock.patch.object(plugin_install, "install"):
            self.assertEqual(plugin_install.main(), 0)
