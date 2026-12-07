# python-kind: test
"""The plugin install of the release tools (Compose decision 015).

It is tested without claude: the command is run against a fake.
"""

from __future__ import annotations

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
            self.dir
            / "home/.claude/local-marketplaces/composecheck/compose-standard"
        )
        return json.dumps(
            [
                {
                    "id": plugin_install.PLUGIN_ID,
                    "installPath": str(path),
                    "enabled": enabled
                }
            ]
        )

    def test_the_marketplace_folder_is_under_the_root(self):
        with mock.patch.dict(os.environ, self.env):
            self.assertTrue(
                str(plugin_install.marketplace_dir()).endswith(
                    ".claude/local-marketplaces/composecheck"
                )
            )

    def test_the_entry_of_the_plugin_is_found_or_none(self):
        self.assertIsNone(plugin_install.entry_of_plugin("[]"))
        self.assertEqual(
            plugin_install.entry_of_plugin(self.installed())["enabled"], True
        )

    def test_a_failing_claude_command_is_a_problem(self):
        environment = mock.patch.dict(
            os.environ, dict(self.env, FAKE_EXIT="1")
        )
        refusal = self.assertRaises(plugin_install.InstallError)
        with environment, refusal:
            plugin_install.claude("plugin", "list")

    def test_a_fresh_install_adds_the_marketplace_and_the_plugin(self):
        (self.dir / "list.json").write_text(self.installed(), encoding="utf-8")
        with mock.patch.dict(os.environ, self.env):
            plugin_install.install()
        log = (self.dir / "log").read_text(encoding="utf-8")
        self.assertIn("plugin marketplace add", log)
        self.assertIn("plugin install compose-standard@composecheck", log)
        self.assertIn("plugin uninstall", log)

    def test_a_known_marketplace_is_refreshed(self):
        (self.dir / "markets.json").write_text(
            '[{"name": "composecheck"}]', encoding="utf-8"
        )
        listings = iter(["[]", self.installed()])
        real = plugin_install.claude

        def fake(*args):
            return next(listings) if args[:2] == (
                "plugin", "list"
            ) else real(*args)

        environment = mock.patch.dict(os.environ, self.env)
        claude = mock.patch.object(plugin_install, "claude", fake)
        with environment, claude:
            plugin_install.install()
        log = (self.dir / "log").read_text(encoding="utf-8")
        self.assertIn("marketplace update composecheck", log)
        self.assertNotIn("uninstall", log)

    def test_a_plugin_that_is_not_listed_or_not_enabled_is_a_problem(self):
        environment = mock.patch.dict(os.environ, self.env)
        refusal = self.assertRaisesRegex(
            plugin_install.InstallError, "not in claude plugin list"
        )
        with environment, refusal:
            plugin_install.install()
        (self.dir / "list.json").write_text(
            self.installed(enabled=False), encoding="utf-8"
        )
        environment = mock.patch.dict(os.environ, self.env)
        refusal = self.assertRaisesRegex(
            plugin_install.InstallError, "not enabled"
        )
        with environment, refusal:
            plugin_install.install()

    def test_the_installed_check_must_accept_the_sample(self):
        folder_context = tempfile.TemporaryDirectory()
        refusal = self.assertRaises(plugin_install.InstallError)
        with folder_context as empty, refusal:
            plugin_install.run_installed_check(empty)

    def test_main_reports_a_problem_and_success(self):
        with mock.patch.object(
            plugin_install,
            "install",
            side_effect=plugin_install.InstallError("boom")
        ):
            self.assertEqual(plugin_install.main(), 1)
        with mock.patch.object(plugin_install, "install"):
            self.assertEqual(plugin_install.main(), 0)
