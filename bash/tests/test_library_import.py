# python-kind: test
"""Test that a script that imports a library conforms and runs.

A script that imports a library conforms, and really finds the library
from any working directory (decision 021).

The executable is the reference script hello.sh with its own `greet`
function replaced by one from a library in a sibling folder, so the
proof is of a whole script and not of a fragment.
"""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile
from tests.helpers import needs, read_text, TESTDATA
from tests.helpers import BASH

LIBRARY = """# script-kind: library
# Purpose: Build the greeting that scripts print.
# Usage: source "${SCRIPT_DIR}../common/greeting.sh"
# Requires: none
# Exit codes: none

# Print a greeting for a name.
greeting::hello() {
  local name="${1:?name required}"

  printf 'Hello, %s.\\n' "${name}"
}
"""


FROM_SCRIPT_DIRECTORY = 'readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"\n'


def executable_text(
    import_line='source "${SCRIPT_DIR}../common/greeting.sh"\n',
    declaration=FROM_SCRIPT_DIRECTORY,
    environment="",
):
    """Give hello.sh with `greet` taken from the library.

    Args:
        import_line: The line that imports.
        declaration: The declaration it needs.
        environment: The environment line it needs.

    Returns:
        The script.
    """
    text = read_text(TESTDATA, "comfort", "hello.sh")
    text = (
        text.replace(
            "readonly RUN_LOG_DIR=", environment + "readonly RUN_LOG_DIR=", 1
        )
        if environment
        else text
    )
    text = text.replace(
        'readonly SCRIPT_NAME="${0##*/}"\n',
        'readonly SCRIPT_NAME="${0##*/}"\n' + declaration,
        1,
    )
    constant = 'readonly RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"\n'
    text = text.replace(constant, constant + "\n" + import_line, 1)
    start, end = text.index(
        "# Print a greeting for a name.\ngreet()"
    ), text.index("# Script entry point.")
    return (text[:start] + text[end:]).replace(
        'greet "${1:-world}"', 'greeting::hello "${1:-world}"'
    )


@needs(BASH, "Bash 5.0 or later (on macOS: brew install bash)")
class AScriptThatImportsALibrary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        for sub in ("app", "common"):
            os.makedirs(str(Path(cls.folder.name, sub)))
        cls.app = str(Path(cls.folder.name, "app", "app.sh"))
        cls.library = str(Path(cls.folder.name, "common", "greeting.sh"))
        with open(cls.app, "w", encoding="utf-8") as handle:
            handle.write(executable_text())
        with open(cls.library, "w", encoding="utf-8") as handle:
            handle.write(LIBRARY)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def verdict(self, path):
        with open(path, "rb") as handle:
            source = SourceFile(
                str(Path(path).relative_to(self.folder.name)), handle.read()
            )
        return Orchestrator(Catalogue.load(), all_rules(), Thresholds()).check(
            [source]
        )

    def test_the_executable_and_the_library_both_conform(self):
        for path in (self.app, self.library):
            with self.subTest(path=Path(path).name):
                verdict = self.verdict(path)
                self.assertEqual(
                    [
                        (finding.rule, finding.line, finding.detail)
                        for finding in verdict.files[0].findings
                    ],
                    [],
                )
                self.assertEqual(verdict.result, "pass")

    def run_app(self, command, cwd):
        env = dict(os.environ, RUN_LOG_DIR=self.folder.name)
        return subprocess.run(
            command,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=600,
        )

    def test_it_finds_the_library_from_any_working_directory(self):
        app_dir = str(Path(self.app).parent)
        for label, command, cwd in (
            ("absolute path", [BASH, self.app, "Jon"], "/"),
            ("bare name", [BASH, "app.sh", "Jon"], app_dir),
            ("relative path", [BASH, "app/app.sh", "Jon"], self.folder.name),
            ("dot slash", [BASH, "./app.sh", "Jon"], app_dir),
        ):
            with self.subTest(how=label):
                result = self.run_app(command, cwd)
                self.assertEqual(
                    (result.returncode, result.stdout, result.stderr),
                    (0, "Hello, Jon.\n", ""),
                )

    def write_variant(self, name, **parts):
        path = str(Path(self.folder.name, "app", name))
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(executable_text(**parts))
        return path

    def test_an_import_from_the_current_directory_depends_on_where_it_runs(
        self,
    ):
        """Check an import from the current directory depends on where.

        Check that an import relative to the current directory conforms
        and depends on where it runs.
        """
        path = self.write_variant(
            "current.sh",
            import_line="source '../common/greeting.sh'\n",
            declaration="",
        )
        verdict = self.verdict(path)
        self.assertEqual(
            [
                (finding.rule, finding.line, finding.detail)
                for finding in verdict.files[0].findings
            ],
            [],
        )
        app_dir = str(Path(path).parent)
        good = self.run_app([BASH, "current.sh", "Jon"], app_dir)
        self.assertEqual((good.returncode, good.stdout), (0, "Hello, Jon.\n"))
        elsewhere = self.run_app(
            [BASH, path, "Jon"], self.folder.name
        )  # the same script, started from another folder
        self.assertNotEqual(elsewhere.returncode, 0)
        self.assertNotIn("Hello", elsewhere.stdout)

    def test_an_environment_directory_import_conforms_with_the_variable(self):
        """Check an environment directory import conforms with the.

        Check that an import relative to an environment directory
        conforms and follows the variable.
        """
        path = self.write_variant(
            "environment.sh",
            import_line='source "${LIB_DIR}/greeting.sh"\n',
            declaration="",
            environment='readonly LIB_DIR="${LIB_DIR:-../common}"\n',
        )
        verdict = self.verdict(path)
        self.assertEqual(
            [
                (finding.rule, finding.line, finding.detail)
                for finding in verdict.files[0].findings
            ],
            [],
        )
        common = str(Path(self.folder.name, "common"))
        env = dict(os.environ, RUN_LOG_DIR=self.folder.name, LIB_DIR=common)
        result = subprocess.run(
            [BASH, path, "Jon"],
            cwd="/",
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=600,
        )
        self.assertEqual(
            (result.returncode, result.stdout), (0, "Hello, Jon.\n")
        )  # from anywhere, because the variable is absolute

    def test_a_missing_library_stops_the_script(self):
        moved = self.library + ".moved"
        os.rename(self.library, moved)
        try:
            result = self.run_app([BASH, self.app, "Jon"], self.folder.name)
        finally:
            os.rename(moved, self.library)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Hello", result.stdout)
