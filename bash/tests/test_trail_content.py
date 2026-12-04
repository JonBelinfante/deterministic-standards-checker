# python-kind: test
"""Test that the trail is complete, gives true reasons and has lineage.

Part of the trail tests (decision 017, PRD F11 and AC22); see the test
strategy, section 8.2.
"""
from __future__ import annotations

import hashlib
import io
import json
import pkgutil
import unittest
from unittest import mock

from bashcheck import cli, version
from bashcheck.config import Thresholds
from bashcheck.trail import RECORD_KEYS
from tests.trail_support import (
    BAD,
    BROKEN,
    CATALOGUE,
    LIBRARY,
    RULE_IDS,
    SMALL,
    go,
    inputs,
)


class TheTrailIsComplete(unittest.TestCase):
    """Check the order of the records.

    One run record, then for each file one file record and one record
    for each rule in ID order, then a result.
    """

    def _check_shape(self, ran, paths):
        records = ran.records
        self.assertEqual(records[0]["record"], "run")
        self.assertEqual(records[-1]["record"], "result")
        body = records[1:-1]
        self.assertEqual(len(body), len(paths) * (1 + len(RULE_IDS)))
        for index, path in enumerate(paths):
            block = body[
                index * (1 + len(RULE_IDS)) : (index + 1) * (1 + len(RULE_IDS))
            ]
            self.assertEqual(
                (block[0]["record"], block[0]["path"]), ("file", path)
            )
            self.assertEqual(
                [record["rule"] for record in block[1:]], RULE_IDS
            )
            self.assertTrue(
                all(
                    record["record"] == "rule" and record["path"] == path
                    for record in block[1:]
                )
            )

    def test_a_passing_file(self):
        self._check_shape(go(inputs(a_sh=SMALL)), ["a.sh"])

    def test_a_failing_file(self):
        self._check_shape(go(inputs(a_sh=BAD)), ["a.sh"])

    def test_a_file_that_does_not_parse(self):
        self._check_shape(go(inputs(a_sh=BROKEN)), ["a.sh"])

    def test_a_library(self):
        self._check_shape(go(inputs(a_sh=LIBRARY)), ["a.sh"])

    def test_several_files_in_the_order_of_the_verdict(self):
        ran = go(inputs(b_sh=SMALL, a_sh=BAD, c_sh=BROKEN))
        self._check_shape(ran, ["a.sh", "b.sh", "c.sh"])

    def test_every_rule_appears_once_and_none_is_silently_skipped(self):
        records = [
            record
            for record in go(inputs(a_sh=BAD)).records
            if record["record"] == "rule"
        ]
        self.assertEqual(len(records), len(RULE_IDS))
        self.assertEqual(
            len({record["rule"] for record in records}), len(RULE_IDS)
        )

    def test_every_record_has_exactly_the_documented_keys(self):
        for record in go(inputs(a_sh=BAD)).records:
            kind = record["record"]
            expected = RECORD_KEYS.get(kind)
            if expected is not None:
                self.assertEqual(list(record), expected, kind)
            else:
                allowed = {
                    "clean": [
                        "record",
                        "path",
                        "rule",
                        "stage",
                        "outcome",
                        "findings",
                    ],
                    "findings": [
                        "record",
                        "path",
                        "rule",
                        "stage",
                        "outcome",
                        "findings",
                        "at",
                    ],
                    "not-applicable": [
                        "record",
                        "path",
                        "rule",
                        "stage",
                        "outcome",
                        "reason",
                    ],
                }[record["outcome"]]
                self.assertEqual(list(record), allowed, record["rule"])


