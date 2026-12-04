# python-kind: test
"""Test that the canonical `log` block writes a UTC time.

The canonical `log` block writes a UTC time to the millisecond (decision
020).

The block is run for real, in Bash 5, and its output is read back. The
text of the block itself is held by tests/test_canonical.py and by the
CLI-009 and TIR-003 golden samples.
"""
import datetime
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

from bashcheck.canonical import BLOCKS
from tests.helpers import need, needs
from tests.helpers import BASH

STAMP = re.compile(
    r"""
        ^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)   # the date and time
        \.(\d{3})Z\   # the milliseconds
        INFO\ hello$
    """,
    re.VERBOSE,
)


@needs(BASH, "Bash 5.0 or later (on macOS: brew install bash)")
class TheLogLine(unittest.TestCase):
    def _log_line(self, block, **env):
        with tempfile.TemporaryDirectory() as folder:
            run_log = str(Path(folder, "run.log"))
            script = (
                f"RUN_LOG={run_log!r}\nSCRIPT_NAME=t\n{BLOCKS[block]}\nlog "
                "INFO hello\n"
            )
            result = subprocess.run(
                [BASH, "-c", script],
                capture_output=True,
                text=True,
                check=False,
                env=dict(os.environ, **env),
                timeout=600,
            )
            self.assertEqual((result.returncode, result.stderr), (0, ""))
            with open(run_log, encoding="utf-8") as handle:
                return handle.read().rstrip("\n")

    def _assert_now_in_utc_to_the_millisecond(self, line):
        match = STAMP.match(line)
        self.assertIsNotNone(match, line)
        logged = datetime.datetime.strptime(
            match.group(1), "%Y-%m-%dT%H:%M:%S"
        )
        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        self.assertLess(abs((now - logged).total_seconds()), 5)

    def test_the_full_form_has_milliseconds_and_is_utc(self):
        self._assert_now_in_utc_to_the_millisecond(self._log_line("log"))

    def test_the_small_form_is_the_same(self):
        self._assert_now_in_utc_to_the_millisecond(self._log_line("log.small"))

    def test_the_time_zone_of_the_machine_does_not_change_it(self):
        self._assert_now_in_utc_to_the_millisecond(
            self._log_line("log", TZ="Asia/Tokyo")
        )

    def test_a_locale_that_writes_a_decimal_comma_does_not_change_it(self):
        locales = subprocess.run(
            ["locale", "-a"],
            capture_output=True,
            text=True,
            check=False,
            timeout=600,
        ).stdout.split()
        comma = [
            name
            for name in locales
            if name.startswith("de_DE")
            and "utf" in name.lower().replace("-", "")
        ]
        need(
            comma,
            "a locale with a decimal comma (de_DE.UTF-8; the CI "
            "workflow generates it on Ubuntu)",
        )
        self._assert_now_in_utc_to_the_millisecond(
            self._log_line("log", LC_ALL=comma[0])
        )
