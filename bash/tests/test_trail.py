# python-kind: test
"""Test the optional trail of every rule execution.

The optional trail of every rule execution (decision 017, PRD F11 and
AC22).

The trail is a record of what each rule did on each file, for lineage,
proof of behaviour and audit. These tests say it is complete, true to
the verdict, deterministic and harmless, and that it is the only file
the checker writes. See the test strategy, section 8.2.
"""
from __future__ import annotations

import builtins
import io
import itertools
import json
import operator
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from bashcheck import cli
from bashcheck.rules.base import Rule
from tests.helpers import lexical_absolute, ROOT
from tests.trail_support import (
    BAD,
    BROKEN,
    RULE_IDS,
    SMALL,
    go,
    inputs,
    whole_token,
)


def _split_by_outcome(rules):
    """Split the rules of one file into applied and not applicable.

    Args:
        rules: The rule records of one file.

    Returns:
        The applied rules and the rules not applicable.
    """
    applied = [
        record["rule"]
        for record in rules
        if record["outcome"] != "not-applicable"
    ]
    not_applicable = [
        record["rule"]
        for record in rules
        if record["outcome"] == "not-applicable"
    ]
    return applied, not_applicable


def _positions_by_rule(entry):
    """Group the finding positions of one file by rule.

    Args:
        entry: The verdict of one file.

    Returns:
        The positions, by rule.
    """
    rule_of = operator.itemgetter("rule")
    return {
        rule: [
            (finding["location"]["line"], finding["location"]["column"])
            for finding in findings
        ]
        for rule, findings in itertools.groupby(
            sorted(entry["findings"], key=rule_of), rule_of
        )
    }


def _with_findings(rules):
    """Give the records of the rules that found something.

    Args:
        rules: The rule records of one file.

    Returns:
        Those records.
    """
    return [record for record in rules if record["outcome"] == "findings"]


def _without_findings(rules):
    """Give the records of the rules that found nothing.

    Args:
        rules: The rule records of one file.

    Returns:
        Those records.
    """
    return [record for record in rules if record["outcome"] != "findings"]


class TheTrailIsTrueToTheVerdict(unittest.TestCase):
    def test_it_agrees_with_the_verdict_rule_by_rule(self):
        files = inputs(a_sh=BAD, b_sh=SMALL, c_sh=BROKEN)
        ran = go(files, form="json")
        verdict = json.loads(ran.out)
        path_of = operator.itemgetter("path")
        of_rules = sorted(
            (record for record in ran.records if record["record"] == "rule"),
            key=path_of,
        )
        by_file = {
            path: list(records)
            for path, records in itertools.groupby(of_rules, path_of)
        }
        for entry in verdict["files"]:
            rules = by_file[entry["path"]]
            with self.subTest(file=entry["path"]):
                applied, not_applicable = _split_by_outcome(rules)
                self.assertEqual(applied, entry["rulesApplied"])
                self.assertEqual(not_applicable, entry["rulesNotApplicable"])
                found = _positions_by_rule(entry)
                for record in _with_findings(rules):
                    self.assertEqual(
                        sorted(map(tuple, record["at"])),
                        sorted(found[record["rule"]]),
                        record["rule"],
                    )
                    self.assertEqual(
                        record["findings"], len(found[record["rule"]])
                    )
                for record in _without_findings(rules):
                    self.assertNotIn(record["rule"], found, record["rule"])
                self.assertEqual(
                    sum(record.get("findings", 0) for record in rules),
                    len(entry["findings"]),
                )

    def test_the_result_record_agrees_with_the_verdict(self):
        ran = go(inputs(a_sh=BAD, b_sh=SMALL), form="json")
        verdict, result = json.loads(ran.out), ran.records[-1]
        self.assertEqual(result["result"], verdict["result"])
        self.assertEqual(result["files"], 2)
        self.assertEqual(
            result["findings"],
            sum(len(entry["findings"]) for entry in verdict["files"]),
        )


class TheTrailHoldsNothingThatVaries(unittest.TestCase):
    def test_no_time_host_user_environment_or_absolute_path(self):
        text = go(inputs(a_sh=BAD)).trail
        for forbidden in (os.getcwd(), str(Path.home()), ROOT, "/r/", "/t/"):
            self.assertNotIn(forbidden, text, forbidden)
        # A user name, a host name and the process number are short
        # words or digits that can occur in the trail by chance (a rule
        # ID, a word such as "tier", a SHA-256: the check failed the CI
        # run on the v0.5.0 tag on the digits 2209 inside a digest). So
        # each is looked for only as a whole token, with a name
        # character on neither side.
        for name in (
            os.environ.get("USER", "-user-"),
            os.uname().nodename,
            str(os.getpid()),
        ):
            self.assertIsNone(whole_token(text, name), name)

    def test_it_does_not_name_its_own_path(self):
        self.assertNotIn("out.trail", go(inputs(a_sh=BAD)).trail)
        self.assertEqual(
            go(inputs(a_sh=BAD), trail="/t/out.trail").trail,
            go(inputs(a_sh=BAD), trail="/t/out.trail").trail,
        )

    def test_paths_are_relative_to_the_root(self):
        paths = {
            record["path"]
            for record in go(inputs(a_sh=BAD, b_sh=SMALL)).records
            if "path" in record
        }
        self.assertEqual(paths, {"a.sh", "b.sh"})

    def test_the_only_keys_are_the_documented_ones(self):
        keys = set()
        for record in go(inputs(a_sh=BAD, b_sh=BROKEN)).records:
            keys |= set(record)
        self.assertEqual(
            keys,
            {
                "record",
                "checker",
                "checkerVersion",
                "standardVersion",
                "constitutionVersion",
                "parser",
                "catalogueSha256",
                "config",
                "rulesInStandard",
                "rulesChecked",
                "path",
                "sha256",
                "bytes",
                "tier",
                "parsed",
                "rule",
                "stage",
                "outcome",
                "findings",
                "at",
                "reason",
                "result",
                "files",
                "verdictSha256",
            },
        )

    def test_it_is_plain_ascii_safe_json_lines(self):
        text = go(inputs(a_sh=BAD)).trail
        self.assertTrue(text.endswith("\n"))
        self.assertNotIn("\r", text)
        self.assertTrue(
            all(
                line.startswith("{") and line.endswith("}")
                for line in text.splitlines()
            )
        )


