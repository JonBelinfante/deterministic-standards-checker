# python-kind: test
"""The tool that records the corpus (A-2; corpus plan, section 3).

Each part of `tools/make_corpus.py` is tried on small records and on
folders made for the test, so that nothing under `corpus/` is written.
"""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from javacheck.exits import DidNotRunError
from javacheck.sources import InputError
from tools import make_corpus


def _entry(path, **fields):
    entry = {"path": path, "set": path.split("/")[0], "purpose": "x"}
    entry.update(fields)
    return entry


def _item(breaks):
    return {"breaks": breaks, "findings": [], "set": "good"}


class TheProblemsOfARecord(unittest.TestCase):
    def test_a_conforming_file_with_a_finding_is_named(self):
        entries = [_entry("good/a.java")]
        record = {"good/a.java": _item(["JAV-X-001"])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["good/a.java"]),
            ["good/a.java should conform and breaks ['JAV-X-001']"],
        )

    def test_a_failing_file_with_other_rules_is_named(self):
        entries = [_entry("failures/f.java", breaks=["JAV-X-002"])]
        record = {"failures/f.java": _item(["JAV-X-003"])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["failures/f.java"]),
            ["failures/f.java should break ['JAV-X-002'], not ['JAV-X-003']"],
        )

    def test_a_failing_file_with_an_extra_rule_is_named(self):
        entries = [_entry("failures/f.java", breaks=["JAV-X-002"])]
        record = {"failures/f.java": _item(["JAV-X-002", "JAV-X-003"])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["failures/f.java"]),
            [
                "failures/f.java should break ['JAV-X-002'], "
                "not ['JAV-X-002', 'JAV-X-003']"
            ],
        )

    def test_a_failing_file_that_breaks_nothing_is_named(self):
        entries = [_entry("poor/p.java", breaks=["JAV-X-002"])]
        record = {"poor/p.java": _item([])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["poor/p.java"]),
            ["poor/p.java should break ['JAV-X-002'], not []"],
        )

    def test_a_list_in_another_order_with_a_repeat_is_the_same_list(self):
        entries = [
            _entry(
                "legacy/l.java", breaks=["JAV-X-002", "JAV-X-001", "JAV-X-002"]
            )
        ]
        record = {"legacy/l.java": _item(["JAV-X-001", "JAV-X-002"])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["legacy/l.java"]), []
        )

    def test_a_file_in_the_wrong_folder_is_named(self):
        entries = [_entry("good/a.java", set="poor", breaks=[])]
        record = {"good/a.java": _item([])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["good/a.java"]),
            ["good/a.java is not in the folder of its set"],
        )

    def test_a_file_missing_from_the_intent_is_named(self):
        self.assertEqual(
            make_corpus.problems([], {}, ["good/a.java"]),
            ["good/a.java is not in the intent"],
        )

    def test_an_entry_that_is_not_a_file_is_named(self):
        self.assertEqual(
            make_corpus.problems([_entry("good/a.java")], {}, []),
            ["good/a.java is listed and is not a file"],
        )

    def test_an_entry_listed_twice_is_named(self):
        entries = [_entry("good/a.java"), _entry("good/a.java")]
        record = {"good/a.java": _item([])}
        self.assertEqual(
            make_corpus.problems(entries, record, ["good/a.java"]),
            ["good/a.java is listed more than once"],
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
        entry = {"path": "good/a.java", "set": "good", "purpose": "x"}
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
        with (
            tempfile.TemporaryDirectory() as folder,
            self.assertRaises(OSError),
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
        entry = {"path": "x/a.java", "set": "x"}
        self._refused(json.dumps({"files": [entry]}), "x/a.java: the set")

    def test_a_failing_entry_without_a_list_of_rules_is_refused(self):
        for breaks in (None, "JAV-X-001", [1]):
            entry = {"path": "poor/a.java", "set": "poor", "breaks": breaks}
            with self.subTest(breaks=breaks):
                self._refused(
                    json.dumps({"files": [entry]}), "poor/a.java: breaks"
                )

    def test_a_conforming_entry_with_a_list_of_rules_is_refused(self):
        entry = {"path": "good/a.java", "set": "good", "breaks": []}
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


GOOD = (
    b"// java-kind: library\n"
    b"\n"
    b"package com.example.a;\n"
    b"\n"
    b"/** A type. */\n"
    b"public final class Tally {\n"
    b"}\n"
)


class TheMainFunction(unittest.TestCase):
    def _run(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = make_corpus.main(argv)
        return code, out.getvalue(), err.getvalue()

    def _folder(self, folder):
        corpus = Path(folder)
        target = corpus / "good" / "com" / "example" / "a"
        target.mkdir(parents=True)
        (target / "Tally.java").write_bytes(GOOD)
        entry = {
            "path": "good/com/example/a/Tally.java",
            "set": "good",
            "purpose": "x",
        }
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
            self.assertEqual(
                written["good/com/example/a/Tally.java"]["breaks"], []
            )

    def test_a_check_fails_when_the_record_is_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            with self._patched(corpus):
                code, _, err = self._run(["--check"])
            self.assertEqual(code, 1)
            self.assertIn("missing", err)
            self.assertFalse((corpus / "expected.json").exists())

    def test_a_check_fails_when_the_record_is_stale(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            (corpus / "expected.json").write_bytes(b"{}\n")
            with self._patched(corpus):
                code, out, err = self._run(["--check"])
            self.assertEqual((code, out), (1, ""))
            self.assertIn("out of date", err)
            self.assertEqual((corpus / "expected.json").read_bytes(), b"{}\n")

    def test_a_conflict_is_reported_and_nothing_is_written(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            path = corpus / "good" / "com" / "example" / "a" / "Tally.java"
            path.write_bytes(GOOD.replace(b"\n}\n", b"\n}\n\n"))
            with self._patched(corpus):
                code, out, err = self._run([])
            self.assertEqual((code, out), (1, ""))
            self.assertIn("good/com/example/a/Tally.java should conform", err)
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
            (corpus / "good" / "com" / "example" / "a" / "Tally.java").unlink()
            with self._patched(corpus):
                code, _, err = self._run([])
            self.assertEqual(code, 2)
            self.assertIn("Tally.java", err)

    def test_a_checker_that_did_not_run_exits_with_two(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            error = DidNotRunError("rule failed")
            with (
                self._patched(corpus),
                mock.patch.object(
                    make_corpus, "run_checker", side_effect=error
                ),
            ):
                code, _, err = self._run([])
            self.assertEqual(code, 2)
            self.assertIn("rule failed", err)

    def test_an_unreadable_file_is_an_input_error(self):
        with tempfile.TemporaryDirectory() as folder:
            corpus = self._folder(folder)
            error = InputError("good/com/example/a/Tally.java cannot be read")
            with (
                self._patched(corpus),
                mock.patch.object(
                    make_corpus, "run_checker", side_effect=error
                ),
            ):
                code = self._run([])[0]
            self.assertEqual(code, 2)
