# python-kind: test
"""Test the release tools against fakes.

The release tools (Bash decision 026): release and plugin_install. They
are tested without git, gh or claude: the commands are run against
fakes. (bump_version and release_pack have their own tests.)
"""
import contextlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

from tools import bump_version, build_plugin, plugin_install, release

BASH = release.ROOT
CURRENT = bump_version.current_version(bump_version.REPO)


@contextlib.contextmanager
def _fake_git():
    """Replace git, as release.py runs it, with a fake repository.

    Yields:
        The state of the fake repository, for the test to change.
    """
    answers = {
        "branch": "feature/x",
        "dirty": "",
        "head": "a",
        "remote": "a",
        "tagged_here": 0,
        "tagged_there": "",
    }

    def fake_run(command, cwd=None, capture=False):
        return _git_answer(answers, command)

    def fake_subprocess(command, **kwargs):
        return subprocess.CompletedProcess(command, answers["tagged_here"])

    with (
        mock.patch.object(release, "run", fake_run),
        mock.patch.object(release.subprocess, "run", fake_subprocess),
    ):
        yield answers


def _git_answer(answers, command):
    """Answer one git command as the fake repository would.

    Args:
        answers: The state of the fake repository.
        command: The command.

    Returns:
        What git would print.
    """
    if command[:3] == ["git", "rev-parse", "--abbrev-ref"]:
        answer = answers["branch"]
    elif command[:2] == ["git", "status"]:
        answer = answers["dirty"]
    elif command[:2] == ["git", "fetch"]:
        answer = ""
    elif command == ["git", "rev-parse", "HEAD"]:
        answer = answers["head"]
    elif command[:2] == ["git", "rev-parse"]:
        answer = answers["remote"]
    else:
        answer = answers["tagged_there"]
    return answer


