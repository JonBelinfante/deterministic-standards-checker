# python-kind: test
"""The Claude plugin: what the build makes, and what the wrapper does.

The wrapper runs in a separate process, as Claude Code runs it. The
verdict of the plugin and the verdict of the checker on the command line
are the same bytes (AC16).
"""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from javacheck import version
from tools import build_plugin

ROOT = Path(__file__).resolve().parent.parent
COMFORT = ROOT / "testdata" / "comfort"
SWITCH = "JAVACHECK_HOOK"
SECONDS = 120
BAD = "// java-kind: library\nclass a { }\n"
BAD_NAME = "a.java"
FOLDER = "com/example/comfort/"
GOOD_NAME = FOLDER + "Currency.java"
ENCODING = "utf-8"


class Built(unittest.TestCase):
    """A plugin built into a folder of its own."""

    @classmethod
    def setUpClass(cls):
        cls._folder = tempfile.TemporaryDirectory()
        cls.out = Path(cls._folder.name) / "plugin"
        cls.digest = build_plugin.build(cls.out)
        cls.plugin = cls.out / "java-standard"
        cls.wrapper = cls.plugin / "bin" / "check.py"
        cls.checker = cls.plugin / "bin" / "javacheck.pyz"

    @classmethod
    def tearDownClass(cls):
        cls._folder.cleanup()

    def run_wrapper(self, *arguments: str, stdin: str | None = None,
                    env: dict[str, str] | None = None,
                    raw: bool = False):
        """Run the built wrapper, as Claude Code would.

        Args:
            *arguments: The arguments of the wrapper.
            stdin: What it reads on standard input.
            env: Variables to add. None removes the hook switch.
            raw: Whether to read the output as bytes, not as text.

        Returns:
            The finished process.
        """
        environment = {**os.environ, **(env or {})}
        if env is None:
            environment.pop(SWITCH, None)
        return subprocess.run(
            [sys.executable, str(self.wrapper), *arguments], input=stdin,
            capture_output=True, text=not raw, env=environment,
            cwd=self.out, check=False, timeout=SECONDS)

    def run_checker(self, *arguments: str, raw: bool = False):
        """Run the built checker alone, as the command line does.

        Args:
            *arguments: The arguments after `check`.
            raw: Whether to read the output as bytes, not as text.

        Returns:
            The finished process.
        """
        return subprocess.run(
            [sys.executable, "-I", str(self.checker), "check", *arguments],
            capture_output=True, text=not raw, cwd=self.out, check=False,
            timeout=SECONDS)


class ThePluginBuild(Built):
    """What the build makes."""

    def test_the_build_has_the_parts_of_a_plugin(self):
        for relative in (
            ".claude-plugin/marketplace.json",
            "java-standard/.claude-plugin/plugin.json",
            "java-standard/bin/check.py",
            "java-standard/bin/javacheck.pyz",
            "java-standard/bin/javacheck.pyz.sha256",
            "java-standard/data/stages.json",
            "java-standard/hooks/hooks.json",
            "java-standard/skills/java-standard/SKILL.md",
            "java-standard/skills/java-check/SKILL.md",
            "java-standard/skills/java-standard/references/standard.md",
            "java-standard/skills/java-standard/references/examples/"
            "com/example/comfort/Currency.java",
        ):
            with self.subTest(part=relative):
                self.assertTrue((self.out / relative).is_file())

    def test_the_wrapper_is_pinned_to_the_built_checker(self):
        text = self.wrapper.read_text(encoding=ENCODING)
        self.assertIn(f'EXPECTED_SHA256 = "{self.digest}"', text)
        data = self.checker.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), self.digest)

    def test_the_reference_files_keep_their_package_folders(self):
        examples = (self.plugin / "skills" / "java-standard" /
                    "references" / "examples")
        found = sorted(path.relative_to(examples).as_posix()
                       for path in examples.rglob("*.java"))
        expected = sorted(path.relative_to(COMFORT).as_posix()
                          for path in COMFORT.rglob("*.java"))
        self.assertTrue(expected)
        self.assertEqual(found, expected)
        for name in found:
            with self.subTest(example=name):
                result = self.run_wrapper("--root", str(examples), name)
                self.assertEqual(result.returncode, 0, result.stdout)

    def test_the_stage_table_names_every_rule(self):
        path = self.plugin / "data" / "stages.json"
        stages = json.loads(path.read_text(encoding=ENCODING))
        self.assertEqual(len(stages), 135)
        self.assertLessEqual(set(stages.values()), {1, 2, 3, 4})

    def test_the_plugin_and_the_marketplace_state_the_checker_version(self):
        plugin = json.loads((self.plugin / ".claude-plugin" /
                             "plugin.json").read_text(encoding=ENCODING))
        market = json.loads((self.out / ".claude-plugin" /
                             "marketplace.json").read_text(encoding=ENCODING))
        self.assertEqual(plugin["version"], version.__version__)
        self.assertEqual(market["plugins"][0]["version"], plugin["version"])

    def test_each_skill_has_a_name_and_a_description(self):
        for skill in ("java-standard", "java-check"):
            text = (self.plugin / "skills" / skill /
                    "SKILL.md").read_text(encoding=ENCODING)
            with self.subTest(skill=skill):
                self.assertTrue(
                    text.startswith(f"---\nname: {skill}\ndescription: "))

    def test_the_build_is_reproducible(self):
        with tempfile.TemporaryDirectory() as folder:
            again = build_plugin.build(Path(folder) / "again")
        self.assertEqual(again, self.digest)

    def test_a_wrapper_with_no_placeholder_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            wrapper = Path(folder) / "check.py"
            wrapper.write_text("x = 1\n", encoding=ENCODING)
            with self.assertRaises(build_plugin.BuildError):
                build_plugin.pin_digest(wrapper, "a" * 64)


