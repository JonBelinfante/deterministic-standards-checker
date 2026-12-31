# python-kind: test
"""Determinism (A-3; PRD AC1, AC2): the same input gives the same bytes.

The output is the same on repeat, in any file order, for a file named
twice or in two ways, from any working folder, under any locale or
environment (a `JAVA_HOME` that does not exist, a `PATH` with no `java`,
another `HOME`), for any hash seed, and in a process of its own. No Java
installation is needed. The output is UTF-8 in every locale, names that
are not ASCII included (reading 29, tests/test_main.py).
"""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from tests.test_system_support import (
    CLEAN_NAME,
    JAVA_FOLDER,
    NAMES,
    WithFolder,
)

SEEDS = ("0", "1", "4242")
LOCALES = (
    "C",
    "POSIX",
    "de_DE.UTF-8",
    "tr_TR.UTF-8",
    "xx_XX.nonesuch",
    "en_US.ISO8859-1",
    "en_US.US-ASCII",
)
UTF_8_LOCALES = ("C", "xx_XX.nonesuch")
ENVIRONMENT = {
    "LANG": "de_DE.UTF-8",
    "LC_ALL": "tr_TR.UTF-8",
    "LC_CTYPE": "C",
    "TZ": "Pacific/Kiritimati",
    "HOME": "/nowhere",
    "PWD": "/nowhere",
    "USER": "nobody",
    "HOSTNAME": "elsewhere",
    "JAVA_HOME": "/nowhere/no/java/here",
    "JAVA_TOOL_OPTIONS": "-Dfile.encoding=ISO-8859-1",
    "CLASSPATH": "/nowhere/classes",
    "PATH": "",
    "JAVACHECK_TEST": "1",
}


def _restore(saved: dict[str, str | None]) -> None:
    for key, value in saved.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value


