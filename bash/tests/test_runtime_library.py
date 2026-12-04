# python-kind: test
"""Test that importing runtime.sh behaves like carrying its text.

A script that imports runtime.sh behaves like one that carries the same
functions (decision 023, design 3.12).

The same small script is run twice: once importing runtime.sh, and once
with the text of runtime.sh pasted where the import was. The comparison
is of what a person or a log reader sees: the exit status, standard
error, standard output, the run log and what is left on disk. Times,
line numbers and temporary names are replaced, because they change on
every run. Bash 5.0 or later is needed to run the scripts; the checker's
own verdicts are tested elsewhere.
"""
from __future__ import annotations
import os
from pathlib import Path
import re
import subprocess
import tempfile
from typing import NamedTuple
import unittest

from tests.helpers import needs, TESTDATA
from tests.helpers import BASH

SCRIPT = """#!/usr/bin/env bash
# script-kind: executable
# Purpose: Show what runtime.sh does.
# Usage: shape.sh [-h | --help] MODE
# Requires: cat mkdir
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

shopt -s inherit_errexit

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"

# Print how to run this script.
usage() {
  cat <<'USAGE'
Usage: shape.sh [-h | --help] MODE
USAGE
}

# Fail inside a function.
break_down() {
  log INFO 'about to fail'
  false
}

# Script entry point.
main() {
  local tmp
  local seen

  start_run_log "$@"

  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      --)
        shift
        break
        ;;
      -*)
        die 2 "unknown option: ${1} (try --help)"
        ;;
      *)
        break
        ;;
    esac
  done

  require_commands cat mkdir ${EXTRA_TOOL:-}
  case "${1:-}" in
    normal)
      tmp="$(mktemp -d "${RUN_LOG_DIR}/work.XXXXXX")"
      CLEANUP_PATHS+=("${tmp}")
      mkdir "${tmp}/inside"
      log INFO 'worked'
      printf 'work in %s\\n' "${tmp}"
      ;;
    die)
      die 2 'stop here'
      ;;
    substitution)
      seen="$(die 3 'inside a substitution')"
      printf '%s\\n' "${seen}"
      ;;
    fail)
      break_down
      ;;
    stuck)
      tmp="$(mktemp -d "${RUN_LOG_DIR}/stuck.XXXXXX")"
      mkdir "${tmp}/inner"
      CLEANUP_PATHS+=("${tmp}/inner")
      chmod 555 "${tmp}"
      log INFO 'a path that cannot be removed'
      ;;
    *)
      die 2 "unknown mode: ${1:-}"
      ;;
  esac
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

main "$@"
"""

TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z")


def runtime_text() -> str:
    """Read the text of runtime.sh.

    Returns:
        The text.
    """
    with open(
        str(Path(TESTDATA, "comfort", "runtime.sh")), encoding="utf-8"
    ) as handle:
        return handle.read()


def pasted(script: str) -> str:
    """Paste the text of runtime.sh where the import was.

    The script with the text of runtime.sh where the import was: the
    functions are in the file itself.

    Args:
        script: The script.

    Returns:
        The new script.
    """
    return script.replace(
        'source "${SCRIPT_DIR}runtime.sh"', runtime_text(), 1
    )


def _clean(text: str, logs: str) -> str:
    text = TIME.sub("TIME", text).replace(logs, "LOGS")
    text = re.sub(r"at line \d+", "at line N", text)
    text = re.sub(r"after \d+ seconds", "after N seconds", text)
    text = re.sub(r"\d{8}T\d{6}Z-\d+\.log", "STAMP-PID.log", text)
    text = re.sub(r"\(process \d+\)", "(process N)", text)
    text = re.sub(r"/(imported|pasted)/", "/VARIANT/", text)
    text = re.sub(r"log: \S+", "log: PATH", text)
    text = re.sub(r"work\.\w{6}", "work.NAME", text)
    return text


class Run(NamedTuple):
    """What one run of a script shows."""

    status: int
    err: str
    out: str
    records: list[tuple[str, str]]
    directories: list[str]


class Started(NamedTuple):
    """One run of the imported script and its log."""

    done: subprocess.CompletedProcess
    logs: str
    path: str
    lines: list[str]


