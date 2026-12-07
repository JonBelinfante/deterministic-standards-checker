# python-kind: test
"""Test the migration tool tools/use_runtime.py.

The migration tool tools/use_runtime.py: it converts, and it brings
blocks of an earlier version up to date.

The tool is not part of the checker and judges nothing. These tests show
what it does to text: removes only what is exactly the standard's, adds
the import, prunes `# Requires:`, and (with --refresh) replaces only
what is exactly an earlier version's block, so a block the author edited
is left for the checker to report. The earlier text is taken from
tools/runtime_history.py, so the tests do not change when the current
text does.
"""
from __future__ import annotations
from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from bashcheck.blocks import canonical_lines
from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile
from tests.helpers import read_text
from tools import runtime_blocks, runtime_refresh, use_runtime
from tools.runtime_history import KNOWN

OLD = KNOWN["6"]
NEW_CLEANUP_LINES = ("cleanup() {", 'end_run_log "${?}"', "}")
NEW_CLEANUP_TEXT = (
    '# Conclude the run.\ncleanup() {\n  end_run_log "${?}"\n}\n'
)
# A script that already has the two signal functions, so that refreshing
# adds nothing of them.
SIGNAL_STUBS = "on_signal() {\n  :\n}\n\ntrap_signals() {\n  :\n}\n"


def main_with(arguments: list[str]) -> int:
    """Run the tool as the command line would.

    Args:
        arguments: The arguments.

    Returns:
        The exit status and what was printed.
    """
    with mock.patch.object(sys, "argv", ["use_runtime", *arguments]):
        return use_runtime.main()


def function(name: str, comment: str = "") -> str:
    """Write a function as an earlier version had it.

    A function as an earlier version had it: its lines of code, with an
    optional comment above.

    Args:
        name: The function name.
        comment: Its comment.

    Returns:
        The text of the function.
    """
    return (f"# {comment}\n" if comment else "") + "\n".join(OLD[name]) + "\n"


def current_with_new_cleanup() -> dict[str, tuple[list[str], str]]:
    """Give the current blocks with a changed `cleanup`.

    Returns:
        The blocks.
    """
    current = runtime_blocks.current_blocks()
    current["cleanup"] = (NEW_CLEANUP_LINES, NEW_CLEANUP_TEXT)
    current["end_run_log"] = (
        ("end_run_log() {", "}"),
        "# Conclude.\nend_run_log() {\n  :\n}\n",
    )
    return current