class TheReleaseSteps(unittest.TestCase):
    def test_the_tag_must_be_v_and_a_version(self):
        self.assertEqual(release.version_of("v1.2.3"), "1.2.3")
        for bad in ("1.2.3", "compose-v1.2.3", "v1.2"):
            with self.assertRaises(release.ReleaseError, msg=bad):
                release.version_of(bad)

    def test_the_tag_and_the_version_files_must_agree(self):
        release.check_versions("v" + CURRENT)
        with self.assertRaises(release.ReleaseError):
            release.check_versions("v9.9.9")

    def test_disagreeing_places_are_named_before_the_tag_is_compared(self):
        with (
            mock.patch.object(
                release.bump_version,
                "check",
                return_value=["somewhere: says 9, not 1"],
            ),
            self.assertRaises(release.ReleaseError) as caught,
        ):
            release.check_versions("v" + CURRENT)
        self.assertIn("somewhere", str(caught.exception))

    def test_a_failing_command_raises_with_its_output(self):
        with self.assertRaises(release.ReleaseError) as caught:
            release.run(["git", "no-such-command"], capture=True)
        self.assertIn("failed", str(caught.exception))

    def test_the_git_state_is_checked_step_by_step(self):
        with _fake_git() as answers:
            with self.assertRaisesRegex(release.ReleaseError, "not main"):
                release.check_git_state("v9.9.9")
            answers["branch"] = "main"
            answers["dirty"] = " M x"
            with self.assertRaisesRegex(release.ReleaseError, "uncommitted"):
                release.check_git_state("v9.9.9")
            answers["dirty"] = ""
            answers["remote"] = "b"
            with self.assertRaisesRegex(release.ReleaseError, "not the same"):
                release.check_git_state("v9.9.9")
            answers["remote"] = "a"
            with self.assertRaisesRegex(
                release.ReleaseError, "already exists here"
            ):
                release.check_git_state("v9.9.9")
            answers["tagged_here"] = 128
            answers["tagged_there"] = "abc refs/tags/v9.9.9"
            with self.assertRaisesRegex(
                release.ReleaseError, "already exists on"
            ):
                release.check_git_state("v9.9.9")
            answers["tagged_there"] = ""
            release.check_git_state("v9.9.9")

    def test_the_plugin_archive_holds_the_marketplace(self):
        with tempfile.TemporaryDirectory() as out:
            # up from the root of the repository to `/`, then down
            ups = [".."] * (len(Path(release.ROOT).parts) - 1)
            relative = str(Path(*ups, *Path(out).parts[1:]))
            build_plugin.build(str(Path(out, "plugin")))
            path = release.archive_plugin("9.9.9", relative)

            with tarfile.open(str(Path(release.ROOT, path))) as tar:
                names = tar.getnames()
        self.assertIn(".claude-plugin/marketplace.json", names)
        self.assertIn("bash-standard/bin/bashcheck.pyz", names)

    def test_a_dry_run_builds_and_stops_before_the_tag(self):
        calls = []
        with (
            mock.patch.object(release, "check_versions"),
            mock.patch.object(release, "check_git_state"),
            mock.patch.object(
                release,
                "run",
                lambda command, **kw: calls.append(command) or "",
            ),
            mock.patch.object(
                release, "archive_plugin", return_value="dist/a.tar.gz"
            ),
            mock.patch.object(
                release.release_pack, "build", return_value=["p"]
            ),
        ):
            release.release("v" + CURRENT, dry_run=True, install=False)
        self.assertEqual(calls, [["make", "py-release"]])

    def test_a_real_run_tags_pushes_and_publishes(self):
        calls = []
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "dist").mkdir()
            (root / "bashcheck").mkdir()
            (root / "bashcheck" / "version.py").write_text(
                "", encoding="utf-8"
            )
            (root / "dist" / "bashcheck.pyz.sha256").write_text(
                "abc  bashcheck.pyz\n", encoding="utf-8"
            )
            with (
                mock.patch.object(release, "check_versions"),
                mock.patch.object(release, "check_git_state"),
                mock.patch.object(
                    release,
                    "run",
                    lambda command, **kw: calls.append(command) or "",
                ),
                mock.patch.object(
                    release, "archive_plugin", return_value="dist/a.tar.gz"
                ),
                mock.patch.object(
                    release.release_pack, "build", return_value=[]
                ),
                mock.patch.object(release, "ROOT", root),
            ):
                release.release("v" + CURRENT, dry_run=False, install=False)
        self.assertEqual(
            [call[:2] for call in calls][-3:],
            [["git", "tag"], ["git", "push"], ["gh", "release"]],
        )
        self.assertIn("bashcheck.pyz SHA-256: abc", calls[-1])

    def test_a_run_can_also_install_the_plugin(self):
        with (
            mock.patch.object(release, "check_versions"),
            mock.patch.object(release, "check_git_state"),
            mock.patch.object(release, "run", lambda command, **kw: ""),
            mock.patch.object(
                release, "archive_plugin", return_value="dist/a.tar.gz"
            ),
            mock.patch.object(release.release_pack, "build", return_value=[]),
            mock.patch.object(release.plugin_install, "install") as install,
        ):
            release.release("v" + CURRENT, dry_run=True, install=True)
        install.assert_called_once_with()

    def test_the_command_line_reports_a_problem(self):
        done = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "tools.release",
                "--tag",
                "1.0.0",
                "--dry-run",
            ],
            cwd=BASH,
            capture_output=True,
            text=True,
            check=False,
            timeout=600,
        )
        self.assertEqual(done.returncode, 1)
        self.assertIn("v and a version", done.stderr)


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
            self.dir
            / "home/.claude/local-marketplaces/bashcheck/bash-standard"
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
                    ".claude/local-marketplaces/bashcheck"
                )
            )

    def test_the_entry_of_the_plugin_is_found_or_none(self):
        self.assertIsNone(plugin_install.entry_of_plugin("[]"))
        self.assertEqual(
            plugin_install.entry_of_plugin(self.installed())["enabled"], True
        )

    def test_a_failing_claude_command_is_a_problem(self):
        with (
            mock.patch.dict(os.environ, dict(self.env, FAKE_EXIT="1")),
            self.assertRaises(plugin_install.InstallError),
        ):
            plugin_install.claude("plugin", "list")

    def test_a_fresh_install_adds_the_marketplace_and_the_plugin(self):
        (self.dir / "list.json").write_text(self.installed(), encoding="utf-8")
        with mock.patch.dict(os.environ, self.env):
            plugin_install.install()
        log = (self.dir / "log").read_text(encoding="utf-8")
        self.assertIn("plugin marketplace add", log)
        self.assertIn("plugin install bash-standard@bashcheck", log)
        self.assertIn("plugin uninstall", log)

    def test_a_known_marketplace_is_refreshed_and_nothing_uninstalled(self):
        """Check a known marketplace is refreshed and nothing.

        Check that a known marketplace is refreshed and a fresh plugin
        is not uninstalled.
        """
        (self.dir / "markets.json").write_text(
            '[{"name": "bashcheck"}]', encoding="utf-8"
        )
        listings = iter(["[]", self.installed()])
        real = plugin_install.claude

        def fake(*args):
            return (
                next(listings)
                if args[:2] == ("plugin", "list")
                else real(*args)
            )

        with (
            mock.patch.dict(os.environ, self.env),
            mock.patch.object(plugin_install, "claude", fake),
        ):
            plugin_install.install()
        log = (self.dir / "log").read_text(encoding="utf-8")
        self.assertIn("marketplace update bashcheck", log)
        self.assertNotIn("uninstall", log)

    def test_a_plugin_that_is_not_listed_or_not_enabled_is_a_problem(self):
        with (
            mock.patch.dict(os.environ, self.env),
            self.assertRaisesRegex(
                plugin_install.InstallError, "not in claude plugin list"
            ),
        ):
            plugin_install.install()
        (self.dir / "list.json").write_text(
            self.installed(enabled=False), encoding="utf-8"
        )
        with (
            mock.patch.dict(os.environ, self.env),
            self.assertRaisesRegex(plugin_install.InstallError, "not enabled"),
        ):
            plugin_install.install()

    def test_the_installed_check_must_accept_the_sample(self):
        with (
            tempfile.TemporaryDirectory() as empty,
            self.assertRaises(plugin_install.InstallError),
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