class TheWrapper(Built):
    """What the wrapper does."""

    def test_a_conforming_file_gives_the_checkers_own_bytes(self):
        args = ("--root", str(COMFORT), "--format", "json", GOOD_NAME)
        direct = self.run_checker(*args, raw=True)
        wrapped = self.run_wrapper("--root", str(COMFORT), GOOD_NAME,
                                   raw=True)
        self.assertEqual(wrapped.returncode, 0, wrapped.stderr)
        self.assertEqual(wrapped.stdout, direct.stdout)

    def test_a_failing_file_gives_the_checkers_own_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / BAD_NAME).write_text(BAD, encoding=ENCODING)
            direct = self.run_checker("--root", folder, "--format", "json",
                                      BAD_NAME, raw=True)
            wrapped = self.run_wrapper("--root", folder, BAD_NAME, raw=True)
        self.assertEqual(wrapped.returncode, 1)
        self.assertEqual(wrapped.stdout, direct.stdout)

    def test_the_plan_groups_each_finding_by_stage_and_rule(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / BAD_NAME).write_text(BAD, encoding=ENCODING)
            result = self.run_wrapper("--root", folder, "--plan", BAD_NAME)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Stage 3 (Structure) JAV-NAME-001", result.stdout)
        self.assertIn("a.java:", result.stdout)
        self.assertIn("Fix: ", result.stdout)

    def test_a_plan_for_a_conforming_file_says_so(self):
        result = self.run_wrapper("--root", str(COMFORT), "--plan",
                                  GOOD_NAME)
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.startswith("Result: conforms"))

    def test_a_file_outside_the_root_is_an_input_error(self):
        result = self.run_wrapper("--root", str(COMFORT), "../Outside.java")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_no_file_is_a_usage_error(self):
        result = self.run_wrapper("--plan")
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage", result.stderr)

    def test_a_damaged_checker_is_exit_three(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "plugin"
            build_plugin.build(copy)
            checker = copy / "java-standard" / "bin" / "javacheck.pyz"
            checker.write_bytes(checker.read_bytes() + b"x")
            result = subprocess.run(
                [sys.executable,
                 str(copy / "java-standard" / "bin" / "check.py"),
                 "--root", str(COMFORT), GOOD_NAME],
                capture_output=True, text=True, check=False,
                timeout=SECONDS)
        self.assertEqual(result.returncode, 3)
        self.assertIn("does not match", result.stderr)

    def test_verify_compares_the_checker_with_a_published_checksum(self):
        self.assertEqual(self.run_wrapper("--verify", self.digest)
                         .returncode, 0)
        self.assertEqual(self.run_wrapper("--verify", "0" * 64).returncode, 3)
        self.assertEqual(self.run_wrapper("--verify", "no").returncode, 2)


class TheInterpreter(Built):
    """Which Python runs the checker, and when there is no verdict."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        spec = importlib.util.spec_from_file_location("check", cls.wrapper)
        cls.module = importlib.util.module_from_spec(spec)
        with mock.patch.object(sys, "dont_write_bytecode", True):
            spec.loader.exec_module(cls.module)

    def old_python(self, on_path: dict[str, str]):
        """Pretend that the wrapper runs on Python 3.9.

        Args:
            on_path: The path of each interpreter that PATH holds.

        Returns:
            The patches, as one context manager each.
        """
        return (mock.patch.object(sys, "version_info", (3, 9, 6)),
                mock.patch.object(self.module.shutil, "which", on_path.get))

    def test_the_wrapper_loads_before_python_3_10(self):
        text = self.wrapper.read_text(encoding=ENCODING)
        self.assertIn("\nfrom __future__ import annotations\n", text)

    def test_a_new_enough_python_runs_the_checker_itself(self):
        self.assertEqual(self.module.interpreter(), sys.executable)

    def test_an_older_python_takes_one_from_the_path(self):
        version_patch, path_patch = self.old_python(
            {"python3.13": "/opt/python3.13"})
        with version_patch, path_patch:
            found = self.module.interpreter()
        self.assertEqual(found, "/opt/python3.13")

    def test_no_new_enough_python_is_exit_three(self):
        version_patch, path_patch = self.old_python({})
        with version_patch, path_patch:
            result = self.module.run_checker(str(COMFORT), [GOOD_NAME],
                                             "json")
        self.assertEqual((result.returncode, result.stdout), (3, ""))
        self.assertIn("Python 3.12 or later", result.stderr)

    def test_a_run_that_does_not_finish_is_exit_three(self):
        expired = subprocess.TimeoutExpired("check", 120)
        with mock.patch.object(self.module.subprocess, "run",
                               side_effect=expired):
            result = self.module.run_checker(str(COMFORT), [GOOD_NAME],
                                             "json")
        self.assertEqual((result.returncode, result.stdout), (3, ""))
        self.assertIn("did not finish", result.stderr)


class TheHook(Built):
    """What the hook does."""

    def hook(self, path: Path, *, on: bool = True):
        """Send the hook a tool call that wrote a file.

        Args:
            path: The file that was written.
            on: Whether the hook is switched on.

        Returns:
            The finished process.
        """
        payload = json.dumps({"tool_input": {"file_path": str(path)}})
        return self.run_wrapper("--hook", stdin=payload,
                                env={SWITCH: "1"} if on else None)

    def test_it_does_nothing_unless_switched_on(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / BAD_NAME
            target.write_text(BAD, encoding=ENCODING)
            result = self.hook(target, on=False)
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, "", ""))

    def test_it_checks_a_written_file_and_gives_the_checkers_own_text(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / BAD_NAME
            target.write_text(BAD, encoding=ENCODING)
            result = self.hook(target)
            direct = self.run_checker("--root", target.anchor, str(target))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr, direct.stdout)

    def test_it_is_silent_for_a_conforming_file_in_its_package_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            for reference in sorted((COMFORT / FOLDER).glob("*.java")):
                target = Path(folder) / FOLDER / reference.name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(reference.read_bytes())
                with self.subTest(target=reference.name):
                    result = self.hook(target)
                    self.assertEqual(
                        (result.returncode, result.stdout, result.stderr),
                        (0, "", ""))

    def test_it_is_silent_for_other_files_and_missing_files(self):
        with tempfile.TemporaryDirectory() as folder:
            other = Path(folder) / "notes.txt"
            other.write_text(BAD, encoding=ENCODING)
            for target in (other, Path(folder) / "Missing.java"):
                with self.subTest(target=target.name):
                    result = self.hook(target)
                    self.assertEqual(
                        (result.returncode, result.stdout, result.stderr),
                        (0, "", ""))

    def test_it_ignores_input_that_is_not_a_tool_call(self):
        result = self.run_wrapper("--hook", stdin="not json",
                                  env={SWITCH: "1"})
        self.assertEqual(result.returncode, 0)
