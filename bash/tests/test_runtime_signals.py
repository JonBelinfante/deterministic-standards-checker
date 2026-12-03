# python-kind: test
"""Test that a signal ends the run log of a script neatly.

A script that imports runtime.sh ends its log neatly when a signal ends
the run (decision 024, OBS-008).

A real script is started, a real signal is sent to it from here, and the
log, the exit status and what is left on disk are read. SIGINT is reset
to its default in the child before it starts, so the result does not
depend on how the tests were launched (a background job of a shell,
`nohup` and some runners start their children with SIGINT ignored, which
Bash cannot trap). The tests need Bash 5.0 or later; the checker's own
verdicts are tested elsewhere.
"""
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import time
import unittest

from tests.helpers import needs
from tests.helpers import BASH
from tests.test_runtime_library import runtime_text

SCRIPT = """#!/usr/bin/env bash
set -Eeuo pipefail
shopt -s inherit_errexit

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"

# Script entry point.
main() {
  local tmp

  start_run_log "$@"
  tmp="$(mktemp -d "${RUN_LOG_DIR}/work.XXXXXX")"
  CLEANUP_PATHS+=("${tmp}")
  printf 'ready %s\\n' "${tmp}"
  case "${1:-}" in
    spin)
      while true; do
        sleep 0.1
      done
      ;;
    long)
      sleep 3
      ;;
    *)
      log INFO 'done'
      ;;
  esac
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
"""


def default_interrupt():
    """Set SIGINT to its default before the script starts.

    Start the script with SIGINT at its default. A process started from
    a background job (`cmd &`), from `nohup` or by some test runners
    inherits SIGINT as ignored, and Bash cannot trap a signal that was
    ignored when it started, so the test would depend on how it was
    launched.
    """
    signal.signal(signal.SIGINT, signal.SIG_DFL)


@needs(BASH, "Bash 5.0 or later (on macOS: brew install bash)")
class ASignalEndsTheLogNeatly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.script = str(Path(cls.folder.name, "signalled.sh"))
        with open(cls.script, "w", encoding="utf-8") as handle:
            handle.write(SCRIPT)
        with open(
            str(Path(cls.folder.name, "runtime.sh")), "w", encoding="utf-8"
        ) as handle:
            handle.write(runtime_text())

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def start(self, mode):
        """Start the script and wait until it says it is ready.

        Start the script and wait until it says it is ready: (process,
        log folder, the work folder it made).

        Args:
            mode: The mode given to the script.

        Returns:
            The process, log folder and work folder.
        """
        logs = tempfile.mkdtemp(dir=self.folder.name)
        process = subprocess.Popen(
            [BASH, self.script, mode],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env={"PATH": os.environ["PATH"], "RUN_LOG_DIR": logs},
            start_new_session=True,
            preexec_fn=default_interrupt,
        )
        self.addCleanup(self.stop, process)
        line = process.stdout.readline()
        self.assertTrue(line.startswith("ready "), line)
        return process, logs, line.split(" ", 1)[1].strip()

    @staticmethod
    def stop(process):
        try:
            os.killpg(
                process.pid, signal.SIGKILL
            )  # nothing the script started is left running
        except ProcessLookupError:
            pass
        process.wait()
        process.stdout.close()
        process.stderr.close()

    @staticmethod
    def log_lines(logs):
        names = [entry for entry in os.listdir(logs) if entry.endswith(".log")]
        with open(str(Path(logs, names[0])), encoding="utf-8") as handle:
            return handle.read().rstrip("\n").split("\n")

    def test_each_signal_is_logged_and_the_status_is_the_true_one(self):
        for sent, name, status in (
            (signal.SIGTERM, "SIGTERM", 143),
            (signal.SIGINT, "SIGINT", 130),
            (signal.SIGHUP, "SIGHUP", 129),
        ):
            with self.subTest(signal=name):
                process, logs, work = self.start("spin")
                os.kill(
                    process.pid, sent
                )  # the script alone, as `kill PID` does
                _, err = process.communicate(timeout=20)
                self.assertEqual(process.returncode, status)
                lines = self.log_lines(logs)
                self.assertTrue(
                    lines[-2].endswith(f"ERROR interrupted by {name}"),
                    lines[-2],
                )
                self.assertRegex(
                    lines[-1],
                    rf"INFO finished with status {status} after \d+ seconds$",
                )
                self.assertRegex(
                    err.rstrip("\n").split("\n")[-1], r"^log: .*\.log$"
                )
                self.assertFalse(
                    os.path.exists(work),
                    "the work folder of the run was left behind",
                )

    def test_the_log_before_the_signal_is_kept_and_complete(self):
        process, logs, _ = self.start("spin")
        os.kill(process.pid, signal.SIGTERM)
        process.communicate(timeout=20)
        lines = self.log_lines(logs)
        self.assertTrue(
            lines[0].endswith(
                "INFO started signalled.sh (process " + str(process.pid) + ")"
            ),
            lines[0],
        )
        self.assertEqual(
            sum(1 for line in lines if "finished with status" in line), 1
        )

    def test_a_script_sent_a_signal_while_a_command_runs_ends_when_that_command_ends(
        self,
    ):
        """Show the limit the standard states for traps.

        The limit the standard states: Bash runs a trap when the
        foreground command ends (here `sleep 3`).
        """
        process, logs, work = self.start("long")
        started = time.monotonic()
        os.kill(process.pid, signal.SIGTERM)
        time.sleep(1)
        self.assertIsNone(
            process.poll(),
            "the script ended before its foreground command did",
        )
        process.communicate(timeout=20)
        self.assertGreater(time.monotonic() - started, 1.5)
        self.assertEqual(process.returncode, 143)
        self.assertTrue(
            self.log_lines(logs)[-2].endswith("ERROR interrupted by SIGTERM")
        )
        self.assertFalse(os.path.exists(work))

    def test_sigkill_cannot_be_handled_so_the_log_has_no_finish_line(self):
        process, logs, work = self.start("spin")
        os.kill(process.pid, signal.SIGKILL)
        process.communicate(timeout=20)
        self.assertEqual(process.returncode, -signal.SIGKILL)
        lines = self.log_lines(logs)
        self.assertFalse(
            any("finished with status" in line for line in lines), lines
        )
        self.assertTrue(
            os.path.exists(work), "nothing could run to remove the work folder"
        )
        shutil.rmtree(work)

    def test_a_normal_run_is_unchanged_by_the_signal_traps(self):
        process, logs, work = self.start("done")
        _, err = process.communicate(timeout=20)
        self.assertEqual(process.returncode, 0)
        lines = self.log_lines(logs)
        self.assertRegex(
            lines[-1], r"INFO finished with status 0 after \d+ seconds$"
        )
        self.assertFalse(any("interrupted" in line for line in lines))
        self.assertTrue(re.search(r"^log: ", err, re.M))
        self.assertFalse(os.path.exists(work))