class TheReasonsAreRight(unittest.TestCase):
    def reasons(self, data):
        return {
            record["rule"]: record.get("reason")
            for record in go(inputs(a_sh=data)).records
            if record["record"] == "rule"
            and record["outcome"] == "not-applicable"
        }

    def test_a_rule_limited_to_a_higher_tier_says_outside_tier(self):
        self.assertEqual(self.reasons(SMALL)["BSH-OBS-004"], "outside-tier")
        self.assertEqual(
            self.reasons(SMALL)["BSH-OBS-006"], "outside-tier"
        )  # large only

    def test_a_file_that_does_not_parse_says_no_tree(self):
        reasons = self.reasons(BROKEN)
        self.assertEqual(reasons["BSH-FLO-001"], "no-tree")

    def test_a_rule_with_nothing_to_check_says_so(self):
        self.assertEqual(
            self.reasons(SMALL)["BSH-ARR-001"], "nothing-to-check"
        )

    def test_the_three_reasons_are_the_only_ones(self):
        seen = set()
        for data in (SMALL, BAD, BROKEN, LIBRARY):
            seen |= set(self.reasons(data).values())
        self.assertEqual(seen, {"outside-tier", "no-tree", "nothing-to-check"})

    def test_only_a_not_applicable_rule_has_a_reason(self):
        for record in go(inputs(a_sh=BAD)).records:
            if record["record"] == "rule":
                self.assertEqual(
                    "reason" in record, record["outcome"] == "not-applicable"
                )


class TheTrailCarriesLineage(unittest.TestCase):
    def test_the_file_record_names_the_bytes_that_were_judged(self):
        record = next(
            entry
            for entry in go(inputs(a_sh=BAD)).records
            if entry["record"] == "file"
        )
        self.assertEqual(record["sha256"], hashlib.sha256(BAD).hexdigest())
        self.assertEqual(record["bytes"], len(BAD))
        self.assertEqual(record["parsed"], True)
        self.assertEqual(go(inputs(a_sh=BROKEN)).records[1]["parsed"], False)

    def test_the_run_record_names_the_rule_text_versions_and_thresholds(self):
        """Check the run record names the rule text versions and.

        Check that the run record names the rule text the versions and
        the thresholds.
        """
        run = go(inputs(a_sh=BAD)).records[0]
        packed = pkgutil.get_data("bashcheck", "data/rules.json")
        self.assertEqual(
            run["catalogueSha256"], hashlib.sha256(packed).hexdigest()
        )
        self.assertEqual(
            (run["checker"], run["checkerVersion"]),
            (version.NAME, version.VERSION),
        )
        self.assertEqual(run["standardVersion"], CATALOGUE.standard_version)
        self.assertEqual(
            run["constitutionVersion"], CATALOGUE.constitution_version
        )
        self.assertEqual(
            run["parser"],
            {"name": version.PARSER_NAME, "version": version.PARSER_VERSION},
        )
        self.assertEqual(run["config"], Thresholds().as_dict())
        self.assertEqual(
            (run["rulesInStandard"], run["rulesChecked"]),
            (len(RULE_IDS), len(RULE_IDS)),
        )

    def test_the_thresholds_in_force_are_recorded(self):
        files = {"/r/a.sh": BAD, "/r/c.cfg": b"max_line_length = 60\n"}
        out, err, written = io.StringIO(), io.StringIO(), {}
        with mock.patch("bashcheck.sources.os.path.isdir", return_value=True):
            cli.main(
                [
                    "check",
                    "--root",
                    "/r",
                    "--config",
                    "/r/c.cfg",
                    "--trail",
                    "/t/x",
                    "/r/a.sh",
                ],
                out,
                err,
                reader=lambda path: files[path],
                writer=lambda path, content: written.__setitem__(
                    path, content
                ),
                remover=lambda path: None,
            )
        run = json.loads(written["/t/x"].decode().splitlines()[0])
        self.assertEqual(run["config"]["max_line_length"], 60)

    def test_the_result_record_ties_the_trail_to_the_verdict(self):
        ran = go(inputs(a_sh=BAD), form="json")
        self.assertEqual(
            ran.records[-1]["verdictSha256"],
            hashlib.sha256(ran.out.encode("utf-8")).hexdigest(),
        )

    def test_the_verdict_hash_is_the_json_form_whichever_form_was_printed(
        self,
    ):
        as_text = go(inputs(a_sh=BAD), form="text").records[-1][
            "verdictSha256"
        ]
        as_json = go(inputs(a_sh=BAD), form="json").records[-1][
            "verdictSha256"
        ]
        self.assertEqual(as_text, as_json)

    def test_a_change_to_the_file_changes_its_hash_and_nothing_about_the_rules(
        self,
    ):
        one = go(inputs(a_sh=BAD)).records
        two = go(inputs(a_sh=BAD + b"# x\n")).records
        self.assertNotEqual(one[1]["sha256"], two[1]["sha256"])
        self.assertEqual(one[0], two[0])