class RefreshReplacesAnEarlierVersion(unittest.TestCase):
    def test_an_exact_earlier_function_is_replaced_with_its_comment(self):
        """Check an exact earlier function is replaced with its comment.

        Check that a function that is exactly the earlier text is
        replaced with its comment.
        """
        text = (
            "x=1\n\n"
            + function("cleanup", "Old comment.")
            + "\n"
            + SIGNAL_STUBS
            + "\nmain() {\n  :\n}\n"
        )
        new, refreshed = runtime_refresh.refresh(
            text, "script.sh", current_with_new_cleanup()
        )
        self.assertEqual(refreshed, ["cleanup"])
        self.assertIn(NEW_CLEANUP_TEXT, new)
        self.assertNotIn("Old comment.", new)
        self.assertNotIn("rm -rf", new)
        self.assertTrue(
            new.startswith("x=1\n\n") and new.endswith("\nmain() {\n  :\n}\n")
        )

    def test_a_function_the_author_edited_is_left_alone(self):
        edited = (
            function("cleanup").replace("rm -rf", "rm -f")
            + "\n"
            + SIGNAL_STUBS
        )
        new, refreshed = runtime_refresh.refresh(
            edited, "script.sh", current_with_new_cleanup()
        )
        self.assertEqual((new, refreshed), (edited, []))

    def test_a_function_that_is_already_current_is_left_alone(self):
        text = NEW_CLEANUP_TEXT + "\n" + SIGNAL_STUBS + "\nmain() {\n  :\n}\n"
        self.assertEqual(
            runtime_refresh.refresh(
                text, "script.sh", current_with_new_cleanup()
            ),
            (text, []),
        )

    def test_a_newly_called_function_is_added_before_its_caller(self):
        """Check a newly called function is added before its caller.

        Check that a function the refreshed one now calls is added
        before it when missing.
        """
        current = current_with_new_cleanup()
        current["end_run_log"] = (
            ("end_run_log() {", "}"),
            "# Conclude.\nend_run_log() {\n  :\n}\n",
        )
        new, _ = runtime_refresh.refresh(
            function("cleanup"), "script.sh", current
        )
        self.assertLess(new.index("end_run_log() {"), new.index("cleanup() {"))
        again, _report = runtime_refresh.refresh(
            function("cleanup"), "script.sh", current
        )
        self.assertEqual(new, again)
        present = "end_run_log() {\n  :\n}\n\n" + function("cleanup")
        kept, _notes = runtime_refresh.refresh(present, "script.sh", current)
        self.assertEqual(kept.count("end_run_log() {"), 1)

    def test_refreshing_twice_changes_nothing_the_second_time(self):
        once, _ = runtime_refresh.refresh(
            function("cleanup"), "script.sh", current_with_new_cleanup()
        )
        self.assertEqual(
            runtime_refresh.refresh(
                once, "script.sh", current_with_new_cleanup()
            ),
            (once, []),
        )

    def test_several_functions_are_refreshed_in_one_pass(self):
        current = runtime_blocks.current_blocks()
        current["cleanup"] = (NEW_CLEANUP_LINES, NEW_CLEANUP_TEXT)
        current["die"] = (
            ("die() {", "exit 1", "}"),
            "# Stop.\ndie() {\n  exit 1\n}\n",
        )
        text = (
            function("die") + "\n" + function("cleanup") + "\n" + SIGNAL_STUBS
        )
        _new, refreshed = runtime_refresh.refresh(text, "script.sh", current)
        self.assertEqual(sorted(refreshed), ["cleanup", "die"])

    def test_an_exact_earlier_runtime_sh_becomes_the_current_file(self):
        """Check an exact earlier runtime sh becomes the current file.

        Check that a copy of runtime sh that is exactly an earlier
        version becomes the current file.
        """
        old_file = (
            "# script-kind: library\n" + "\n".join(OLD["runtime"]) + "\n"
        )
        current = runtime_blocks.current_blocks()
        current["runtime"] = (
            ("# changed",),
            "# script-kind: library\nreadonly NEW=1\n",
        )
        new, refreshed = runtime_refresh.refresh(
            old_file, "somewhere/runtime.sh", current
        )
        self.assertEqual(
            (new, refreshed),
            ("# script-kind: library\nreadonly NEW=1\n", ["runtime"]),
        )

    def test_a_file_with_another_name_is_never_treated_as_runtime_sh(self):
        old_file = "\n".join(OLD["runtime"]) + "\n"
        current = runtime_blocks.current_blocks()
        current["runtime"] = (("# changed",), "new\n")
        new, refreshed = runtime_refresh.refresh(old_file, "other.sh", current)
        # the file is not replaced; its functions are refreshed as in
        # any script
        self.assertNotIn("runtime", refreshed)
        self.assertNotEqual(new, "new\n")

    def test_the_history_holds_every_block_the_tool_can_refresh(self):
        for name in (*use_runtime.RUNTIME_FUNCTIONS, "runtime"):
            with self.subTest(block=name):
                if name not in (
                    "end_run_log",
                    "on_signal",
                    "trap_signals",
                ):  # these three are new in version 7
                    self.assertIn(name, OLD)
                self.assertTrue(
                    Path(
                        runtime_blocks.CANONICAL_DIRECTORY, name + ".sh"
                    ).is_file()
                )


