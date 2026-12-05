# python-kind: test
"""Test the Claude plugin (decision 019, PRD AC16).

The Claude plugin (decision 019, PRD AC16): built from the repository,
carries no rules, and relays the checker unchanged.
"""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from bashcheck.version import VERSION
from tests.helpers import ROOT
from tools import build_plugin, build_zipapp

COMFORT = str(Path(ROOT, "testdata", "comfort"))


def _unfinished_run(main, arguments, record):
    """Run the wrapper with a checker that never finishes.

    Args:
        main: The wrapper's `main`.
        arguments: The arguments of the run.
        record: The text on standard input.

    Returns:
        The exit code, (stdout, stderr) and the options of the run.
    """
    out, err = io.StringIO(), io.StringIO()
    stopped = subprocess.TimeoutExpired("check", 600)
    with (
        mock.patch("subprocess.run", side_effect=stopped) as ran,
        mock.patch.dict(os.environ, {"BASHCHECK_HOOK": "1"}),
        mock.patch("sys.stdin", io.StringIO(record)),
        contextlib.redirect_stdout(out),
        contextlib.redirect_stderr(err),
    ):
        code = main(arguments)
    return code, (out.getvalue(), err.getvalue()), ran.call_args[1]


class BuiltPlugin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.market = str(Path(cls.folder.name, "market"))
        cls.digest = build_plugin.build(cls.market)
        cls.plugin = str(Path(cls.market, "bash-standard"))
        cls.check = str(Path(cls.plugin, "bin", "check.py"))
        cls.work = str(Path(cls.folder.name, "work"))
        os.makedirs(cls.work)
        with open(
            str(Path(cls.work, "bad.sh")), "w", encoding="utf-8"
        ) as handle:
            handle.write("x1() { echo hi; }\n")
        with (
            open(str(Path(COMFORT, "hello.sh")), "rb") as source,
            open(str(Path(cls.work, "hello.sh")), "wb") as handle,
        ):
            handle.write(source.read())

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def run_check(self, *args, stdin=None, env=None):
        environment = dict(os.environ, **(env or {}))
        return subprocess.run(
            [sys.executable, "-B", self.check, *args],
            cwd=self.work,
            input=stdin,
            capture_output=True,
            text=True,
            env=environment,
            check=False,
            timeout=600,
        )


