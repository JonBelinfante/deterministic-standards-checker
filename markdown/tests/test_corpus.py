# python-kind: test
"""The corpus is the oracle (A-2; corpus plan, section 3).

Every good file and near-miss conforms. Every failing, poor and legacy
file breaks exactly the rules its entry in `corpus/intent.json` lists.
Every rule has a failing file, and the record in `corpus/expected.json`
is the one the checker gives now. A file that disagrees with its entry
is a conflict between a rule and a file, and is raised, not edited.
"""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from markdowncheck import catalogue, deadline, sources
from markdowncheck.exits import DidNotRunError
from markdowncheck.orchestrator import Orchestrator
from markdowncheck.rules import registry
from markdowncheck.sources import InputError
from tools import make_corpus

SIZES = {
    "good": 5,
    "near-miss": 13,
    "failures": 17,
    "poor": 6,
    "legacy": 2,
}
COMFORT = make_corpus.ROOT.joinpath("testdata", "comfort")
FAILURES = make_corpus.CORPUS.joinpath("failures")
BYTE_LEVEL = {
    "failures/file_001_byte_order_mark.md": "MKD-FILE-001",
    "failures/file_001_not_utf8.md": "MKD-FILE-001",
    "failures/file_002_crlf.md": "MKD-FILE-002",
}


def _entry(path, **fields):
    entry = {"path": path, "set": path.split("/")[0], "purpose": "x"}
    entry.update(fields)
    return entry


def _item(breaks):
    return {"breaks": breaks, "findings": [], "set": "good"}


class TheCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = make_corpus.read_intent(make_corpus.INTENT)
        cls.record = make_corpus.build(cls.entries)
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

    def test_a_failing_file_lists_the_rule_it_is_named_for(self):
        for entry in self._in_set("failures"):
            with self.subTest(path=entry["path"]):
                self.assertIn(entry["rule"], entry["breaks"])

    def test_a_failing_file_is_named_for_its_rule(self):
        for entry in self._in_set("failures"):
            family, number = entry["rule"].split("-")[1:]
            stem = Path(entry["path"]).name
            with self.subTest(path=entry["path"]):
                self.assertTrue(
                    stem.startswith(f"{family.lower()}_{number}_")
                )

    def test_every_near_miss_guards_a_rule_of_the_catalogue(self):
        for entry in self._in_set("near-miss"):
            with self.subTest(path=entry["path"]):
                self.assertIn(entry["rule"], self.rules)


TABLE_FINDINGS = {
    "poor/table_bare_url.md": "MKD-BODY-004 5:10",
    "poor/table_no_alt_text.md": "MKD-BODY-003 5:10",
    "poor/table_tab.md": "MKD-FILE-003 5:6",
    "poor/table_trailing_space.md": "MKD-FILE-004 5:20",
}
TABLE_CONFORMING = (
    "good/service-catalogue.md",
    "near-miss/table_cells_that_conform.md",
)


class TheTables(unittest.TestCase):
    """No rule is about tables: each rule judges the cells."""

    @classmethod
    def setUpClass(cls):
        entries = make_corpus.read_intent(make_corpus.INTENT)
        cls.record = make_corpus.build(entries)

    def test_a_file_of_tables_that_conforms_has_no_finding(self):
        for path in TABLE_CONFORMING:
            with self.subTest(path=path):
                self.assertEqual(self.record[path]["findings"], [])

    def test_a_fault_inside_a_row_is_found_where_it_is(self):
        for path, finding in TABLE_FINDINGS.items():
            with self.subTest(path=path):
                self.assertEqual(self.record[path]["findings"], [finding])

    def test_each_file_has_a_table_and_the_fault_is_in_a_row(self):
        for path, finding in TABLE_FINDINGS.items():
            line = int(finding.rsplit(" ", 1)[1].split(":")[0])
            text = make_corpus.CORPUS.joinpath(path).read_text("utf-8")
            with self.subTest(path=path):
                self.assertTrue(text.splitlines()[line - 1].startswith("|"))
                self.assertIn("|---|", text)

    def test_no_rule_is_about_tables(self):
        texts = " ".join(
            rule.text for rule in catalogue.Catalogue.load().rules
        )
        self.assertNotIn("table", texts.lower())


class TheShapeOfTheCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = make_corpus.read_intent(make_corpus.INTENT)
        cls.record = make_corpus.build(cls.entries)

    def _in_set(self, name):
        return [entry for entry in self.entries if entry["set"] == name]

    def test_the_sets_have_the_planned_sizes(self):
        sizes = {name: len(self._in_set(name)) for name in SIZES}
        self.assertEqual(sizes, SIZES)
        self.assertEqual(len(self.entries), sum(SIZES.values()))

    def test_the_byte_level_failures_break_their_rules(self):
        for path, rule in BYTE_LEVEL.items():
            with self.subTest(path=path):
                self.assertIn(rule, self.record[path]["breaks"])

    def test_the_comfort_files_are_two_and_conform(self):
        names = sorted(path.name for path in COMFORT.glob("*.md"))
        self.assertEqual(names, ["count-lines.md", "project-guide.md"])
        factory = deadline.factory()
        orchestrator = Orchestrator(
            catalogue.Catalogue.load(), registry.all_rules(), factory
        )
        for result in orchestrator.check(sources.load(COMFORT, names)):
            with self.subTest(path=result.path):
                self.assertEqual(result.reports, ())

    def test_the_tab_and_the_trailing_space_are_in_the_bytes(self):
        tab = FAILURES.joinpath("file_003_tab_in_text.md")
        space = FAILURES.joinpath("file_004_trailing_space.md")
        self.assertIn(b"\t", tab.read_bytes())
        self.assertIn(b" \n", space.read_bytes())

    def test_the_tab_and_the_trailing_space_are_found(self):
        for rule, path in (
            ("MKD-FILE-003", "failures/file_003_tab_in_text.md"),
            ("MKD-FILE-004", "failures/file_004_trailing_space.md"),
        ):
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

    def test_the_tool_checks_clean(self):
        self.assertEqual(make_corpus.main(["--check"]), 0)

    def test_a_finding_is_a_rule_and_a_position(self):
        findings = self.record["failures/body_004_bare_url.md"]["findings"]
        self.assertEqual(len(findings), 1)
        rule, position = findings[0].split(" ")
        self.assertEqual(rule, "MKD-BODY-004")
        line, column = position.split(":")
        self.assertTrue(line.isdigit() and column.isdigit())


class TheProblemsOfARecord(unittest.TestCase):
    def test_a_conforming_file_with_a_finding_is_named(self):
        entries = [_entry("good/a.md")]
        record = {"good/a.md": _item(["MKD-X-001"])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["good/a.md"]),
            ["good/a.md should conform and breaks ['MKD-X-001']"],
        )

    def test_a_failing_file_with_other_rules_is_named(self):
        entries = [_entry("failures/f.md", breaks=["MKD-X-002"])]
        record = {"failures/f.md": _item(["MKD-X-003"])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["failures/f.md"]),
            ["failures/f.md should break ['MKD-X-002'], not ['MKD-X-003']"],
        )

    def test_a_failing_file_that_breaks_nothing_is_named(self):
        entries = [_entry("poor/p.md", breaks=["MKD-X-002"])]
        record = {"poor/p.md": _item([])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["poor/p.md"]),
            ["poor/p.md should break ['MKD-X-002'], not []"],
        )

    def test_a_list_in_another_order_with_a_repeat_is_the_same_list(self):
        entries = [_entry("legacy/l.md", breaks=["MKD-X-002", "MKD-X-001",
                                                 "MKD-X-002"])]
        record = {"legacy/l.md": _item(["MKD-X-001", "MKD-X-002"])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["legacy/l.md"]), []
        )

    def test_a_file_in_the_wrong_folder_is_named(self):
        entries = [_entry("good/a.md", set="poor", breaks=[])]
        record = {"good/a.md": _item([])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["good/a.md"]),
            ["good/a.md is not in the folder of its set"],
        )

    def test_a_file_missing_from_the_intent_is_named(self):
        self.assertEqual(
            make_corpus.problems([], {}, ["good/a.md"]),
            ["good/a.md is not in the intent"],
        )

    def test_an_entry_that_is_not_a_file_is_named(self):
        self.assertEqual(
            make_corpus.problems([_entry("good/a.md")], {}, []),
            ["good/a.md is listed and is not a file"],
        )

    def test_an_entry_listed_twice_is_named(self):
        entries = [_entry("good/a.md"), _entry("good/a.md")]
        record = {"good/a.md": _item([])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["good/a.md"]),
            ["good/a.md is listed more than once"],
        )


