"""A script that imports runtime.sh behaves like one that carries the same functions (decision 023, design 3.12).

The same small script is run twice: once importing runtime.sh, and once with the text of runtime.sh pasted where the
import was. The comparison is of what a person or a log reader sees: the exit status, standard error, standard output,
the run log and what is left on disk. Times, line numbers and temporary names are replaced, because they change on
every run. Bash 5.0 or later is needed to run the scripts; the checker's own verdicts are tested elsewhere.
"""
import os
import re
import subprocess
import tempfile
import unittest

from tests.helpers import TESTDATA
from tests.test_release_script import BASH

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

  start_run_log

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
    with open(os.path.join(TESTDATA, "comfort", "runtime.sh"), encoding="utf-8") as f:
        return f.read()


def pasted(script: str) -> str:
    """The script with the text of runtime.sh where the import was: the functions are in the file itself."""
    return script.replace('source "${SCRIPT_DIR}runtime.sh"', runtime_text(), 1)


@unittest.skipIf(BASH is None, "no Bash 5.0 or later on this machine (on macOS: brew install bash)")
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
        folder = os.path.join(cls.folder.name, name)
        os.makedirs(folder)
        path = os.path.join(folder, "shape.sh")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(path, 0o755)
        if with_runtime:
            with open(os.path.join(folder, "runtime.sh"), "w", encoding="utf-8") as f:
                f.write(runtime_text())
        return path

    def run_script(self, path, *arguments, environment=None):
        logs = tempfile.mkdtemp(dir=self.folder.name)
        env = {"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs, "TMPDIR": logs}
        env.update(environment or {})
        done = subprocess.run([BASH, path, *arguments], capture_output=True, text=True, env=env, check=False)
        left = sorted(os.listdir(logs))
        records = []
        for name in left:
            full = os.path.join(logs, name)
            if os.path.isfile(full):
                with open(full, encoding="utf-8") as f:
                    records.append((name.rsplit(".", 1)[0].rsplit("-", 2)[0], self.clean(f.read(), logs)))
        directories = [n for n in left if os.path.isdir(os.path.join(logs, n))]
        return (done.returncode, self.clean(done.stderr, logs), self.clean(done.stdout, logs), records, directories)

    @staticmethod
    def clean(text: str, logs: str) -> str:
        text = TIME.sub("TIME", text).replace(logs, "LOGS")
        text = re.sub(r"at line \d+", "at line N", text)
        text = re.sub(r"after \d+ seconds", "after N seconds", text)
        text = re.sub(r"log: \S+", "log: PATH", text)
        text = re.sub(r"work\.\w{6}", "work.NAME", text)
        return text

    def same(self, *arguments, environment=None):
        one = self.run_script(self.imported, *arguments, environment=environment)
        two = self.run_script(self.pasted, *arguments, environment=environment)
        self.assertEqual(one, two)
        return one

    def test_a_normal_run_leaves_the_same_log_and_removes_its_temporary_directory(self):
        status, _, out, records, directories = self.same("normal")
        self.assertEqual(status, 0)
        self.assertIn("work in LOGS/work.NAME", out)
        self.assertEqual(directories, [])  # the directory made with mktemp -d was removed by cleanup
        self.assertEqual(len(records), 1)
        self.assertIn("INFO started shape.sh", records[0][1])
        self.assertIn("INFO finished with status 0", records[0][1])

    def test_the_log_ends_with_the_finish_line_and_stderr_says_where_the_log_is(self):
        for mode, status in (("normal", 0), ("die", 2), ("fail", 1)):
            with self.subTest(mode=mode):
                code, err, _, records, _ = self.same(mode)
                self.assertEqual(code, status)
                last = records[0][1].rstrip("\n").split("\n")[-1]
                self.assertTrue(last.endswith(f"INFO finished with status {status} after N seconds"), last)
                self.assertEqual(err.rstrip("\n").split("\n")[-1], "log: PATH")

    def test_the_path_line_names_the_real_file(self):
        logs = tempfile.mkdtemp(dir=self.folder.name)
        done = subprocess.run([BASH, self.imported, "normal"], capture_output=True, text=True, check=False,
                              env={"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs})
        named = done.stderr.rstrip("\n").split("\n")[-1]
        self.assertTrue(named.startswith("log: "))
        self.assertTrue(os.path.isfile(named[len("log: "):]))
        self.assertEqual(os.path.dirname(named[len("log: "):]), logs)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can remove a path in a read-only folder")
    def test_a_path_that_cannot_be_removed_is_a_warning_and_the_log_still_ends(self):
        logs = tempfile.mkdtemp(dir=self.folder.name)
        done = subprocess.run([BASH, self.imported, "stuck"], capture_output=True, text=True, check=False,
                              env={"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs})
        try:
            self.assertEqual(done.returncode, 0)
            self.assertIn("WARN some temporary paths could not be removed", done.stderr)
            log = [n for n in os.listdir(logs) if n.startswith("shape.sh-")][0]
            with open(os.path.join(logs, log), encoding="utf-8") as f:
                lines = f.read().rstrip("\n").split("\n")
            self.assertIn("WARN some temporary paths could not be removed", lines[-2])
            self.assertIn("INFO finished with status 0", lines[-1])
        finally:
            for root, folders, _ in os.walk(logs):
                for folder in folders:
                    os.chmod(os.path.join(root, folder), 0o755)

    def test_with_no_log_started_the_temporary_paths_are_still_removed_and_nothing_is_written(self):
        folder = os.path.join(self.folder.name, "early")
        os.makedirs(folder)
        shutil_copy = os.path.join(folder, "runtime.sh")
        with open(shutil_copy, "w", encoding="utf-8") as f:
            f.write(runtime_text())
        script = os.path.join(folder, "early.sh")
        with open(script, "w", encoding="utf-8") as f:
            f.write('#!/usr/bin/env bash\nset -Eeuo pipefail\nreadonly SCRIPT_NAME="${0##*/}"\n'
                    'readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"\nsource "${SCRIPT_DIR}runtime.sh"\n'
                    'trap cleanup EXIT\nmade="$(mktemp -d "${RUN_LOG_DIR}/early.XXXXXX")"\n'
                    'CLEANUP_PATHS+=("${made}")\nprintf "%s\\n" "${made}"\nexit 3\n')
        logs = tempfile.mkdtemp(dir=self.folder.name)
        done = subprocess.run([BASH, script], capture_output=True, text=True, check=False,
                              env={"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs})
        self.assertEqual(done.returncode, 3)
        self.assertFalse(os.path.exists(done.stdout.strip()))
        self.assertEqual(os.listdir(logs), [])
        self.assertNotIn("log:", done.stderr)

    def test_die_gives_the_same_status_message_and_log(self):
        status, err, _, records, _ = self.same("die")
        self.assertEqual(status, 2)
        self.assertIn("ERROR stop here", err)
        self.assertIn("ERROR stop here", records[0][1])

    def test_die_in_a_command_substitution(self):
        status, err, _, _, _ = self.same("substitution")
        self.assertNotEqual(status, 0)
        self.assertIn("inside a substitution", err)

    def test_a_failing_command_in_a_function_is_traced_with_its_function(self):
        status, err, _, records, _ = self.same("fail")
        self.assertEqual(status, 1)
        self.assertIn("in break_down: false", err)
        self.assertIn("finished with status 1", records[0][1])

    def test_help_works_even_when_a_tool_the_script_needs_is_missing(self):
        status, _, out, records, _ = self.same("--help", environment={"EXTRA_TOOL": "no-such-tool-for-the-test"})
        self.assertEqual(status, 0)
        self.assertIn("Usage: shape.sh", out)
        self.assertEqual(len(records), 1)  # a run log is made even for --help
        status, err, _, _, _ = self.same("normal", environment={"EXTRA_TOOL": "no-such-tool-for-the-test"})
        self.assertEqual(status, 1)
        self.assertIn("missing required command: no-such-tool-for-the-test", err)

    def test_a_usage_error_still_works_when_a_tool_is_missing(self):
        status, err, _, _, _ = self.same("--bogus", environment={"EXTRA_TOOL": "no-such-tool-for-the-test"})
        self.assertEqual(status, 2)
        self.assertIn("unknown option: --bogus", err)

    def test_a_missing_library_stops_at_the_import_with_status_1(self):
        os.remove(os.path.join(os.path.dirname(self.imported), "runtime.sh"))
        try:
            status, err, _, records, _ = self.run_script(self.imported, "normal")
        finally:
            with open(os.path.join(os.path.dirname(self.imported), "runtime.sh"), "w", encoding="utf-8") as f:
                f.write(runtime_text())
        self.assertEqual(status, 1)
        self.assertIn("No such file or directory", err)
        self.assertEqual(records, [])  # no log exists yet: the gap decision 023 lists

    def test_started_through_a_soft_link_the_library_is_looked_for_beside_the_link(self):
        links = os.path.join(self.folder.name, "links")
        os.makedirs(links, exist_ok=True)
        link = os.path.join(links, "shape.sh")
        if os.path.lexists(link):
            os.remove(link)
        os.symlink(self.imported, link)
        without = self.run_script(link, "normal")
        self.assertEqual(without[0], 1)
        self.assertIn("No such file or directory", without[1])
        library_link = os.path.join(links, "runtime.sh")
        os.symlink(os.path.join(os.path.dirname(self.imported), "runtime.sh"), library_link)
        try:
            self.assertEqual(self.run_script(link, "normal")[0], 0)
        finally:
            os.remove(library_link)
            os.remove(link)


if __name__ == "__main__":
    unittest.main()