class RefreshAddsTheSignalParts(unittest.TestCase):
    TRAPS = (
        "trap 'on_error "
        '"${LINENO}" "${BASH_COMMAND}"'
        "' ERR\ntrap "
        "cleanup EXIT\n"
    )

    def test_the_call_is_added_once_after_the_exit_trap_and_a_blank_line(self):
        """Check the call is added once after the exit trap and a blank.

        Check that the call is added after the exit trap after a blank
        line and only once.
        """
        text = "main() {\n  :\n}\n\n" + self.TRAPS + '\nmain "$@"\n'
        new, refreshed = runtime_refresh.refresh(text, "script.sh")
        self.assertEqual(refreshed, ["trap_signals call"])
        self.assertIn("trap cleanup EXIT\n\ntrap_signals\n\nmain", new)
        self.assertEqual(runtime_refresh.refresh(new, "script.sh"), (new, []))

    def test_no_call_is_added_to_a_file_without_the_exit_trap(self):
        text = "main() {\n  :\n}\n"
        self.assertEqual(
            runtime_refresh.refresh(text, "script.sh"), (text, [])
        )

    def test_a_script_with_cleanup_gets_the_two_functions_just_after_it(self):
        """Check a script with cleanup gets the two functions just.

        Check that a script that carries cleanup gets the two functions
        just after it.
        """
        text = (
            "# Done.\n"
            + "\n".join(use_runtime.canonical_lines("cleanup"))
            + "\n\nmain() {\n  :\n}\n"
        )
        new, refreshed = runtime_refresh.refresh(text, "script.sh")
        self.assertIn("signal functions", refreshed)
        self.assertLess(new.index("cleanup() {"), new.index("on_signal() {"))
        self.assertLess(
            new.index("on_signal() {"), new.index("trap_signals() {")
        )
        self.assertLess(new.index("trap_signals() {"), new.index("main() {"))
        self.assertEqual(runtime_refresh.refresh(new, "script.sh")[0], new)

    def test_a_script_that_imports_runtime_sh_gets_only_the_call(self):
        text = (
            'source "${SCRIPT_DIR}runtime.sh"\n\nmain() {\n  :\n}\n\n'
            + self.TRAPS
            + '\nmain "$@"\n'
        )
        new, refreshed = runtime_refresh.refresh(text, "script.sh")
        self.assertEqual(refreshed, ["trap_signals call"])
        self.assertNotIn("on_signal() {", new)


def findings_in(folder, names):
    """Check files of a folder with every rule.

    Args:
        folder: The folder.
        names: The names of the files.

    Returns:
        The rule and line of each finding.
    """
    sources = []
    for name in names:
        with open(str(Path(folder, name)), "rb") as handle:
            sources.append(SourceFile(name, handle.read()))
    verdict = Orchestrator(Catalogue.load(), all_rules(), Thresholds()).check(
        sources
    )
    found = []
    for checked in verdict.files:
        found.extend((item.rule, item.line) for item in checked.findings)
    return found


class AProjectOnVersion6UpgradesWithOneCommand(unittest.TestCase):
    """Upgrade a project on release 0.5.0 with one command.

    A project that imports runtime.sh as release 0.5.0 had it: the old
    library, the old call, no signal traps. One `--refresh` brings the
    library and the script to the current text, and both then pass every
    rule.
    """

    def _downgraded(self, name: str) -> str:
        with open(
            str(Path(runtime_blocks.ROOT, "testdata", "comfort", name)),
            encoding="utf-8",
        ) as handle:
            text = handle.read()
        text = text.replace('start_run_log "$@"', "start_run_log").replace(
            "\ntrap_signals\n\nmain", "\nmain"
        )
        self.assertNotIn("trap_signals", text)
        return text

    def test_the_library_and_a_script_are_brought_up_to_date_and_conform(self):
        with tempfile.TemporaryDirectory() as folder:
            files = {
                "runtime.sh": "# script-kind: library\n"
                + "\n".join(KNOWN["6"]["runtime"])
                + "\n",
                "rotate-logs.sh": self._downgraded("rotate-logs.sh"),
            }
            for name, text in files.items():
                Path(folder, name).write_text(text, encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                status = main_with(
                    [
                        "--refresh",
                        *[str(Path(folder, script)) for script in files],
                    ]
                )
            self.assertEqual(status, 0)
            self.assertIn("refreshed runtime", out.getvalue())
            self.assertIn(
                "refreshed start_run_log call, trap_signals call",
                out.getvalue(),
            )
            self.assertEqual(findings_in(folder, files), [])
            upgraded = read_text(folder, "rotate-logs.sh")
            # the same text the reference script has today
            self.assertEqual(
                upgraded,
                read_text(
                    runtime_blocks.ROOT,
                    "testdata",
                    "comfort",
                    "rotate-logs.sh",
                ),
            )

    def test_a_second_refresh_changes_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder, "rotate-logs.sh"))
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(self._downgraded("rotate-logs.sh"))
            with redirect_stdout(io.StringIO()):
                main_with(["--refresh", path])
            out = io.StringIO()
            with redirect_stdout(out):
                main_with(["--refresh", "--check", path])
            self.assertIn("not changed", out.getvalue())


