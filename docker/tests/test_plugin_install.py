# python-kind: test
"""The tests of plugin_install (Dockerfile decision 007).

The commands are run against a fake claude.
"""
import json
import os
from pathlib import Path
import stat
import tempfile
from unittest import mock
import unittest

from tools import plugin_install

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