class OnlyTheNamedFileIsEverWritten(unittest.TestCase):
    """Check what the checker opens for writing, with real files.

    Real files, in a folder of their own: what the checker opens for
    writing.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.script = str(Path(self.tmp.name, "a.sh"))
        with open(self.script, "wb") as handle:
            handle.write(BAD)
        self.trail = str(Path(self.tmp.name, "out.trail"))

    def opened_for_writing(self, argv):
        writes = []
        real_open = builtins.open

        def spy(file, mode="r", *args, **kwargs):
            if any(letter in str(mode) for letter in "wax+"):
                writes.append(lexical_absolute(str(file)))
            return real_open(file, mode, *args, **kwargs)

        with mock.patch("builtins.open", spy):
            code = cli.main(argv, io.StringIO(), io.StringIO())
        return code, writes

    def test_an_input_spelled_with_dot_dot_is_still_refused(self):
        spelled = f"/..{self.tmp.name}/gone/../a.sh"
        code, writes = self.opened_for_writing(
            ["check", "--root", self.tmp.name, "--trail", spelled, self.script]
        )
        self.assertEqual((code, writes), (2, []))

    def test_without_the_option_nothing_is_written(self):
        code, writes = self.opened_for_writing(
            ["check", "--root", self.tmp.name, self.script]
        )
        self.assertEqual((code, writes), (1, []))
        self.assertEqual(os.listdir(self.tmp.name), ["a.sh"])

    def test_with_the_option_only_the_named_file_is_written(self):
        """Check with the option only the named file is written.

        Check that with the option exactly one file is written and it is
        the one named.
        """
        code, writes = self.opened_for_writing(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                self.script,
            ]
        )
        self.assertEqual((code, writes), (1, [lexical_absolute(self.trail)]))
        self.assertEqual(
            sorted(os.listdir(self.tmp.name)), ["a.sh", "out.trail"]
        )

    def test_the_file_on_disk_is_the_trail(self):
        cli.main(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                self.script,
            ],
            io.StringIO(),
            io.StringIO(),
        )
        with open(self.trail, "rb") as handle:
            data = handle.read()
        self.assertEqual(
            data.count(b"\n"), len(RULE_IDS) + 3
        )  # run, file, one for each rule, result
        self.assertEqual(json.loads(data.splitlines()[0])["record"], "run")

    def test_an_old_trail_is_replaced(self):
        with open(self.trail, "wb") as handle:
            handle.write(b"old\n")
        cli.main(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                self.script,
            ],
            io.StringIO(),
            io.StringIO(),
        )
        with open(self.trail, "rb") as handle:
            self.assertNotIn(b"old", handle.read())


class NoTrailForARunThatStops(unittest.TestCase):
    """Check that a run that stops leaves no trail.

    A trail is written only after a complete run. A run that stops must
    leave none, not an old one.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.script = str(Path(self.tmp.name, "a.sh"))
        with open(self.script, "wb") as handle:
            handle.write(BAD)
        self.trail = str(Path(self.tmp.name, "out.trail"))
        with open(self.trail, "wb") as handle:
            handle.write(b"a trail left by an earlier run\n")

    def run_cli(self, argv, **patches):
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.multiple(cli, **patches)
            if patches
            else mock.patch.object(cli, "load", cli.load)
        ):
            code = cli.main(argv, out, err)
        return code, out.getvalue(), err.getvalue()

    def test_a_rule_that_raises_leaves_no_trail(self):
        class Boom(Rule):
            rule_id = "BSH-QUO-001"

            def check(self, source, config):
                raise RuntimeError("boom")

        code, out, _err = self.run_cli(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                self.script,
            ],
            all_rules=lambda: [Boom()],
        )
        self.assertEqual(code, 3)
        self.assertIn("NO VERDICT", out)
        self.assertFalse(Path(self.trail).exists())

    def test_the_time_limit_leaves_no_trail(self):
        with mock.patch(
            "bashcheck.deadline.time.monotonic",
            side_effect=range(0, 10000, 10),
        ):
            code, out, err = self.run_cli(
                [
                    "check",
                    "--root",
                    self.tmp.name,
                    "--trail",
                    self.trail,
                    self.script,
                ]
            )
        self.assertEqual((code, out), (3, ""))
        self.assertIn("took longer than 5 seconds", err)
        self.assertFalse(Path(self.trail).exists())

    def test_a_usage_error_leaves_no_trail(self):
        code, out, _err = self.run_cli(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                str(Path(self.tmp.name, "missing.sh")),
            ]
        )
        self.assertEqual((code, out), (2, ""))
        self.assertFalse(Path(self.trail).exists())

    def test_a_file_outside_the_root_leaves_no_trail(self):
        code, out, _err = self.run_cli(
            [
                "check",
                "--root",
                str(Path(self.tmp.name, "nowhere")),
                "--trail",
                self.trail,
                self.script,
            ]
        )
        self.assertEqual((code, out), (2, ""))
        self.assertFalse(Path(self.trail).exists())