class TheOutput(WithFolder):
    """Runs through the command line function."""

    def test_the_run_has_findings_so_the_test_means_something(self):
        code, out, _ = self.run_check(NAMES)
        self.assertEqual(code, 1)
        files = json.loads(out)["files"]
        rules = set()
        for file in files:
            rules.update(item["rule"] for item in file["findings"])
        self.assertIn("JAV-STRUCT-001", rules)
        self.assertIn("JAV-STRUCT-003", rules)
        self.assertIn("JAV-LAY-001", rules)
        self.assertIn("JAV-NAME-009", rules)
        results = [file["result"] for file in files]
        self.assertIn("conforms", results)

    def test_repeat_runs_are_byte_identical(self):
        for form in ("json", "text"):
            with self.subTest(form=form):
                runs = {self.run_check(NAMES, form) for _ in range(5)}
                self.assertEqual(len(runs), 1)

    def test_file_order_does_not_change_the_verdict(self):
        forward = self.run_check(NAMES)
        self.assertEqual(forward, self.run_check(list(reversed(NAMES))))
        self.assertEqual(forward, self.run_check(sorted(NAMES)))
        shuffled = [NAMES[2], NAMES[4], NAMES[0], NAMES[3], NAMES[1]]
        self.assertEqual(forward, self.run_check(shuffled))

    def test_the_files_are_reported_in_byte_order_of_the_path(self):
        out = self.run_check(list(reversed(NAMES)))[1]
        paths = [file["path"] for file in json.loads(out)["files"]]
        self.assertEqual(paths, sorted(paths, key=lambda name: name.encode()))
        self.assertEqual(json.loads(out)["header"]["inputs"], paths)

    def test_a_file_named_twice_is_judged_once(self):
        once = self.run_check(NAMES)
        self.assertEqual(once, self.run_check([*NAMES, NAMES[0], NAMES[3]]))
        self.assertEqual(len(json.loads(once[1])["files"]), len(NAMES))

    def test_a_file_named_in_two_ways_is_judged_once(self):
        once = self.run_check(NAMES)
        other = [
            NAMES[0],
            "./" + NAMES[1],
            "a/../" + NAMES[2],
            *NAMES[3:],
            "b/./../b/Broken.java",
            str(self.root / NAMES[0]),
        ]
        self.assertEqual(once, self.run_check(other))

    def test_the_working_folder_does_not_change_the_verdict(self):
        here = self.run_check(NAMES)
        os.chdir(tempfile.gettempdir())
        self.assertEqual(here, self.run_check(NAMES))
        os.chdir(self.root)
        self.assertEqual(here, self.run_check(NAMES))

    def test_a_root_given_as_a_dot_is_the_same_root(self):
        absolute = self.run_check(NAMES)
        os.chdir(self.root)
        self.assertEqual(absolute, self.run_check(NAMES, root="."))
        os.chdir(self.root.parent)
        self.assertEqual(absolute, self.run_check(NAMES, root=self.root.name))

    def test_the_place_of_the_root_does_not_change_the_verdict(self):
        first = self.run_check(NAMES)
        self.assertNotIn(str(self.root), first[1])
        self.assertNotIn(self.root.name, first[1])
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        for name in NAMES:
            target = Path(other.name) / "deeper" / "still" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((self.root / name).read_bytes())
        moved = Path(other.name) / "deeper" / "still"
        self.assertEqual(first, self.run_check(NAMES, root=moved))

    def test_the_locale_and_environment_do_not_change_the_verdict(self):
        saved = {key: os.environ.get(key) for key in ENVIRONMENT}
        self.addCleanup(_restore, saved)
        plain = self.run_check(NAMES)
        plain_text = self.run_check(NAMES, "text")
        os.environ.update(ENVIRONMENT)
        self.assertEqual(plain, self.run_check(NAMES))
        self.assertEqual(plain_text, self.run_check(NAMES, "text"))

    def test_a_java_home_that_does_not_exist_changes_nothing(self):
        saved = {key: os.environ.get(key) for key in ("JAVA_HOME", "PATH")}
        self.addCleanup(_restore, saved)
        plain = self.run_check(NAMES)
        os.environ["JAVA_HOME"] = str(self.root / "no" / "such" / "jdk")
        self.assertFalse(Path(os.environ["JAVA_HOME"]).exists())
        self.assertEqual(plain, self.run_check(NAMES))
        os.environ.pop("JAVA_HOME")
        self.assertEqual(plain, self.run_check(NAMES))

    def test_a_path_with_no_java_changes_nothing(self):
        saved = {key: os.environ.get(key) for key in ("PATH",)}
        self.addCleanup(_restore, saved)
        plain = self.run_check(NAMES)
        empty = tempfile.TemporaryDirectory()
        self.addCleanup(empty.cleanup)
        os.environ["PATH"] = empty.name
        self.assertEqual(plain, self.run_check(NAMES))
        os.environ.pop("PATH")
        self.assertEqual(plain, self.run_check(NAMES))

    def test_the_output_has_no_time_and_no_host(self):
        out = self.run_check(NAMES)[1]
        header = json.loads(out)["header"]
        self.assertEqual(
            sorted(header),
            [
                "checker",
                "checkerVersion",
                "constitutionVersion",
                "inputs",
                "rulesChecked",
                "rulesInStandard",
                "standard",
                "standardVersion",
                "thresholds",
            ],
        )

    def test_the_text_output_is_stable_too(self):
        text = self.run_check(NAMES, "text")
        self.assertEqual(text, self.run_check(NAMES, "text"))
        self.assertIn("conforms to the Java standard, version 2", text[1])

    def test_a_name_that_is_not_ascii_is_written_as_it_is(self):
        name = "caf\u00e9/\u4e2d\u6587/Ke\u0301.java"
        self.write(name, b"// java-kind: library\nclass A {}\n")
        for form in ("json", "text"):
            with self.subTest(form=form):
                code, out, err = self.run_check([name], form)
                self.assertEqual((code, err), (1, ""))
                self.assertIn(name, out)
                self.assertEqual(
                    (code, out, err), self.run_check([name, name], form)
                )