class ThePluginBuild(BuiltPlugin):
    """Tests of the plugin build."""

    def test_the_checker_inside_is_the_reproducible_build(self):
        with tempfile.TemporaryDirectory() as other:
            self.assertEqual(build_zipapp.build(other), self.digest)

    def test_every_file_the_plugin_needs_is_there(self):
        for path in (
            ".claude-plugin/plugin.json",
            "hooks/hooks.json",
            "data/stages.json",
            "bin/bashcheck.pyz.sha256",
            "skills/bash-standard/SKILL.md",
            "skills/bash-check/SKILL.md",
            "skills/bash-standard/references/standard.md",
        ):
            with self.subTest(path=path):
                self.assertTrue(Path(self.plugin, path).is_file())
        self.assertTrue(
            Path(self.market, ".claude-plugin", "marketplace.json").is_file()
        )

    def test_the_plugin_version_is_the_checker_version(self):
        with open(
            str(Path(ROOT, "plugin", ".claude-plugin", "plugin.json")),
            encoding="utf-8",
        ) as handle:
            self.assertEqual(json.load(handle)["version"], VERSION)

    def test_the_marketplace_names_the_plugin_and_its_version(self):
        with open(
            str(Path(self.market, ".claude-plugin", "marketplace.json")),
            encoding="utf-8",
        ) as handle:
            listed = json.load(handle)["plugins"][0]
        with open(
            str(Path(self.plugin, ".claude-plugin", "plugin.json")),
            encoding="utf-8",
        ) as handle:
            manifest = json.load(handle)
        self.assertEqual(
            (listed["name"], listed["version"]),
            (manifest["name"], manifest["version"]),
        )
        self.assertTrue(Path(self.market, listed["source"]).is_dir())

    def test_the_standard_inside_is_the_repository_standard(self):
        with (
            open(str(Path(ROOT, "docs", "bash-standard.md")), "rb") as source,
            open(
                str(
                    Path(
                        self.plugin,
                        "skills",
                        "bash-standard",
                        "references",
                        "standard.md",
                    )
                ),
                "rb",
            ) as copy,
        ):
            self.assertEqual(copy.read(), source.read())

    def test_the_stage_table_covers_every_rule(self):
        with open(
            str(Path(self.plugin, "data", "stages.json")), encoding="utf-8"
        ) as handle:
            stages = json.load(handle)
        with open(
            str(Path(ROOT, "bashcheck", "data", "rules.json")),
            encoding="utf-8",
        ) as handle:
            ids = {rule["id"] for rule in json.load(handle)["rules"]}
        self.assertEqual(set(stages), ids)
        self.assertEqual(set(stages.values()), {1, 2, 3, 4})

    def test_the_skills_have_a_name_and_a_description(self):
        for skill in ("bash-standard", "bash-check"):
            with open(
                str(Path(self.plugin, "skills", skill, "SKILL.md")),
                encoding="utf-8",
            ) as handle:
                text = handle.read()
            with self.subTest(skill=skill):
                head = re.match(
                    r"""
                        ---\n               # opens the front matter
                        name:\ (.+)\n
                        description:\ (.+)\n
                        ---\n               # closes it
                    """,
                    text,
                    re.VERBOSE,
                )
                self.assertIsNotNone(head)
                self.assertEqual(head.group(1), skill)

    def test_every_rule_the_skills_cite_exists(self):
        with open(
            str(Path(ROOT, "bashcheck", "data", "rules.json")),
            encoding="utf-8",
        ) as handle:
            known = {
                rule["id"].replace("BSH-", "", 1)
                for rule in json.load(handle)["rules"]
            }
            families = {name.split("-")[0] for name in known}
        for skill in ("bash-standard", "bash-check"):
            with open(
                str(Path(self.plugin, "skills", skill, "SKILL.md")),
                encoding="utf-8",
            ) as handle:
                text = handle.read()
            for cited in re.findall(r"\b([A-Z]{3}-\d{3})\b", text):
                if cited.split("-")[0] not in families:
                    continue  # not a rule ID (for example SHA-256)
                with self.subTest(skill=skill, rule=cited):
                    self.assertIn(cited, known)
            for family in re.findall(r"\b([A-Z]{3})-\*", text):
                with self.subTest(skill=skill, family=family):
                    self.assertIn(family, families)

    def test_every_reference_script_the_skill_names_exists(self):
        with open(
            str(Path(self.plugin, "skills", "bash-standard", "SKILL.md")),
            encoding="utf-8",
        ) as handle:
            text = handle.read()
        section = text[text.index("## Start from a reference script") :]
        named = set(
            re.findall(r"`([\w-]+\.sh)`", section[: section.index("\n## ", 5)])
        )
        self.assertEqual(
            named,
            set(
                script
                for script in os.listdir(COMFORT)
                if script.endswith(".sh")
            ),
        )
        for name in named:
            self.assertTrue(
                Path(
                    self.plugin,
                    "skills",
                    "bash-standard",
                    "references",
                    "examples",
                    name,
                ).is_file()
            )

    def test_a_checker_that_does_not_finish_gives_no_verdict(self):
        main = runpy.run_path(self.check)["main"]
        record = json.dumps(
            {"tool_input": {"file_path": str(Path(self.work, "bad.sh"))}}
        )
        message = (
            "check.py: the checker did not finish within 600 seconds, "
            "so there is no verdict\n"
        )
        for arguments, expected in (
            (["--root", self.work, str(Path(self.work, "bad.sh"))], 3),
            (
                [
                    "--plan",
                    "--root",
                    self.work,
                    str(Path(self.work, "bad.sh")),
                ],
                3,
            ),
            (["--hook"], 2),
        ):
            with self.subTest(arguments=arguments[0]):
                code, printed, options = _unfinished_run(
                    main, arguments, record
                )
                self.assertEqual((code, printed), (expected, ("", message)))
                self.assertEqual(
                    (options["timeout"], options["check"]), (600, False)
                )


