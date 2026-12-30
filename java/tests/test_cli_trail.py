# python-kind: test
"""The optional trail of every rule execution (Java decision 016).

PRD F11 and AC22, Constitution P8. The trail is a rendering of the same
verdict, with one record for every rule on every file, in a fixed order.
These tests say that it is complete, true to the verdict, deterministic
and free of anything that varies or comes from a file.
"""

import hashlib
import itertools
import json

from javacheck import trail
from tests.test_trail_support import NAMES, RULES, WithTrail

IDS = sorted(info.id for info in RULES.rules)
PER_FILE = 1 + len(IDS)
STATES = {
    "a/Faulty.java": "parsed",
    "b/Broken.java": "not-parsed",
    "c/NoKind.java": "parsed",
    "d/NotText.java": "not-utf8",
    "g/Newer.java": "newer",
}
type Record = dict[str, object]
LETTERS = {"application": "A", "library": "L", "test": "T"}
NOT_APPLICABLE = "not-applicable"
OUTCOME = "outcome"
CURRENCY = "com/example/comfort/Currency.java"


def by_file(records: list[Record]) -> dict[str, list[Record]]:
    """Group the rule records by the path of the file.

    Args:
        records: The records of a trail.

    Returns:
        The rule records of each file, in order.
    """
    paths = dict.fromkeys(
        item["path"] for item in records if item["record"] == "rule"
    )
    return {
        path: [
            item
            for item in records
            if item["record"] == "rule" and item["path"] == path
        ]
        for path in paths
    }


def names_of(rules: list[Record], applied: bool) -> list[str]:
    """Give the rules that were applied, or those that were not.

    Args:
        rules: The rule records of one file.
        applied: True for the rules applied.

    Returns:
        The identifiers, in order.
    """
    return [
        item["rule"]
        for item in rules
        if (item[OUTCOME] != NOT_APPLICABLE) == applied
    ]


def positions(entry: Record) -> dict[str, list[list[int]]]:
    """Give the places of the findings of one file of a verdict.

    Args:
        entry: The JSON object of one file.

    Returns:
        The line and column of each finding, by rule.
    """
    found: dict[str, list[list[int]]] = {}
    for item in entry["findings"]:
        where = item["location"]
        found.setdefault(item["rule"], []).append(
            [where["line"], where["column"]]
        )
    return found


class TheShapeOfTheTrail(WithTrail):
    """The order and the keys of the records."""

    def test_it_is_a_run_then_each_file_with_each_rule_then_the_result(self):
        self.assertEqual(self.trailed()[0], 1)
        kinds = [record["record"] for record in self.records()]
        self.assertEqual(len(IDS), 135)
        self.assertEqual(len(kinds), 2 + len(NAMES) * PER_FILE)
        self.assertEqual(kinds[0], "run")
        self.assertEqual(kinds[-1], "result")
        blocks = list(itertools.batched(kinds[1:-1], PER_FILE))
        self.assertEqual(len(blocks), len(NAMES))
        for block in blocks:
            self.assertEqual(list(block), ["file"] + ["rule"] * len(IDS))

    def test_the_files_are_in_byte_order_and_the_rules_in_id_order(self):
        self.trailed()
        records = self.records()
        files = [item["path"] for item in records if item["record"] == "file"]
        self.assertEqual(files, sorted(NAMES, key=lambda name: name.encode()))
        for path, rules in by_file(records).items():
            with self.subTest(path=path):
                self.assertEqual([item["rule"] for item in rules], IDS)

    def test_every_record_has_exactly_the_documented_keys(self):
        self.trailed()
        for record in self.records():
            kind = record["record"]
            with self.subTest(record=kind):
                if kind == "rule":
                    self.assertEqual(
                        list(record)[:5],
                        ["record", "path", "rule", "stage", OUTCOME],
                    )
                else:
                    self.assertEqual(list(record), trail.RECORD_KEYS[kind])

    def test_a_rule_record_says_clean_findings_or_not_applicable(self):
        self.trailed()
        expected = {
            "clean": ["findings"],
            "findings": ["findings", "at"],
            NOT_APPLICABLE: ["reason"],
        }
        shapes = set()
        for record in self.records():
            if record["record"] == "rule":
                self.assertEqual(list(record)[5:], expected[record[OUTCOME]])
                shapes.add(record[OUTCOME])
        self.assertEqual(shapes, set(expected))

    def test_the_stage_is_the_stage_of_the_catalogue(self):
        self.trailed()
        for record in self.records():
            if record["record"] == "rule":
                info = RULES.rule(record["rule"])
                self.assertEqual(record["stage"], info.stage)

    def test_each_line_is_compact_json_and_the_file_ends_with_a_newline(self):
        self.trailed()
        text = self.text()
        self.assertTrue(text.endswith("}\n"))
        self.assertNotIn("\r", text)
        for line in text.splitlines():
            again = json.dumps(
                json.loads(line), separators=(",", ":"), ensure_ascii=False
            )
            self.assertEqual(line, again)

    def test_a_name_that_is_not_ascii_is_written_as_it_is(self):
        self.write("é/Ünï.java", "// java-kind: library\nclass U {}\n")
        self.trailed(["é/Ünï.java"])
        self.assertIn('"path":"é/Ünï.java"', self.text())