class TheProcess(WithFolder):
    """Runs through a process of its own."""

    def _environment(self, **more: str) -> dict[str, str]:
        environment = {
            "PATH": os.environ.get("PATH", ""),
            "PYTHONPATH": str(JAVA_FOLDER),
        }
        environment.update(more)
        return environment

    def _process(
        self,
        names: list[str],
        form: str = "json",
        cwd: Path | str | None = None,
        **more: str,
    ) -> tuple[int, bytes, bytes]:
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
                form,
                *names,
            ],
            capture_output=True,
            env=self._environment(**more),
            cwd=str(cwd or self.root),
            check=False,
            timeout=120,
        )
        return done.returncode, done.stdout, done.stderr

    def test_the_hash_seed_does_not_change_the_output(self):
        for form in ("json", "text"):
            with self.subTest(form=form):
                runs = {
                    self._process(NAMES, form, PYTHONHASHSEED=seed)
                    for seed in SEEDS
                }
                self.assertEqual(len(runs), 1)

    def test_a_process_gives_what_the_command_line_function_gives(self):
        for form in ("json", "text"):
            with self.subTest(form=form):
                code, out, err = self.run_check(NAMES, form)
                done = self._process(NAMES, form, PYTHONHASHSEED="0")
                self.assertEqual(
                    done, (code, out.encode("utf-8"), err.encode("utf-8"))
                )

    def test_the_file_order_and_a_repeated_name_change_nothing(self):
        first = self._process(NAMES)
        self.assertEqual(first[0], 1)
        self.assertEqual(first, self._process(list(reversed(NAMES))))
        self.assertEqual(first, self._process([*NAMES, NAMES[1]]))

    def test_the_working_folder_changes_nothing(self):
        first = self._process(NAMES)
        elsewhere = tempfile.gettempdir()
        self.assertEqual(first, self._process(NAMES, cwd=elsewhere))
        self.assertEqual(first, self._process(NAMES, cwd=self.root / "a"))

    def test_the_locale_changes_nothing(self):
        first = self._process(NAMES)
        for locale in LOCALES:
            with self.subTest(locale=locale):
                done = self._process(NAMES, LC_ALL=locale, LANG=locale)
                self.assertEqual(first, done)

    def test_the_environment_changes_nothing(self):
        first = self._process(NAMES)
        moved = {
            key: value for key, value in ENVIRONMENT.items() if key != "PATH"
        }
        self.assertEqual(first, self._process(NAMES, **moved))

    def test_a_java_home_that_does_not_exist_changes_nothing(self):
        first = self._process(NAMES)
        done = self._process(NAMES, JAVA_HOME=str(self.root / "no" / "jdk"))
        self.assertEqual(first, done)

    def test_a_path_with_no_java_changes_nothing(self):
        first = self._process(NAMES)
        empty = tempfile.TemporaryDirectory()
        self.addCleanup(empty.cleanup)
        self.assertEqual(first, self._process(NAMES, PATH=empty.name))

    def test_a_process_with_no_environment_but_the_path_gives_the_same(self):
        first = self._process(NAMES)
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
                *NAMES,
            ],
            capture_output=True,
            env={"PYTHONPATH": str(JAVA_FOLDER)},
            cwd=str(self.root),
            check=False,
            timeout=120,
        )
        self.assertEqual(first, (done.returncode, done.stdout, done.stderr))

    def test_the_output_is_utf_8_in_a_utf_8_or_unknown_locale(self):
        name = "caf\u00e9/\u4e2d\u6587.java"
        self.write(name, b"// java-kind: library\nclass A {}\n")
        for form in ("json", "text"):
            for locale in UTF_8_LOCALES:
                with self.subTest(form=form, locale=locale):
                    code, out, err = self._process(
                        [name], form, LC_ALL=locale, LANG=locale
                    )
                    self.assertEqual((code, err), (1, b""))
                    self.assertIn(name.encode("utf-8"), out)
                    out.decode("utf-8")

    def test_the_clean_file_alone_conforms_in_a_process(self):
        code, out, err = self._process([CLEAN_NAME], "text")
        self.assertEqual((code, err), (0, b""))
        self.assertIn(b"conforms to the Java standard, version 2", out)