class TheWrapper(BuiltPlugin):
    """Tests of the plugin's check.py wrapper."""

    def test_the_json_output_is_the_checkers_own_bytes(self):
        direct = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "bashcheck",
                "check",
                "--root",
                self.work,
                "--format",
                "json",
                str(Path(self.work, "bad.sh")),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
            timeout=600,
        )
        ours = self.run_check("bad.sh")
        self.assertEqual(ours.stdout, direct.stdout)
        self.assertEqual((ours.returncode, direct.returncode), (1, 1))

    def test_a_conforming_script_exits_zero(self):
        self.assertEqual(self.run_check("hello.sh").returncode, 0)

    def test_the_plan_groups_by_stage_and_adds_nothing(self):
        result = self.run_check("--plan", "bad.sh")
        self.assertEqual(result.returncode, 1)
        self.assertLess(
            result.stdout.index("Stage 1 (Input)"),
            result.stdout.index("Stage 2 (Format)"),
        )
        self.assertLess(
            result.stdout.index("Stage 2 (Format)"),
            result.stdout.index("Stage 3 (Structure)"),
        )
        self.assertIn("BSH-HDR-001", result.stdout)

    def test_a_damaged_checker_is_exit_three_and_is_not_run(self):
        pyz = str(Path(self.plugin, "bin", "bashcheck.pyz"))
        with open(pyz, "rb") as handle:
            original = handle.read()
        try:
            with open(pyz, "ab") as handle:
                handle.write(b"#")
            result = self.run_check("hello.sh")
        finally:
            with open(pyz, "wb") as handle:
                handle.write(original)
        self.assertEqual((result.returncode, result.stdout), (3, ""))
        self.assertIn("sha256", result.stderr)

    def test_replacing_the_checker_and_its_checksum_file_is_still_caught(self):
        pyz = str(Path(self.plugin, "bin", "bashcheck.pyz"))
        with open(pyz, "rb") as handle, open(pyz + ".sha256", "rb") as sums:
            original, checksum = handle.read(), sums.read()
        swapped = original + b"#"
        try:
            with open(pyz, "wb") as handle:
                handle.write(swapped)
            with open(pyz + ".sha256", "w", encoding="utf-8") as handle:
                handle.write(
                    hashlib.sha256(swapped).hexdigest() + "  bashcheck.pyz\n"
                )
            result = self.run_check("hello.sh")
        finally:
            with open(pyz, "wb") as handle:
                handle.write(original)
            with open(pyz + ".sha256", "wb") as handle:
                handle.write(checksum)
        self.assertEqual((result.returncode, result.stdout), (3, ""))

    def test_the_wrapper_holds_the_digest_of_the_checker_it_shipped_with(self):
        with open(self.check, encoding="utf-8") as handle:
            self.assertIn(f'EXPECTED_SHA256 = "{self.digest}"', handle.read())
        with open(
            str(Path(ROOT, "plugin", "bin", "check.py")), encoding="utf-8"
        ) as handle:
            self.assertIn(
                'EXPECTED_SHA256 = "unbuilt"', handle.read()
            )  # the source never carries a digest

    def test_verify_accepts_the_checksum_of_this_checker_and_refuses_any_other(
        self,
    ):
        good = self.run_check("--verify", self.digest)
        self.assertEqual((good.returncode, good.stderr), (0, ""))
        self.assertIn(self.digest, good.stdout)
        self.assertEqual(
            self.run_check("--verify", self.digest.upper()).returncode, 0
        )  # case does not matter
        other = self.run_check("--verify", "0" * 64)
        self.assertEqual((other.returncode, other.stdout), (3, ""))
        self.assertIn(self.digest, other.stderr)

    def test_verify_wants_exactly_one_checksum_of_64_hex_digits(self):
        for arguments in (
            (),
            ("abc",),
            ("g" * 64,),
            (self.digest, self.digest),
        ):
            with self.subTest(arguments=arguments):
                self.assertEqual(
                    self.run_check("--verify", *arguments).returncode, 2
                )

    def test_no_file_is_a_usage_error(self):
        self.assertEqual(self.run_check().returncode, 2)

    def hook(self, name, **env):
        """Run the wrapper as the editing hook.

        Args:
            name: The file edited.
            **env: The environment.

        Returns:
            The finished process.
        """
        record = json.dumps(
            {"tool_input": {"file_path": str(Path(self.work, name))}}
        )
        return self.run_check("--hook", stdin=record, env=env)

    def test_the_hook_does_nothing_unless_switched_on(self):
        self.assertEqual(self.hook("bad.sh", BASHCHECK_HOOK="0").returncode, 0)

    def test_the_hook_sends_findings_back_when_switched_on(self):
        result = self.hook("bad.sh", BASHCHECK_HOOK="1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("BSH-HDR-001", result.stderr)

    def test_the_hook_is_quiet_for_a_conforming_script(self):
        self.assertEqual(
            self.hook("hello.sh", BASHCHECK_HOOK="1").returncode, 0
        )

    def test_the_hook_does_nothing_when_the_path_is_not_text(self):
        for given in ({"file_path": None}, {"file_path": 7}, {}):
            with self.subTest(given=given):
                result = self.run_check(
                    "--hook",
                    stdin=json.dumps({"tool_input": given}),
                    env={"BASHCHECK_HOOK": "1"},
                )
                self.assertEqual(
                    (result.returncode, result.stdout, result.stderr),
                    (0, "", ""),
                )

    def test_the_hook_ignores_other_files_and_bad_records(self):
        self.assertEqual(
            self.run_check(
                "--hook", stdin="not json", env={"BASHCHECK_HOOK": "1"}
            ).returncode,
            0,
        )
        record = json.dumps(
            {"tool_input": {"file_path": str(Path(self.work, "notes.md"))}}
        )
        self.assertEqual(
            self.run_check(
                "--hook", stdin=record, env={"BASHCHECK_HOOK": "1"}
            ).returncode,
            0,
        )
