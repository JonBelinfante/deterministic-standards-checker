# python-kind: test
"""Safety (A-3; PRD AC3, AC12, F9): the input is data and never runs.

A file is read and parsed. It is never compiled, run, loaded or
followed: a file that imports a class, extends a class that is defined
in the next file, or names a path opens nothing. Only the named files
and the configuration file are read, no file is created, changed or
deleted, no program is started (no Java tool among them) and there is
no network.
"""

import contextlib
import io
import json
import os
from pathlib import Path
import socket
import stat
import subprocess
import sys
from unittest import mock

from javacheck import catalogue, cli
from tests.test_system_support import JAVA_FOLDER, Touched, WithFolder

TRAP = "trap-was-run"
MODULE = "evil_module_of_the_safety_test"
HOSTILE = (
    "// java-kind: application\n"
    "package a;\n"
    "\n"
    f"import {MODULE}.Evil;\n"
    f"import static {MODULE}.Evil.run;\n"
    "import java.io.File;\n"
    "\n"
    "public class Hostile extends Base implements Helper {\n"
    "  static {\n"
    f'    Runtime.getRuntime().exec("touch {TRAP}");\n'
    "  }\n"
    "\n"
    "  public static void main(String[] args) throws Exception {\n"
    f'    new ProcessBuilder("touch", "{TRAP}").start();\n'
    f'    new java.io.FileWriter("{TRAP}").write("x");\n'
    '    new File("/etc/passwd");\n'
    '    new File("../outside.txt");\n'
    '    new File("secret/data.txt");\n'
    '    Class.forName("a.Base");\n'
    "    System.exit(7);\n"
    "  }\n"
    "}\n"
)
BASE = "// java-kind: library\npackage a;\n\nfinal class Base { void ( }\n"
HELPER = "// java-kind: library\npackage a;\n\ninterface Helper {}\n"
MODULE_CODE = f"open('{TRAP}', 'w').write('x')\n"
DECOYS = {
    "root/a/Base.java": BASE,
    "root/a/Helper.java": HELPER,
    f"root/{MODULE}.py": MODULE_CODE,
    "root/secret/data.txt": "data\n",
    "outside.txt": "outside\n",
}
TARGET = "a/Hostile.java"


class WithDecoys(WithFolder):
    """A root inside a folder, with the files that a file refers to."""

    populate = False

    def setUp(self):
        """Write the target and the files it refers to."""
        super().setUp()
        self.top = self.root
        self.root = self.top / "root"
        self.root.mkdir()
        self.write_all(HOSTILE)
        os.chdir(self.root)

    def write_all(self, hostile: str) -> None:
        """Write the target, and the files that the target refers to.

        Args:
            hostile: The text of the target.
        """
        self.write(TARGET, hostile)
        for name, text in DECOYS.items():
            target = self.top / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")

    def snapshot_top(self) -> dict[str, tuple[str, int]]:
        """Give each file under the top folder, with its digest.

        Returns:
            A dictionary from path to the digest and the change time.
        """
        self.root, kept = self.top, self.root
        try:
            return self.snapshot()
        finally:
            self.root = kept

    def resolved(self, paths: list[str]) -> list[Path]:
        """Resolve each path, and keep those in this test's folder.

        Args:
            paths: The paths as the run gave them.

        Returns:
            The resolved paths that are under the top folder.
        """
        top = self.top.resolve()
        found = [Path(path).resolve() for path in paths]
        return [path for path in found if path.is_relative_to(top)]

    def as_names(self, paths: list[str]) -> list[str]:
        """Write each path under the top folder relative to it.

        Args:
            paths: The paths as the run gave them.

        Returns:
            The names, with `/` separators.
        """
        top = self.top.resolve()
        return [
            path.relative_to(top).as_posix() for path in self.resolved(paths)
        ]


def _allow_writing(paths: list[Path]) -> None:
    # Give the owner back the right to write to each path.
    #
    # Args:
    #     paths: The folders and files.
    for path in paths:
        path.chmod(stat.S_IRWXU)


