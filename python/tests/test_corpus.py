# python-kind: test
"""The corpus is the oracle (A-2; corpus plan, section 3).

Every good file and every near-miss conforms. Every rule has a failing
file that breaks it. The poor and legacy-style files break rules. The
record of what each file breaks is the one that the checker gives now.
"""

import json
import unittest

from pythoncheck import catalogue
from tools import make_corpus

KINDS = ("script", "library", "test")
EACH_GOOD = 8
NEAR_MISSES = 40
EACH_BAD = 8


class TheCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = make_corpus.build()
        cls.rules = {item.id for item in catalogue.Catalogue.load().rules}

    def test_every_good_file_and_near_miss_conforms(self):
        for name in make_corpus.CONFORMING:
            for path, item in self.record[name].items():
                with self.subTest(path=path):
                    self.assertEqual(item["breaks"], [])

    def test_every_rule_has_a_failing_file_that_breaks_it(self):
        failing = self.record["failures"]
        for path, item in failing.items():
            with self.subTest(path=path):
                self.assertIn(item["target"], item["breaks"])
        self.assertEqual({item["target"] for item in failing.values()},
                         self.rules)

    def test_every_failing_file_names_a_rule_of_the_catalogue(self):
        for path, item in self.record["failures"].items():
            with self.subTest(path=path):
                self.assertIn(item["target"], self.rules)

    def test_every_near_miss_names_a_rule_it_guards(self):
        for path, item in self.record["near-miss"].items():
            with self.subTest(path=path):
                self.assertIn(item["target"], self.rules)

    def test_the_poor_and_legacy_files_break_rules(self):
        for name in make_corpus.BROKEN:
            for path, item in self.record[name].items():
                with self.subTest(path=path):
                    self.assertTrue(item["breaks"])

    def test_the_sets_have_the_planned_sizes(self):
        sizes = {name: len(items) for name, items in self.record.items()}
        self.assertEqual(sizes["good"], EACH_GOOD * len(KINDS))
        self.assertEqual(sizes["near-miss"], NEAR_MISSES)
        self.assertEqual(sizes["poor"], EACH_BAD)
        self.assertEqual(sizes["legacy"], EACH_BAD)
        self.assertGreaterEqual(sizes["failures"], len(self.rules))

    def test_the_good_files_are_eight_scripts_libraries_and_tests(self):
        kinds = []
        for path in self.record["good"]:
            text = (make_corpus.CORPUS / path).read_text(encoding="utf-8")
            first = text.split("\n")[:2]
            kinds += [
                kind for kind in KINDS if f"# python-kind: {kind}" in first
            ]
        for kind in KINDS:
            self.assertEqual(kinds.count(kind), EACH_GOOD)

    def test_the_record_on_disk_is_what_the_checker_gives(self):
        text = make_corpus.EXPECTED.read_text(encoding="utf-8")
        self.assertEqual(json.loads(text), self.record)

    def test_the_manifest_on_disk_is_what_the_tool_writes(self):
        text = make_corpus.MANIFEST.read_text(encoding="utf-8")
        self.assertEqual(text, make_corpus.manifest(self.record) + "\n")

    def test_the_tool_finds_no_problem(self):
        self.assertEqual(make_corpus.problems(self.record), [])

    def test_a_record_with_faults_is_described(self):
        record = {
            "good": {"a.py": {"target": None, "breaks": ["PYT-X-001"]}},
            "near-miss": {},
            "failures": {"f.py": {"target": "PYT-X-002", "breaks": []}},
            "poor": {"p.py": {"target": None, "breaks": []}},
            "legacy": {},
        }
        self.assertEqual(
            make_corpus.problems(record),
            ["a.py should conform and breaks ['PYT-X-001']",
             "f.py does not break PYT-X-002",
             "p.py breaks no rule"])

    def test_a_name_gives_its_target(self):
        for path, rule in (
            ("failures/f_idiom_004_x.py", "PYT-IDIOM-004"),
            ("failures/test_f_test_001_x.py", "PYT-TEST-001"),
            ("near-miss/near_sec_006_x.py", "PYT-SEC-006"),
            ("failures/f_name_006/json.py", "PYT-NAME-006"),
            ("good/l01_temperature.py", None),
        ):
            with self.subTest(path=path):
                self.assertEqual(make_corpus.target_of(path), rule)