class TheIntentFile(unittest.TestCase):
    def _read(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "intent.json"
            path.write_bytes(text.encode("utf-8"))
            return make_corpus.read_intent(path)

    def _refused(self, text, words):
        with self.assertRaisesRegex(ValueError, words):
            self._read(text)

    def test_a_good_entry_is_read(self):
        entry = {"path": "good/a.md", "set": "good", "purpose": "x"}
        self.assertEqual(self._read(json.dumps({"files": [entry]})), [entry])

    def test_text_that_is_not_json_is_refused(self):
        self._refused("{", "not valid JSON")

    def test_bytes_that_are_not_utf8_are_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "intent.json"
            path.write_bytes(b"\xff")
            with self.assertRaisesRegex(ValueError, "not valid JSON"):
                make_corpus.read_intent(path)

    def test_a_file_that_cannot_be_read_raises_os_error(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(
            OSError
        ):
            make_corpus.read_intent(Path(folder) / "none.json")

    def test_a_document_without_a_list_of_files_is_refused(self):
        for text in ("[]", "{}", '{"files": 1}'):
            with self.subTest(text=text):
                self._refused(text, "no list of files")

    def test_an_entry_without_a_path_is_refused(self):
        for entry in (1, {}, {"path": 1}):
            with self.subTest(entry=entry):
                self._refused(json.dumps({"files": [entry]}), "no path")

    def test_an_entry_in_an_unknown_set_is_refused(self):
        entry = {"path": "x/a.md", "set": "x"}
        self._refused(json.dumps({"files": [entry]}), "x/a.md: the set")

    def test_a_failing_entry_without_a_list_of_rules_is_refused(self):
        for breaks in (None, "MKD-X-001", [1]):
            entry = {"path": "poor/a.md", "set": "poor", "breaks": breaks}
            with self.subTest(breaks=breaks):
                self._refused(
                    json.dumps({"files": [entry]}), "poor/a.md: breaks"
                )

    def test_a_conforming_entry_with_a_list_of_rules_is_refused(self):
        entry = {"path": "good/a.md", "set": "good", "breaks": []}
        self._refused(json.dumps({"files": [entry]}), "lists no breaks")

    def test_the_intent_of_the_corpus_is_read(self):
        self.assertTrue(make_corpus.read_intent(make_corpus.INTENT))


class TheRecordFile(unittest.TestCase):
    def _compare(self, text, written):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "expected.json"
            if written is not None:
                path.write_bytes(written.encode("utf-8"))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = make_corpus.compare(text, path)
        return code, err.getvalue()

    def test_a_record_that_matches_is_up_to_date(self):
        self.assertEqual(self._compare("{}\n", "{}\n"), (0, ""))

    def test_a_record_that_differs_is_out_of_date(self):
        code, message = self._compare("{}\n", "{ }\n")
        self.assertEqual(code, 1)
        self.assertIn("out of date", message)

    def test_a_record_that_is_missing_is_named(self):
        code, message = self._compare("{}\n", None)
        self.assertEqual(code, 1)
        self.assertIn("missing", message)

    def test_a_record_is_sorted_and_ends_with_one_line_feed(self):
        text = make_corpus.render({"b": {"x": 1}, "a": {"x": 2}})
        self.assertTrue(text.endswith("}\n"))
        self.assertFalse(text.endswith("\n\n"))
        self.assertLess(text.index('"a"'), text.index('"b"'))

    def test_the_rules_of_some_findings_are_each_named_once(self):
        self.assertEqual(
            make_corpus.rules_of(["B 2:1", "A 3:1", "B 4:1"]), ["A", "B"]
        )
        self.assertEqual(make_corpus.rules_of([]), [])


class TheMainFunction(unittest.TestCase):
    def _run(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = make_corpus.main(argv)
        return code, out.getvalue(), err.getvalue()

    def _folder(self, folder, breaks=None):
        corpus = Path(folder)
        (corpus / "good").mkdir()
        (corpus / "good" / "a.md").write_bytes(b"# Title\n")
        entry = {"path": "good/a.md", "set": "good", "purpose": "x"}
        (corpus / "intent.json").write_bytes(
            json.dumps({"files": [entry]}).encode("utf-8")
        )
        return corpus

    def _patched(self, corpus):
        return mock.patch.multiple(
            make_corpus,
            CORPUS=corpus,
            INTENT=corpus / "intent.json",
            EXPECTED=corpus / "expected.json",
        )

    def test_a_run_writes_the_record_and_a_check_then_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            with self._patched(corpus):
                self.assertEqual(self._run([]), (0, "1 files recorded\n", ""))
                self.assertEqual(self._run(["--check"]), (0, "", ""))
            written = json.loads((corpus / "expected.json").read_bytes())
            self.assertEqual(written["good/a.md"]["breaks"], [])

    def test_a_check_fails_when_the_record_is_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            with self._patched(corpus):
                code, _, err = self._run(["--check"])
            self.assertEqual(code, 1)
            self.assertIn("missing", err)
            self.assertFalse((corpus / "expected.json").exists())

    def test_a_conflict_is_reported_and_nothing_is_written(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            (corpus / "good" / "a.md").write_bytes(b"no title\n")
            with self._patched(corpus):
                code, out, err = self._run([])
            self.assertEqual((code, out), (1, ""))
            self.assertIn("good/a.md should conform", err)
            self.assertFalse((corpus / "expected.json").exists())

    def test_an_intent_that_cannot_be_used_exits_with_two(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            (corpus / "intent.json").write_bytes(b"{")
            with self._patched(corpus):
                code, _, err = self._run([])
            self.assertEqual(code, 2)
            self.assertIn("make_corpus: the intent", err)

    def test_a_listed_file_that_is_missing_exits_with_two(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            (corpus / "good" / "a.md").unlink()
            with self._patched(corpus):
                code, _, err = self._run([])
            self.assertEqual(code, 2)
            self.assertIn("a.md", err)

    def test_a_checker_that_did_not_run_exits_with_two(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            error = DidNotRunError("rule failed")
            with self._patched(corpus), mock.patch.object(
                make_corpus, "run_checker", side_effect=error
            ):
                code, _, err = self._run([])
            self.assertEqual(code, 2)
            self.assertIn("rule failed", err)

    def test_an_unreadable_file_is_an_input_error(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            error = InputError("good/a.md cannot be read")
            with self._patched(corpus), mock.patch.object(
                make_corpus, "run_checker", side_effect=error
            ):
                code = self._run([])[0]
            self.assertEqual(code, 2)