class TheInputIsInert(WithDecoys):
    """The file is read as data."""

    def test_nothing_in_the_file_is_run(self):
        code, out, err = self.run_check([TARGET])
        self.assertEqual((code, err), (1, ""))
        self.assertFalse((self.root / TRAP).exists())
        self.assertFalse((self.top / TRAP).exists())
        self.assertFalse(Path(TRAP).exists())
        self.assertIn("JAV-STRUCT-009", out)

    def test_no_file_is_created_changed_or_deleted(self):
        before = self.snapshot_top()
        self.assertIn("root/a/Hostile.java", before)
        for form in ("json", "text"):
            self.run_check([TARGET], form)
            self.run_check([TARGET, "a/Base.java", "a/Helper.java"], form)
        self.assertEqual(before, self.snapshot_top())

    def test_a_root_that_cannot_be_written_still_gives_a_verdict(self):
        plain = self.run_check([TARGET])
        everything = [self.root, *self.root.rglob("*")]
        folders = [path for path in everything if path.is_dir()]
        files = [path for path in everything if path.is_file()]
        self.addCleanup(_allow_writing, folders + files)
        for path in files:
            path.chmod(stat.S_IRUSR)
        for path in folders:
            path.chmod(stat.S_IRUSR | stat.S_IXUSR)
        self.assertEqual(plain, self.run_check([TARGET]))

    def test_only_the_named_file_is_opened(self):
        self.run_check([TARGET])
        with Touched() as touched:
            self.run_check([TARGET])
        self.assertEqual(
            self.as_names(touched.opened), ["root/a/Hostile.java"]
        )

    def test_a_file_named_twice_is_opened_once(self):
        self.run_check([TARGET])
        with Touched() as touched:
            self.run_check([TARGET, "./" + TARGET, TARGET])
        self.assertEqual(
            self.as_names(touched.opened), ["root/a/Hostile.java"]
        )

    def test_nothing_else_is_looked_at(self):
        self.run_check([TARGET])
        with Touched() as touched:
            self.run_check([TARGET])
        target = (self.root / TARGET).resolve()
        allowed = {target, *target.parents}
        for path in self.resolved(touched.looked):
            with self.subTest(path=path):
                self.assertIn(path, allowed)

    def test_an_import_is_not_followed(self):
        with mock.patch.object(sys, "path", [str(self.root), *sys.path]):
            self.run_check([TARGET])
        self.assertNotIn(MODULE, sys.modules)
        self.assertFalse((self.root / TRAP).exists())

    def test_a_superclass_in_the_next_file_is_not_opened_or_used(self):
        with Touched() as touched:
            code, out, _ = self.run_check([TARGET])
        self.assertEqual(code, 1)
        names = self.as_names(touched.opened + touched.looked)
        for decoy in ("Base.java", "Helper.java"):
            self.assertFalse([name for name in names if decoy in name])
        self.assertNotIn("Base", out)

    def test_a_referenced_file_makes_no_difference(self):
        with_files = self.run_check([TARGET])
        for name in DECOYS:
            (self.top / name).unlink()
        self.assertEqual(with_files, self.run_check([TARGET]))
        self.assertFalse((self.root / "a" / "Base.java").exists())

    def test_a_referenced_file_that_is_named_is_judged_by_itself(self):
        alone = json.loads(self.run_check([TARGET])[1])["files"][0]
        out = self.run_check([TARGET, "a/Base.java", "a/Helper.java"])[1]
        files = {item["path"]: item for item in json.loads(out)["files"]}
        self.assertEqual(files[TARGET], alone)
        base = {item["rule"] for item in files["a/Base.java"]["findings"]}
        helper = {item["rule"] for item in files["a/Helper.java"]["findings"]}
        self.assertIn("JAV-STRUCT-001", base)
        self.assertNotIn("JAV-STRUCT-001", helper)

    def test_a_path_in_the_text_is_not_opened(self):
        with Touched() as touched:
            self.run_check([TARGET])
        names = self.as_names(touched.opened + touched.looked)
        self.assertFalse(
            [
                name
                for name in names
                if "data.txt" in name or "outside.txt" in name
            ]
        )
        for path in touched.opened + touched.looked:
            self.assertNotIn("passwd", path)

    def test_the_other_commands_open_nothing(self):
        for argv in (["version"], ["rules"], ["explain", "DOC-001"]):
            with self.subTest(argv=argv), Touched() as touched:
                out, err = self.run_command(argv)
            self.assertEqual(self.resolved(touched.opened), [])
            self.assertEqual(self.resolved(touched.looked), [])
            self.assertEqual(err, "")
            self.assertTrue(out)

    def run_command(self, argv: list[str]) -> tuple[str, str]:
        """Run a command with no rules.

        Args:
            argv: The arguments after the program name.

        Returns:
            What was written to standard output and standard error.
        """
        out, err = io.StringIO(), io.StringIO()
        cli.main(
            argv, data=catalogue.Catalogue.load(), rules=[], out=out, err=err
        )
        return out.getvalue(), err.getvalue()