class RefreshOnTheCommandLine(unittest.TestCase):
    def run_tool(self, *arguments):
        out = io.StringIO()
        with redirect_stdout(out):
            status = main_with(list(arguments))
        return status, out.getvalue()

    def test_check_changes_nothing_and_the_repository_is_current(self):
        """Check check changes nothing and the repository is current.

        Check that check reports and changes nothing and the repository
        is already current.
        """
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder, "script.sh"))
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("main() {\n  :\n}\n")
            status, out = self.run_tool("--refresh", "--check", path)
            self.assertEqual(status, 0)
            self.assertIn("not changed", out)
        reference = str(Path(runtime_blocks.ROOT, "testdata", "comfort"))
        files = [
            str(Path(reference, name))
            for name in sorted(os.listdir(reference))
            if name.endswith(".sh")
        ]
        status, out = self.run_tool("--refresh", "--check", *files)
        self.assertNotIn("would refresh", out)


class ConvertStillWorks(unittest.TestCase):
    def script(self) -> str:
        header = (
            "#!/usr/bin/env bash\n# script-kind: executable\n# Purpose: x.\n# "
            "Usage: x.sh\n"
            "# Requires: date mktemp rm\n# Exit codes: 0 success\n"
        )
        constants = (
            'readonly SCRIPT_NAME="${0##*/}"\nreadonly '
            "INTEGER_PATTERN='^[0-9]+$'\n"
            "declare RUN_LOG=''\ndeclare -a CLEANUP_PATHS=()\n\n"
        )
        functions = "\n".join(
            "# A comment.\n" + "\n".join(canonical_lines(name)) + "\n"
            for name in use_runtime.RUNTIME_FUNCTIONS
        )
        return header + "\n" + constants + functions + "\nmain() {\n  :\n}\n"

    def test_the_standards_blocks_and_state_are_removed_and_the_import_added(
        self,
    ):
        new, removed = use_runtime.convert(self.script())
        self.assertIsNotNone(new)
        for name in use_runtime.RUNTIME_FUNCTIONS:
            self.assertNotIn(f"{name}() {{", new)
        self.assertIn(
            "readonly "
            'SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"\n\nsource '
            '"${SCRIPT_DIR}runtime.sh"',
            new,
        )
        self.assertNotIn("declare RUN_LOG=", new)
        self.assertIn("# Requires: none", new)
        self.assertEqual(
            len(removed), len(use_runtime.RUNTIME_FUNCTIONS) + 3
        )  # the functions, and three declarations

    def test_the_import_comes_after_every_constant_not_in_the_middle_of_them(
        self,
    ):
        text = self.script().replace(
            'readonly SCRIPT_NAME="${0##*/}"\n',
            'readonly SCRIPT_NAME="${0##*/}"\nreadonly OTHER="x"\n',
        )
        new, _ = use_runtime.convert(text)
        self.assertLess(
            new.index("readonly OTHER"),
            new.index('source "${SCRIPT_DIR}runtime.sh"'),
        )
        self.assertLess(
            new.index("readonly SCRIPT_DIR"), new.index("readonly OTHER")
        )

    def test_the_commands_only_the_removed_functions_ran_leave_the_list(self):
        text = self.script().replace(
            "# Requires: date mktemp rm", "# Requires: date id mktemp mv rm"
        )
        new, _ = use_runtime.convert(text)
        self.assertIn("# Requires: none", new)

    def test_an_edited_function_is_kept_so_the_checker_can_report_it(self):
        text = self.script().replace("rm -rf", "rm -f")
        new, removed = use_runtime.convert(text)
        self.assertIn("end_run_log() {", new)
        self.assertNotIn("end_run_log", removed)

    def test_a_library_a_small_script_and_a_converted_script_are_not_converted(
        self,
    ):
        self.assertIsNone(use_runtime.convert("# script-kind: library\n")[0])
        converted, _ = use_runtime.convert(self.script())
        self.assertEqual(
            use_runtime.convert(converted)[1], "already imports runtime.sh"
        )