class TheTrailAgreesWithTheVerdict(WithTrail):
    """The trail is a rendering of the verdict and cannot disagree."""

    def run_both(self) -> tuple[int, Record, list[Record]]:
        """Run with a trail, and read the verdict and the trail.

        Returns:
            The exit code, the verdict and the records.
        """
        code, out, _ = self.trailed()
        return code, json.loads(out), self.records()

    def test_each_rule_is_applied_or_not_as_the_verdict_says(self):
        _, data, records = self.run_both()
        grouped = by_file(records)
        self.assertEqual(
            sorted(item["path"] for item in data["files"]), sorted(NAMES)
        )
        for entry in data["files"]:
            rules = grouped[entry["path"]]
            with self.subTest(path=entry["path"]):
                self.assertEqual(names_of(rules, True), entry["rulesApplied"])
                self.assertEqual(
                    names_of(rules, False), entry["rulesNotApplicable"]
                )

    def test_the_findings_are_counted_and_placed_as_the_verdict_has_them(self):
        _, data, records = self.run_both()
        grouped = by_file(records)
        wrong = []
        total = 0
        for entry in data["files"]:
            wanted = positions(entry)
            for record in grouped[entry["path"]]:
                rule = record["rule"]
                found = record.get("at", [])
                if found != wanted.get(rule, []):
                    wrong.append((entry["path"], rule))
                if record[OUTCOME] == "findings":
                    total += record["findings"]
                    wrong += [(entry["path"], rule)] * (
                        record["findings"] != len(found)
                    )
        self.assertEqual(wrong, [])
        self.assertGreater(total, 10)
        self.assertEqual(records[-1]["findings"], total)

    def test_the_run_record_agrees_with_the_header_of_the_verdict(self):
        _, data, records = self.run_both()
        for key in trail.RECORD_KEYS["run"][1:-1]:
            self.assertEqual(records[0][key], data["header"][key])

    def test_the_file_records_agree_with_the_kinds_of_the_verdict(self):
        _, data, records = self.run_both()
        kinds = {
            item["path"]: item["kind"]
            for item in records
            if item["record"] == "file"
        }
        for entry in data["files"]:
            self.assertEqual(kinds[entry["path"]], entry["kind"])
        self.assertEqual(
            sorted(str(kind) for kind in set(kinds.values())),
            ["None", "application", "library", "test"],
        )

    def test_the_result_record_agrees_with_the_verdict(self):
        code, data, records = self.run_both()
        self.assertEqual(code, 1)
        self.assertEqual(records[-1]["result"], data["result"])
        self.assertEqual(records[-1]["files"], len(NAMES))

    def test_the_result_record_holds_the_hash_of_the_json_verdict(self):
        out = self.trailed()[1]
        digest = hashlib.sha256(out.encode("utf-8")).hexdigest()
        self.assertEqual(self.records()[-1]["verdictSha256"], digest)

    def test_a_file_that_conforms_gives_no_finding(self):
        self.assertEqual(self.trailed([CURRENCY])[0], 0)
        records = self.records()
        self.assertEqual(records[-1]["result"], "conforms")
        self.assertEqual(records[-1]["findings"], 0)
        outcomes = {item[OUTCOME] for item in by_file(records)[CURRENCY]}
        self.assertNotIn("findings", outcomes)