class OnlyTheNamedFilesAreRead(WithDecoys):
    """The files that the command line names, and no others."""

    def test_the_configuration_file_is_read_and_nothing_else(self):
        settings = self.write("settings.cfg", "max_file_lines = 100\n")
        self.run_check([TARGET], extra=["--config", str(settings)])
        with Touched() as touched:
            code = self.run_check([TARGET], extra=["--config", str(settings)])
        self.assertEqual(code[0], 1)
        self.assertEqual(
            sorted(self.as_names(touched.opened)),
            ["root/a/Hostile.java", "root/settings.cfg"],
        )

    def test_a_file_that_is_not_named_is_not_judged(self):
        out = self.run_check([TARGET])[1]
        self.assertNotIn("Base.java", out)
        self.assertNotIn("Helper.java", out)
        self.assertNotIn("data.txt", out)

    def test_a_folder_named_as_a_file_is_not_listed(self):
        with Touched() as touched:
            code, _, err = self.run_check(["a"])
        self.assertEqual(code, 2)
        self.assertIn("a is missing or is not a file", err)
        self.assertEqual(
            [
                path
                for path in touched.looked
                if path.endswith(("Base.java", "Helper.java"))
            ],
            [],
        )


class ThereIsNoNetwork(WithDecoys):
    """No socket is opened and no name is looked up."""

    def test_there_is_no_network(self):
        refuse = AssertionError("network")
        with contextlib.ExitStack() as stack:
            for name in (
                "socket",
                "create_connection",
                "getaddrinfo",
                "gethostbyname",
                "gethostname",
            ):
                stack.enter_context(
                    mock.patch.object(socket, name, side_effect=refuse)
                )
            code = self.run_check([TARGET])[0]
        self.assertEqual(code, 1)


class NoProgramIsStarted(WithDecoys):
    """Neither a Java tool nor any other program is run."""

    def test_no_program_is_started_in_the_process(self):
        refuse = AssertionError("a program was started")
        with contextlib.ExitStack() as stack:
            for owner, name in (
                (subprocess, "Popen"),
                (os, "system"),
                (os, "popen"),
                (os, "fork"),
                (os, "execv"),
                (os, "posix_spawn"),
                (os, "spawnv"),
            ):
                stack.enter_context(
                    mock.patch.object(owner, name, side_effect=refuse)
                )
            code = self.run_check([TARGET])[0]
        self.assertEqual(code, 1)

    def test_a_java_tool_on_the_path_is_never_run(self):
        tools = self.top / "bin"
        tools.mkdir()
        mark = self.top / "tool-was-run"
        for name in ("java", "javac", "jshell", "jar", "touch"):
            script = tools / name
            script.write_text(
                f"#!/bin/sh\necho {name} >> '{mark}'\n", encoding="utf-8"
            )
            script.chmod(stat.S_IRWXU)
        done = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "javacheck",
                "check",
                "--root",
                str(self.root),
                "--format",
                "json",
                TARGET,
            ],
            capture_output=True,
            check=False,
            timeout=120,
            cwd=self.root,
            env={
                "PATH": str(tools),
                "PYTHONPATH": str(JAVA_FOLDER),
                "JAVA_HOME": str(self.top),
            },
        )
        self.assertEqual(done.returncode, 1)
        self.assertFalse(mark.exists())
        self.assertFalse((self.root / TRAP).exists())


class TheSpyCatchesWhatItWatches(WithDecoys):
    """The checks above mean something only if the spy sees a read."""

    def test_a_read_a_status_and_a_listing_are_seen(self):
        decoy = self.root / "a" / "Base.java"
        with Touched() as touched:
            decoy.read_bytes()
            decoy.stat()
            list(decoy.parent.iterdir())
            os.listdir(decoy.parent)
        self.assertEqual(self.as_names(touched.opened), ["root/a/Base.java"])
        self.assertIn(str(decoy), touched.looked)
        self.assertIn(str(decoy.parent), touched.looked)

    def test_a_file_that_a_rule_would_read_is_seen(self):
        with Touched() as touched:
            (self.root / "a" / "Helper.java").write_text("x", encoding="utf-8")
        self.assertEqual(self.as_names(touched.opened), ["root/a/Helper.java"])