@needs(BASH, "Bash 5.0 or later (on macOS: brew install bash)")
class RuntimeLibraryBehaviour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.imported = cls.write("imported", SCRIPT, with_runtime=True)
        cls.pasted = cls.write("pasted", pasted(SCRIPT), with_runtime=False)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    @classmethod
    def write(cls, name: str, text: str, with_runtime: bool) -> str:
        folder = str(Path(cls.folder.name, name))
        os.makedirs(folder)
        path = str(Path(folder, "shape.sh"))
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.chmod(path, 0o755)
        if with_runtime:
            with open(
                str(Path(folder, "runtime.sh")), "w", encoding="utf-8"
            ) as handle:
                handle.write(runtime_text())
        return path

    def run_script(self, path, *arguments, environment=None):
        logs = tempfile.mkdtemp(dir=self.folder.name)
        env = {"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs, "TMPDIR": logs}
        env.update(environment or {})
        done = subprocess.run(
            [BASH, path, *arguments],
            capture_output=True,
            text=True,
            env=env,
            check=False,
            timeout=600,
        )
        left = sorted(os.listdir(logs))
        records = []
        for name in left:
            full = str(Path(logs, name))
            if Path(full).is_file():
                with open(full, encoding="utf-8") as handle:
                    records.append(
                        (
                            name.rsplit(".", 1)[0].rsplit("-", 2)[0],
                            _clean(handle.read(), logs),
                        )
                    )
        directories = [entry for entry in left if Path(logs, entry).is_dir()]
        return Run(
            done.returncode,
            _clean(done.stderr, logs),
            _clean(done.stdout, logs),
            records,
            directories,
        )

    def _same(self, *arguments, environment=None):
        one = self.run_script(
            self.imported, *arguments, environment=environment
        )
        two = self.run_script(self.pasted, *arguments, environment=environment)
        self.assertEqual(one, two)
        return one

    def test_a_normal_run_leaves_the_same_log_and_removes_its_temp_folder(
        self,
    ):
        """Check a normal run leaves the same log and removes its temp.

        Check that a normal run leaves the same log and removes its
        temporary directory.
        """
        status, _, out, records, directories = self._same("normal")
        self.assertEqual(status, 0)
        self.assertIn("work in LOGS/work.NAME", out)
        self.assertEqual(
            directories, []
        )  # the directory made with mktemp -d was removed by cleanup
        self.assertEqual(len(records), 1)
        self.assertIn("INFO started shape.sh", records[0][1])
        self.assertIn("INFO finished with status 0", records[0][1])

    def start_one(self, *arguments, cwd=None):
        """Run the imported script once in a fresh log folder.

        Run the imported script once in a fresh log folder: (completed
        process, folder, the log's path, its lines).

        Args:
            *arguments: The arguments of the script.
            cwd: The folder to run in.

        Returns:
            The completed process, folder, log path and its lines.
        """
        logs = tempfile.mkdtemp(dir=self.folder.name)
        done = subprocess.run(
            [BASH, self.imported, *arguments],
            capture_output=True,
            text=True,
            check=False,
            cwd=cwd,
            env={"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs},
            timeout=600,
        )
        names = [
            name for name in os.listdir(logs) if Path(logs, name).is_file()
        ]
        path = str(Path(logs, names[0])) if names else None
        with open(path, encoding="utf-8") as handle:
            return Started(
                done, logs, path, handle.read().rstrip("\n").split("\n")
            )

    def test_the_log_has_its_documented_name_and_nothing_else_is_left(self):
        """Check the log has its documented name and nothing else is.

        Check that the log is named script time process dot log and
        nothing else is left.
        """
        _done, logs, path, lines = self.start_one("normal")
        name = Path(path).name
        match = re.fullmatch(r"shape\.sh-\d{8}T\d{6}Z-(\d+)\.log", name)
        self.assertIsNotNone(match, name)
        self.assertIn(f"(process {match.group(1)})", lines[0])
        self.assertEqual(
            [entry for entry in os.listdir(logs) if entry != name], []
        )  # no ".XXXXXX" file, no work directory

    def test_the_log_is_private_to_the_user(self):
        _, _other, path, _extra = self.start_one("normal")
        self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)

    def test_two_runs_make_two_logs(self):
        logs = tempfile.mkdtemp(dir=self.folder.name)
        env = {"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs}
        for _ in range(2):
            subprocess.run(
                [BASH, self.imported, "normal"],
                capture_output=True,
                text=True,
                check=False,
                env=env,
                timeout=600,
            )
        self.assertEqual(
            len(
                [entry for entry in os.listdir(logs) if entry.endswith(".log")]
            ),
            2,
        )

    def test_the_first_lines_say_which_execution_it_is(self):
        where = tempfile.mkdtemp(dir=self.folder.name)
        user = subprocess.run(
            ["id", "-un"],
            capture_output=True,
            text=True,
            check=False,
            timeout=600,
        ).stdout.strip()
        host = subprocess.run(
            [BASH, "-c", 'printf %s "$HOSTNAME"'],
            capture_output=True,
            text=True,
            check=False,
            timeout=600,
        ).stdout
        here = str(
            Path(where).resolve()
        )  # a process started in a folder reports its physical path
        _, _other, _extra, lines = self.start_one("normal", cwd=where)
        self.assertTrue(
            lines[0].endswith(
                "INFO started shape.sh (process "
                + re.search(r"\(process (\d+)\)", lines[0]).group(1)
                + ")"
            )
        )
        self.assertTrue(
            lines[1].endswith(f"INFO user {user} on host {host}"), lines[1]
        )
        self.assertTrue(
            lines[2].endswith(
                f"INFO directory {here}, script {self.imported}"
            ),
            lines[2],
        )
        self.assertTrue(
            lines[3].endswith("INFO options none (1 other arguments)"),
            lines[3],
        )  # the mode, "normal"

    def test_options_are_recorded_by_name_and_no_value_is_ever_written(self):
        done, _logs, _path, lines = self.start_one(
            "--keep-days",
            "5",
            "--token=SECRET1",
            "-pSECRET2",
            "--token",
            "SECRET3",
            "--",
            "positional",
        )
        self.assertTrue(
            lines[3].endswith(
                "INFO options --keep-days --token -p --token -- "
                "(3 other arguments)"
            ),
            lines[3],
        )
        everything = "\n".join(lines) + done.stdout + done.stderr
        for secret in ("SECRET1", "SECRET2", "SECRET3", "positional"):
            self.assertNotIn(secret, everything)

    def test_the_log_ends_with_the_finish_line_and_stderr_names_the_log(self):
        """Check the log ends with the finish line and stderr names the.

        Check that the log ends with the finish line and stderr says
        where the log is.
        """
        for mode, status in (("normal", 0), ("die", 2), ("fail", 1)):
            with self.subTest(mode=mode):
                code, err, _, records, _other = self._same(mode)
                self.assertEqual(code, status)
                last = records[0][1].rstrip("\n").split("\n")[-1]
                self.assertTrue(
                    last.endswith(
                        f"INFO finished with status {status} after N seconds"
                    ),
                    last,
                )
                self.assertEqual(err.rstrip("\n").split("\n")[-1], "log: PATH")

    def test_the_path_line_names_the_real_file(self):
        logs = tempfile.mkdtemp(dir=self.folder.name)
        done = subprocess.run(
            [BASH, self.imported, "normal"],
            capture_output=True,
            text=True,
            check=False,
            env={"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs},
            timeout=600,
        )
        named = done.stderr.rstrip("\n").split("\n")[-1]
        self.assertTrue(named.startswith("log: "))
        self.assertTrue(Path(named[len("log: ") :]).is_file())
        self.assertEqual(str(Path(named[len("log: ") :]).parent), logs)

    def _assert_warned_and_ended(self, done, logs):
        """Check the warning and the end of the log.

        Args:
            done: The finished run.
            logs: The folder of the log.
        """
        self.assertEqual(done.returncode, 0)
        self.assertIn(
            "WARN some temporary paths could not be removed", done.stderr
        )
        log = [
            entry
            for entry in os.listdir(logs)
            if entry.startswith("shape.sh-")
        ][0]
        with open(str(Path(logs, log)), encoding="utf-8") as handle:
            lines = handle.read().rstrip("\n").split("\n")
        self.assertIn(
            "WARN some temporary paths could not be removed", lines[-2]
        )
        self.assertIn("INFO finished with status 0", lines[-1])

    @unittest.skipIf(
        hasattr(os, "geteuid") and os.geteuid() == 0,
        "root can remove a path in a read-only folder",
    )
    def test_a_path_that_cannot_be_removed_is_a_warning_and_the_log_still_ends(
        self,
    ):
        logs = tempfile.mkdtemp(dir=self.folder.name)
        done = subprocess.run(
            [BASH, self.imported, "stuck"],
            capture_output=True,
            text=True,
            check=False,
            env={"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs},
            timeout=600,
        )
        try:
            self._assert_warned_and_ended(done, logs)
        finally:
            for root, folders, _ in os.walk(logs):
                for folder in folders:
                    os.chmod(str(Path(root, folder)), 0o755)

    def test_with_no_log_the_temporary_paths_are_removed_without_writes(self):
        """Check with no log the temporary paths are removed without.

        Check that with no log started the temporary paths are still
        removed and nothing is written.
        """
        folder = str(Path(self.folder.name, "early"))
        os.makedirs(folder)
        shutil_copy = str(Path(folder, "runtime.sh"))
        with open(shutil_copy, "w", encoding="utf-8") as handle:
            handle.write(runtime_text())
        script = str(Path(folder, "early.sh"))
        with open(script, "w", encoding="utf-8") as handle:
            handle.write(
                "#!/usr/bin/env bash\nset -Eeuo pipefail\n"
                'readonly SCRIPT_NAME="${0##*/}"\n'
                'readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"\n'
                'source "${SCRIPT_DIR}runtime.sh"\n'
                "trap cleanup EXIT\n"
                'made="$(mktemp -d "${RUN_LOG_DIR}/early.XXXXXX")"\n'
                'CLEANUP_PATHS+=("${made}")\nprintf "%s\\n" "${made}"\n'
                "exit 3\n"
            )
        logs = tempfile.mkdtemp(dir=self.folder.name)
        done = subprocess.run(
            [BASH, script],
            capture_output=True,
            text=True,
            check=False,
            env={"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs},
            timeout=600,
        )
        self.assertEqual(done.returncode, 3)
        self.assertFalse(Path(done.stdout.strip()).exists())
        self.assertEqual(os.listdir(logs), [])
        self.assertNotIn("log:", done.stderr)

    def test_die_gives_the_same_status_message_and_log(self):
        status, err, _, records, _other = self._same("die")
        self.assertEqual(status, 2)
        self.assertIn("ERROR stop here", err)
        self.assertIn("ERROR stop here", records[0][1])

    def test_die_in_a_command_substitution(self):
        status, err, _, _other, _extra = self._same("substitution")
        self.assertNotEqual(status, 0)
        self.assertIn("inside a substitution", err)

    def test_a_failing_command_in_a_function_is_traced_with_its_function(self):
        status, err, _, records, _other = self._same("fail")
        self.assertEqual(status, 1)
        self.assertIn("in break_down: false", err)
        self.assertIn("finished with status 1", records[0][1])

    def test_help_works_even_when_a_tool_the_script_needs_is_missing(self):
        status, _, out, records, _other = self._same(
            "--help", environment={"EXTRA_TOOL": "no-such-tool-for-the-test"}
        )
        self.assertEqual(status, 0)
        self.assertIn("Usage: shape.sh", out)
        self.assertEqual(len(records), 1)  # a run log is made even for --help
        status, err, _out, _records, _logs = self._same(
            "normal", environment={"EXTRA_TOOL": "no-such-tool-for-the-test"}
        )
        self.assertEqual(status, 1)
        self.assertIn(
            "missing required command: no-such-tool-for-the-test", err
        )

    def test_a_usage_error_still_works_when_a_tool_is_missing(self):
        status, err, _, _other, _extra = self._same(
            "--bogus", environment={"EXTRA_TOOL": "no-such-tool-for-the-test"}
        )
        self.assertEqual(status, 2)
        self.assertIn("unknown option: --bogus", err)

    def test_a_missing_library_stops_at_the_import_with_status_1(self):
        os.remove(str(Path(str(Path(self.imported).parent), "runtime.sh")))
        try:
            status, err, _, records, _other = self.run_script(
                self.imported, "normal"
            )
        finally:
            with open(
                str(Path(str(Path(self.imported).parent), "runtime.sh")),
                "w",
                encoding="utf-8",
            ) as handle:
                handle.write(runtime_text())
        self.assertEqual(status, 1)
        self.assertIn("No such file or directory", err)
        self.assertEqual(
            records, []
        )  # no log exists yet: the gap decision 023 lists

    def test_through_a_soft_link_the_library_is_sought_beside_the_link(self):
        """Check through a soft link the library is sought beside the.

        Check that started through a soft link the library is looked for
        beside the link.
        """
        links = str(Path(self.folder.name, "links"))
        os.makedirs(links, exist_ok=True)
        link = str(Path(links, "shape.sh"))
        if Path(link).is_symlink() or Path(link).exists():
            os.remove(link)
        os.symlink(self.imported, link)
        without = self.run_script(link, "normal")
        self.assertEqual(without[0], 1)
        self.assertIn("No such file or directory", without[1])
        library_link = str(Path(links, "runtime.sh"))
        os.symlink(
            str(Path(str(Path(self.imported).parent), "runtime.sh")),
            library_link,
        )
        try:
            self.assertEqual(self.run_script(link, "normal")[0], 0)
        finally:
            os.remove(library_link)
            os.remove(link)