class TheReasonARuleDidNotApply(WithTrail):
    """Each rule that did not apply says why."""

    def setUp(self):
        """Run once with every file, and keep the trail."""
        super().setUp()
        self.trailed()
        self.records_made = self.records()
        self.grouped = by_file(self.records_made)

    def reasons(self, path: str) -> dict[str, str]:
        """Give why each rule did not apply to a file.

        Args:
            path: The path of the file.

        Returns:
            The reason of each rule that was not applicable.
        """
        return {
            item["rule"]: item["reason"]
            for item in self.grouped[path]
            if item[OUTCOME] == NOT_APPLICABLE
        }

    def outcome(self, path: str, rule: str) -> str:
        """Give what one rule did on one file.

        Args:
            path: The path of the file.
            rule: The rule.

        Returns:
            `clean`, `findings` or `not-applicable`.
        """
        rules = self.grouped[path]
        return next(
            item[OUTCOME] for item in rules if item["rule"] == rule
        )

    def outside(self, kind: str | None, rule: str) -> bool:
        """Say whether a rule is not for a file of this kind.

        It reads the profiles of the catalogue, not the rule classes.

        Args:
            kind: The kind of the file, or None.
            rule: The rule.

        Returns:
            True when the rule is not for the kind.
        """
        profiles = set(RULES.rule(rule).profiles)
        if kind is None:
            return profiles != set(LETTERS.values())
        return LETTERS[kind] not in profiles

    def test_the_state_of_each_file_is_in_its_record(self):
        found = {
            item["path"]: item["state"]
            for item in self.records_made
            if item["record"] == "file"
        }
        self.assertEqual({path: found[path] for path in STATES}, STATES)

    def test_each_reason_follows_the_kind_then_the_state(self):
        files = {
            item["path"]: item
            for item in self.records_made
            if item["record"] == "file"
        }
        for path in self.grouped:
            for rule, reason in self.reasons(path).items():
                if self.outside(files[path]["kind"], rule):
                    expected = "outside-tier"
                elif files[path]["state"] != "parsed":
                    expected = "no-tree"
                else:
                    expected = "nothing-to-check"
                with self.subTest(path=path, rule=rule):
                    self.assertEqual(reason, expected)

    def test_all_three_reasons_occur(self):
        found = set()
        for path in self.grouped:
            found |= set(self.reasons(path).values())
        self.assertEqual(
            found, {"outside-tier", "no-tree", "nothing-to-check"}
        )

    def test_a_file_with_no_kind_is_outside_the_rules_for_one_kind(self):
        path = "c/NoKind.java"
        self.assertEqual(self.reasons(path)["JAV-API-007"], "outside-tier")
        self.assertEqual(self.outcome(path, "JAV-LAY-001"), "clean")

    def test_a_file_that_does_not_parse_follows_decision_005(self):
        path = "b/Broken.java"
        self.assertEqual(self.outcome(path, "JAV-STRUCT-001"), "findings")
        self.assertEqual(self.outcome(path, "JAV-LAY-001"), "clean")
        self.assertEqual(self.reasons(path)["JAV-STRUCT-002"], "no-tree")
        self.assertEqual(self.reasons(path)["JAV-NAME-001"], "no-tree")

    def test_a_file_in_java_22_follows_decision_005(self):
        path = "g/Newer.java"
        self.assertEqual(self.outcome(path, "JAV-STRUCT-002"), "findings")
        self.assertEqual(self.reasons(path)["JAV-STRUCT-001"], "no-tree")
        self.assertEqual(self.reasons(path)["JAV-LAY-002"], "no-tree")
        self.assertEqual(self.outcome(path, "JAV-LAY-001"), "clean")

    def test_a_file_that_is_not_utf_8_follows_decision_005(self):
        path = "d/NotText.java"
        self.assertEqual(self.outcome(path, "JAV-LAY-001"), "findings")
        self.assertEqual(self.outcome(path, "JAV-LAY-002"), "clean")
        self.assertEqual(self.reasons(path)["JAV-STRUCT-001"], "no-tree")

    def test_a_rule_with_nothing_to_judge_on_a_parsed_file(self):
        reasons = self.reasons(CURRENCY)
        self.assertEqual(reasons["JAV-ANN-002"], "nothing-to-check")
