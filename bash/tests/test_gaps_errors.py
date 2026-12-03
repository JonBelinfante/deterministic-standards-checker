# python-kind: test
"""Test the error paths of the checker.

The error paths of the checker: a trap action that does not parse, a
catalogue read from a file, a configuration that is not UTF-8, a time
limit raised inside a rule, and a trail file that cannot be written.

Each of these is a real way the checker can meet bad input or a failing
file. Each test checks what the user sees: a finding, an exit status or
an error, never a traceback.
"""
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from bashcheck import cli
from bashcheck.calls import trap_actions
from bashcheck.catalogue import Catalogue
from bashcheck.config import ConfigError, Thresholds
from bashcheck.deadline import Deadline, TimeLimitExceeded
from bashcheck.orchestrator import Orchestrator
from bashcheck.outline import parse
from bashcheck.rules.base import Rule
from bashcheck.orchestrator import InternalError
from bashcheck.sources import SourceFile, write_file
from tests.helpers import TESTDATA


class TheTrapActions(unittest.TestCase):
    def test_a_trap_whose_action_does_not_parse_names_no_commands(self):
        self.assertEqual(trap_actions(parse("trap 'if' EXIT\n")), [])

    def test_a_trap_whose_action_is_a_command_names_it(self):
        [(node, names)] = trap_actions(parse("trap 'cleanup' EXIT\n"))
        self.assertEqual(names, ["cleanup"])


class TheCatalogueFromAPath(unittest.TestCase):
    def test_a_catalogue_read_from_a_file_has_the_packed_rules(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "rules.json"
            shutil.copy(
                str(
                    Path(
                        os.path.dirname(TESTDATA),
                        "bashcheck",
                        "data",
                        "rules.json",
                    )
                ),
                copy,
            )
            self.assertEqual(
                Catalogue.load(copy).rule("BSH-BAN-001").text,
                Catalogue.load().rule("BSH-BAN-001").text,
            )


class TheConfigurationEncoding(unittest.TestCase):
    def test_a_configuration_that_is_not_utf_8_is_a_configuration_error(self):
        with self.assertRaises(ConfigError) as caught:
            cli._read_config(
                "bad.conf", lambda path: b"\xff\xfe max_small_lines=1\n"
            )
        self.assertIn("not valid UTF-8", str(caught.exception))


class ATimeLimitInARule(Rule):
    """A rule that runs out of time."""

    id = "BSH-BAN-001"

    def check(self, source, config):
        """Raise the time limit error.

        Args:
            source: The file.
            config: The thresholds.

        Returns:
            Nothing.

        Raises:
            TimeLimitExceeded: Always.
        """
        raise TimeLimitExceeded("took longer than 5 seconds")


class TheTimeLimit(unittest.TestCase):
    def test_a_time_limit_inside_a_rule_is_an_internal_error_not_a_verdict(
        self,
    ):
        source = SourceFile("hello.sh", b"#!/bin/bash\necho hi\n")
        orchestrator = Orchestrator(
            Catalogue.load(),
            [ATimeLimitInARule()],
            Thresholds(),
            new_deadline=Deadline,
        )
        with self.assertRaises(InternalError) as caught:
            orchestrator._check_file(source)
        self.assertIn("took longer than 5 seconds", str(caught.exception))


class TheTrailFile(unittest.TestCase):
    def test_a_trail_that_cannot_be_written_is_an_error_and_leaves_nothing(
        self,
    ):
        with tempfile.TemporaryDirectory() as folder:
            missing = str(Path(folder, "no-such-folder", "trail.jsonl"))
            with self.assertRaises(OSError):
                write_file(missing, b"{}\n")
            self.assertFalse(os.path.exists(missing))
