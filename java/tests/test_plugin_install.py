# python-kind: test
"""The plugin installer, against a fake `claude` command."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools import plugin_install

ROOT = plugin_install.ROOT

PLUGIN_ID = plugin_install.PLUGIN_ID
ENTRY = {"id": PLUGIN_ID, "enabled": True, "installPath": "/somewhere"}


class Fake:
    """A `claude` command that remembers what it was asked.

    Attributes:
        calls: The arguments of each call, in order.
        known: Whether the marketplace is already known.
        installed: Whether the plugin is installed.
        enabled: Whether the installed plugin is enabled.
        failing: An argument that makes the command fail.
    """

    def __init__(self, *, known: bool = False, installed: bool = False,
                 enabled: bool = True, failing: str = ""):
        self.calls: list[tuple[str, ...]] = []
        self.known = known
        self.installed = installed
        self.enabled = enabled
        self.failing = failing

    def __call__(self, *arguments: str) -> str:
        self.calls.append(arguments)
        if self.failing and self.failing in arguments:
            raise plugin_install.InstallError("boom")
        if arguments[:3] == ("plugin", "marketplace", "list"):
            return json.dumps(
                [{"name": plugin_install.MARKETPLACE_NAME}] * self.known)
        if arguments[:2] == ("plugin", "list"):
            entry = {**ENTRY, "enabled": self.enabled}
            return json.dumps([entry] * self.installed)
        if arguments[:2] == ("plugin", "install"):
            self.installed = True
        return ""


class TheInstaller(unittest.TestCase):
    def run_install(self, fake: Fake):
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.dict("os.environ", {"MARKETPLACE_ROOT": folder}),
            mock.patch.object(plugin_install, "claude", fake),
            mock.patch.object(plugin_install, "run_installed_check",
                              return_value="Result: conforms"),
            contextlib.redirect_stdout(io.StringIO()) as printed,
        ):
            plugin_install.install()
        return printed.getvalue()

    def test_a_first_install_adds_the_marketplace_and_installs(self):
        fake = Fake()
        printed = self.run_install(fake)
        self.assertIn(("plugin", "install", PLUGIN_ID), fake.calls)
        self.assertEqual(
            [call[2] for call in fake.calls if call[:2] ==
             ("plugin", "marketplace")], ["list", "add"])
        self.assertIn("installed and enabled", printed)

    def test_a_known_marketplace_is_refreshed_and_the_plugin_reinstalled(self):
        fake = Fake(known=True, installed=True)
        self.run_install(fake)
        self.assertIn(("plugin", "marketplace", "update",
                       plugin_install.MARKETPLACE_NAME), fake.calls)
        self.assertIn(("plugin", "uninstall", PLUGIN_ID, "--keep-data"),
                      fake.calls)

    def test_a_plugin_that_is_not_enabled_is_refused(self):
        with self.assertRaises(plugin_install.InstallError):
            self.run_install(Fake(enabled=False))

    def test_a_plugin_that_does_not_appear_is_refused(self):
        fake = Fake(failing="install")
        with self.assertRaises(plugin_install.InstallError):
            self.run_install(fake)

    def test_the_marketplace_is_below_the_root_it_is_given(self):
        with mock.patch.dict("os.environ", {"MARKETPLACE_ROOT": "/r"}):
            self.assertEqual(
                plugin_install.marketplace_dir(),
                Path("/r/.claude/local-marketplaces/javacheck"))

    def test_the_plugin_is_found_in_a_listing_or_not(self):
        listing = json.dumps([{"id": "other"}, ENTRY])
        self.assertEqual(plugin_install.entry_of_plugin(listing), ENTRY)
        self.assertIsNone(plugin_install.entry_of_plugin("[]"))

    def test_the_command_line_reports_the_outcome(self):
        for effect, code in ((None, 0),
                             (plugin_install.InstallError("no"), 1)):
            with (
                self.subTest(code=code),
                mock.patch.object(plugin_install, "install",
                                  side_effect=effect),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(plugin_install.main(), code)


class TheClaudeCommand(unittest.TestCase):
    def test_a_command_that_fails_is_refused_and_one_that_works_is_read(self):
        done = mock.Mock(returncode=0, stdout="out", stderr="")
        with mock.patch.object(plugin_install.subprocess, "run",
                               return_value=done):
            self.assertEqual(plugin_install.claude("plugin", "list"), "out")
        failed = mock.Mock(returncode=1, stdout="", stderr="bad")
        with (
            mock.patch.object(plugin_install.subprocess, "run",
                              return_value=failed),
            self.assertRaises(plugin_install.InstallError),
        ):
            plugin_install.claude("plugin", "list")

    def test_the_installed_wrapper_must_accept_the_reference_file(self):
        good = mock.Mock(returncode=0, stdout="Result: conforms\n",
                         stderr="")
        bad = mock.Mock(returncode=1, stdout="", stderr="no")
        with mock.patch.object(plugin_install.subprocess, "run",
                               return_value=good):
            self.assertIn("conforms",
                          plugin_install.run_installed_check("/x"))
        with (
            mock.patch.object(plugin_install.subprocess, "run",
                              return_value=bad),
            self.assertRaises(plugin_install.InstallError),
        ):
            plugin_install.run_installed_check("/x")

    def test_the_installed_wrapper_is_run_on_a_packaged_reference_file(self):
        good = mock.Mock(returncode=0, stdout="Result: conforms\n",
                         stderr="")
        with mock.patch.object(plugin_install.subprocess, "run",
                               return_value=good) as run:
            plugin_install.run_installed_check("/x")
        command = run.call_args.args[0]
        self.assertEqual(command[-2:], [plugin_install.SAMPLE_ROOT,
                                        plugin_install.SAMPLE_FILE])
        sample = ROOT / plugin_install.SAMPLE_ROOT / plugin_install.SAMPLE_FILE
        self.assertTrue(sample.is_file())
