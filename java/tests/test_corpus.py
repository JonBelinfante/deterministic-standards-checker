# python-kind: test
"""The corpus is the oracle (A-2; corpus plan, section 3).

Every good file and near-miss conforms. Every failing, poor and legacy
file breaks exactly the rules its entry in `corpus/intent.json` lists.
Every rule has a failing file, and the record in `corpus/expected.json`
is the one the checker gives now. The comfort files conform too. A file
that disagrees with its entry is a conflict between a rule and a file,
and is raised, not edited.
"""

import functools
import json
from pathlib import Path
import unittest

from javacheck import catalogue, deadline, sources
from javacheck.orchestrator import Orchestrator
from javacheck.rules import registry
from tools import make_corpus

SIZES = {"good": 18, "near-miss": 46, "failures": 139, "poor": 6, "legacy": 6}
RULES = 135
KINDS = ("application", "library", "test")
EACH_GOOD = 6
COMFORT = make_corpus.ROOT.joinpath("testdata", "comfort")
COMFORT_FILES = 6
FAILURES = make_corpus.CORPUS.joinpath("failures")
BYTE_LEVEL = {
    "failures/com/example/lay/Lay001ByteOrderMark.java": "JAV-LAY-001",
    "failures/com/example/lay/Lay001NotUtf8.java": "JAV-LAY-001",
    "failures/com/example/lay/Lay002CrLf.java": "JAV-LAY-002",
    "failures/com/example/lay/Lay006BidiOverride.java": "JAV-LAY-006",
}
NO_KIND = {
    "failures/com/example/struct/Struct003NoKind.java",
    "failures/com/example/lay/Lay001ByteOrderMark.java",
}
KIND_LINE = b"// java-kind: "


@functools.cache
def _intent_and_record():
    # Build the record once for every test of this module.
    #
    # Returns:
    #     The entries of the intent and the record that the checker
    #     gives.
    entries = make_corpus.read_intent(make_corpus.INTENT)
    return entries, make_corpus.build(entries)


class TheCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries, cls.record = _intent_and_record()
        cls.rules = {rule.id for rule in catalogue.Catalogue.load().rules}

    def _in_set(self, name):
        return [entry for entry in self.entries if entry["set"] == name]

    def test_every_good_file_and_near_miss_conforms(self):
        for name in make_corpus.CONFORMING:
            for entry in self._in_set(name):
                with self.subTest(path=entry["path"]):
                    self.assertEqual(self.record[entry["path"]]["breaks"], [])
                    self.assertEqual(
                        self.record[entry["path"]]["findings"], []
                    )

    def test_every_other_file_breaks_exactly_its_rules(self):
        for name in make_corpus.BROKEN:
            for entry in self._in_set(name):
                with self.subTest(path=entry["path"]):
                    self.assertEqual(
                        self.record[entry["path"]]["breaks"],
                        sorted(set(entry["breaks"])),
                    )
                    self.assertTrue(self.record[entry["path"]]["breaks"])

    def test_every_rule_has_a_failing_file_that_breaks_it(self):
        failing = self._in_set("failures")
        for entry in failing:
            with self.subTest(path=entry["path"]):
                self.assertIn(
                    entry["rule"], self.record[entry["path"]]["breaks"]
                )
        self.assertEqual({entry["rule"] for entry in failing}, self.rules)
        self.assertEqual(len(self.rules), RULES)

    def test_a_failing_file_lists_the_rule_it_is_named_for(self):
        for entry in self._in_set("failures"):
            with self.subTest(path=entry["path"]):
                self.assertIn(entry["rule"], entry["breaks"])

    def test_a_failing_file_is_named_for_its_rule(self):
        for entry in self._in_set("failures"):
            family, number = entry["rule"].split("-")[1:]
            stem = Path(entry["path"]).name.encode("utf-8").lower()
            with self.subTest(path=entry["path"]):
                self.assertTrue(
                    stem.startswith(f"{family}{number}".lower().encode())
                )

    def test_every_near_miss_guards_a_rule_of_the_catalogue(self):
        for entry in self._in_set("near-miss"):
            with self.subTest(path=entry["path"]):
                self.assertIn(entry["rule"], self.rules)

    def test_every_rule_named_in_the_intent_is_in_the_catalogue(self):
        for entry in self.entries:
            for rule in entry.get("breaks", []):
                with self.subTest(path=entry["path"], rule=rule):
                    self.assertIn(rule, self.rules)


class TheShapeOfTheCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries, cls.record = _intent_and_record()

    def _in_set(self, name):
        return [entry for entry in self.entries if entry["set"] == name]

    def test_the_sets_have_the_planned_sizes(self):
        sizes = {name: len(self._in_set(name)) for name in SIZES}
        self.assertEqual(sizes, SIZES)
        self.assertEqual(len(self.entries), sum(SIZES.values()))

    def test_the_good_files_are_six_of_each_kind(self):
        kinds = []
        for entry in self._in_set("good"):
            first = (make_corpus.CORPUS / entry["path"]).read_bytes()
            kinds.append(first.split(b"\n")[0])
        for kind in KINDS:
            self.assertEqual(
                kinds.count(KIND_LINE + kind.encode()), EACH_GOOD, kind
            )

    def test_the_byte_level_failures_break_their_rules(self):
        for path, rule in BYTE_LEVEL.items():
            with self.subTest(path=path):
                self.assertIn(rule, self.record[path]["breaks"])

    def test_every_file_but_two_starts_with_its_kind_line(self):
        for entry in self.entries:
            path = entry["path"]
            first = (make_corpus.CORPUS / path).read_bytes()[:64]
            with self.subTest(path=path):
                self.assertEqual(
                    first.startswith(KIND_LINE), path not in NO_KIND
                )
                self.assertEqual(
                    entry.get("declares_kind", True), path not in NO_KIND
                )

    def test_the_comfort_files_are_six_and_conform(self):
        names = sorted(
            path.relative_to(COMFORT).as_posix()
            for path in COMFORT.rglob("*.java")
        )
        self.assertEqual(len(names), COMFORT_FILES)
        factory = deadline.factory()
        orchestrator = Orchestrator(
            catalogue.Catalogue.load(), registry.all_rules(), factory
        )
        loaded = sources.load(COMFORT, names, factory)
        for result in orchestrator.check(loaded):
            with self.subTest(path=result.path):
                self.assertEqual(result.reports, ())

    def test_the_tab_and_the_blank_last_line_are_in_the_bytes(self):
        tab = FAILURES.joinpath("com/example/lay/Lay003TabInIndent.java")
        blank = FAILURES.joinpath("com/example/lay/Lay004TrailingSpace.java")
        self.assertIn(b"\t", tab.read_bytes())
        self.assertTrue(blank.read_bytes().endswith(b"}\n\n"))

    def test_the_tab_and_the_blank_last_line_are_found(self):
        for rule, name in (
            ("JAV-LAY-003", "Lay003TabInIndent"),
            ("JAV-LAY-004", "Lay004TrailingSpace"),
        ):
            path = f"failures/com/example/lay/{name}.java"
            with self.subTest(rule=rule):
                self.assertIn(rule, self.record[path]["breaks"])

    def test_the_files_on_disk_are_the_files_of_the_intent(self):
        self.assertEqual(
            make_corpus.files_on_disk(),
            sorted(entry["path"] for entry in self.entries),
        )

    def test_the_record_on_disk_is_what_the_checker_gives(self):
        text = make_corpus.EXPECTED.read_bytes().decode("utf-8")
        self.assertEqual(json.loads(text), self.record)
        self.assertEqual(text, make_corpus.render(self.record))

    def test_the_tool_finds_no_problem(self):
        self.assertEqual(
            make_corpus.problems(
                self.entries, self.record, make_corpus.files_on_disk()
            ),
            [],
        )

    def test_a_finding_is_a_rule_and_a_position(self):
        path = "failures/com/example/lay/Lay003TabInIndent.java"
        self.assertEqual(self.record[path]["findings"], ["JAV-LAY-003 19:1"])

    def test_the_makefile_has_the_target(self):
        text = make_corpus.ROOT.joinpath("Makefile").read_bytes()
        self.assertIn(
            b"py-corpus:\n\t$(PYTHON) -B -m tools.make_corpus\n", text
        )


class TheCorpusToolCheck(unittest.TestCase):
    """The tool's own check, in a class of its own."""

    def test_the_tool_checks_clean(self):
        self.assertEqual(make_corpus.main(["--check"]), 0)
