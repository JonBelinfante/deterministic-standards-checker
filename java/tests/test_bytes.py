# python-kind: test
"""Samples written from hexadecimal equal their `bytes.json` entries.

Every file written here is in a temporary folder. The last class checks
the flavour's own samples and corpus, and writes nothing.
"""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools import write_bytes


class _Tree(unittest.TestCase):
    """A temporary golden folder and corpus, which the tool searches."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.golden = self.root / "testdata" / "golden"
        self.corpus = self.root / "corpus"
        self.rule = self.golden / "JAV-FILE-001"
        self.rule.mkdir(parents=True)
        self.corpus.mkdir()
        patcher = mock.patch.multiple(
            write_bytes, ROOT=self.root, FOLDERS=(self.golden, self.corpus)
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def record(self, entries: object, folder: Path | None = None) -> None:
        self.raw(json.dumps(entries).encode("utf-8"), folder)

    def raw(self, data: bytes, folder: Path | None = None) -> None:
        (folder or self.rule).joinpath("bytes.json").write_bytes(data)

    def _run(self, *argv: str) -> tuple[int, str]:
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            code = write_bytes.main(list(argv))
        return code, errors.getvalue()

    def _written(self) -> None:
        self.assertEqual(self._run(), (0, ""))

    def _files(self) -> dict[str, bytes]:
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }

    def _refused(self) -> str:
        before = self._files()
        for argv in ((), ("--check",)):
            code, errors = self._run(*argv)
            self.assertEqual(code, 2)
            self.assertIn("write_bytes:", errors)
        self.assertEqual(self._files(), before)
        return errors


class Writing(_Tree):
    """The files are written from their hexadecimal."""

    def test_bytes_that_are_not_utf8(self):
        self.record({"fail/latin.java": "2320636166e90a"})
        self._written()
        written = (self.rule / "fail" / "latin.java").read_bytes()
        self.assertEqual(written, b"# caf\xe9\n")

    def test_a_byte_order_mark(self):
        self.record({"fail/mark.java": "efbbbf23204f6e650a"})
        self._written()
        written = (self.rule / "fail" / "mark.java").read_bytes()
        self.assertEqual(written, b"\xef\xbb\xbf# One\n")

    def test_carriage_returns_are_kept(self):
        self.record({"pass/returns.java": "610d0a620d63"})
        self._written()
        written = (self.rule / "pass" / "returns.java").read_bytes()
        self.assertEqual(written, b"a\r\nb\rc")

    def test_no_bytes_give_an_empty_file(self):
        self.record({"pass/empty.java": ""})
        self._written()
        self.assertEqual((self.rule / "pass" / "empty.java").read_bytes(), b"")

    def test_capital_letters_in_the_hexadecimal(self):
        self.record({"fail/high.java": "FFfe"})
        self._written()
        written = (self.rule / "fail" / "high.java").read_bytes()
        self.assertEqual(written, b"\xff\xfe")

    def test_folders_that_do_not_exist_are_made(self):
        self.record({"failures/deep/one.java": "61"}, self.corpus)
        self._written()
        path = self.corpus / "failures" / "deep" / "one.java"
        self.assertEqual(path.read_bytes(), b"a")

    def test_every_bytes_json_is_read(self):
        other = self.golden / "JAV-FILE-002"
        other.mkdir()
        self.record({"fail/one.java": "61"})
        self.record({"fail/two.java": "62"}, other)
        self.record({"failures/three.java": "63"}, self.corpus)
        self._written()
        self.assertEqual((self.rule / "fail" / "one.java").read_bytes(), b"a")
        self.assertEqual((other / "fail" / "two.java").read_bytes(), b"b")
        third = self.corpus / "failures" / "three.java"
        self.assertEqual(third.read_bytes(), b"c")

    def test_a_file_that_differs_is_replaced(self):
        self.record({"one.java": "61"})
        (self.rule / "one.java").write_bytes(b"other")
        self._written()
        self.assertEqual((self.rule / "one.java").read_bytes(), b"a")

    def test_a_second_run_changes_nothing(self):
        self.record({"one.java": "61"})
        self._written()
        once = self._files()
        self._written()
        self.assertEqual(self._files(), once)

    def test_a_file_that_no_entry_names_is_left(self):
        self.record({"one.java": "61"})
        (self.rule / "other.java").write_bytes(b"kept")
        self._written()
        self.assertEqual((self.rule / "other.java").read_bytes(), b"kept")


class NothingToDo(_Tree):
    """A tree with no entries is in order."""

    def test_no_bytes_json(self):
        self._written()
        self.assertEqual(self._run("--check"), (0, ""))
        self.assertEqual(self._files(), {})

    def test_folders_that_do_not_exist(self):
        absent = (self.root / "no-golden", self.root / "no-corpus")
        with mock.patch.object(write_bytes, "FOLDERS", absent):
            self._written()
            self.assertEqual(self._run("--check"), (0, ""))
        self.assertFalse(absent[0].exists())
        self.assertFalse(absent[1].exists())

    def test_a_bytes_json_outside_the_two_folders_is_not_read(self):
        self.record({"one.java": "61"}, self.root)
        self._written()
        self.assertFalse((self.root / "one.java").exists())


class Checking(_Tree):
    """`--check` names what differs and writes nothing."""

    def setUp(self):
        super().setUp()
        self.record({"fail/one.java": "61", "fail/two.java": "ff"})
        self._written()
        self.one = self.rule / "fail" / "one.java"
        self.two = self.rule / "fail" / "two.java"

    def test_files_that_equal_their_entries(self):
        self.assertEqual(self._run("--check"), (0, ""))

    def test_a_file_that_differs(self):
        self.one.write_bytes(b"changed")
        code, errors = self._run("--check")
        self.assertEqual(code, 1)
        self.assertEqual(
            errors,
            "write_bytes: testdata/golden/JAV-FILE-001/fail/one.java: "
            "differs from its entry\n",
        )
        self.assertEqual(self.one.read_bytes(), b"changed")

    def test_a_line_ending_that_differs(self):
        self.record({"fail/one.java": "610d0a"})
        self.one.write_bytes(b"a\n")
        self.assertEqual(self._run("--check")[0], 1)

    def test_a_file_that_is_missing(self):
        self.one.unlink()
        code, errors = self._run("--check")
        self.assertEqual(code, 1)
        self.assertIn("fail/one.java: missing", errors)
        self.assertFalse(self.one.exists())

    def test_every_file_that_differs_is_named(self):
        self.one.write_bytes(b"changed")
        self.two.unlink()
        code, errors = self._run("--check")
        self.assertEqual(code, 1)
        self.assertIn("fail/one.java: differs", errors)
        self.assertIn("fail/two.java: missing", errors)

    def test_no_content_is_printed(self):
        self.one.write_bytes(b"MARKER")
        errors = self._run("--check")[1]
        self.assertNotIn("MARKER", errors)

    def test_a_file_outside_the_flavour_is_named_in_full(self):
        self.one.unlink()
        with mock.patch.object(write_bytes, "ROOT", self.corpus):
            errors = self._run("--check")[1]
        self.assertIn(f"{self.one.as_posix()}: missing", errors)


class AMalformedFile(_Tree):
    """A `bytes.json` that cannot be read as entries exits 2."""

    def test_not_json(self):
        self.raw(b"{")
        self.assertIn("not valid JSON", self._refused())

    def test_not_utf8(self):
        self.raw(b'{"\xff": "61"}')
        self.assertIn("not valid JSON", self._refused())

    def test_nested_too_deeply(self):
        self.raw(b"[" * 100_000)
        self.assertIn("not valid JSON", self._refused())

    def test_a_list(self):
        self.record(["one.java"])
        self.assertIn("not a JSON object", self._refused())

    def test_a_key_that_appears_twice(self):
        self.raw(b'{"one.java": "61", "one.java": "62"}')
        self.assertIn("not valid JSON", self._refused())

    def test_a_folder_called_bytes_json(self):
        (self.rule / "bytes.json").mkdir()
        self._refused()


class AMalformedEntry(_Tree):
    """One bad entry means that no file is written."""

    def _bad_value(self, value: object) -> str:
        self.record({"good.java": "61", "bad.java": value})
        return self._refused()

    def test_an_odd_number_of_digits(self):
        self.assertIn("not hexadecimal", self._bad_value("616"))

    def test_a_character_that_is_no_digit(self):
        self.assertIn("not hexadecimal", self._bad_value("6g"))

    def test_a_number(self):
        self.assertIn("not a string", self._bad_value(61))

    def test_null(self):
        self.assertIn("not a string", self._bad_value(None))

    def test_a_list(self):
        self.assertIn("not a string", self._bad_value(["61"]))

    def test_a_bad_entry_in_a_later_bytes_json(self):
        self.record({"good.java": "61"})
        self.record({"bad.java": "6"}, self.corpus)
        self._refused()

    def test_a_path_that_is_a_folder(self):
        (self.rule / "fail").mkdir()
        self.record({"fail": "61"})
        self.assertIn("is not a file", self._refused())

    def test_a_path_under_a_file(self):
        (self.rule / "fail").write_bytes(b"")
        self.record({"good.java": "61", "fail/one.java": "61"})
        self.assertIn("is under a file", self._refused())

    def test_one_file_named_by_two_bytes_json(self):
        self.record({"JAV-FILE-001/one.java": "61"}, self.golden)
        self.record({"one.java": "61"})
        self.assertIn("more than one entry", self._refused())


class APathThatLeavesItsFolder(_Tree):
    """An entry names a file inside the folder of its `bytes.json`."""

    def _bad_path(self, name: str) -> str:
        self.record({"good.java": "61", name: "62"})
        return self._refused()

    def test_an_absolute_path(self):
        outside = self.root / "outside.java"
        self.assertIn("absolute", self._bad_path(outside.as_posix()))
        self.assertFalse(outside.exists())

    def test_an_absolute_path_into_its_own_folder(self):
        inside = self.rule / "inside.java"
        self.assertIn("absolute", self._bad_path(inside.as_posix()))
        self.assertFalse(inside.exists())

    def test_the_folder_above(self):
        self.assertIn("not a plain path", self._bad_path("../outside.java"))
        self.assertFalse((self.golden / "outside.java").exists())

    def test_up_from_inside(self):
        self.assertIn("not a plain path", self._bad_path("a/../../out.java"))
        self.assertFalse((self.golden / "out.java").exists())

    def test_up_and_back_in(self):
        self.assertIn("not a plain path", self._bad_path("a/../inside.java"))

    def test_only_two_dots(self):
        self.assertIn("not a plain path", self._bad_path(".."))

    def test_the_folder_itself(self):
        self.assertIn("not a plain path", self._bad_path("."))

    def test_an_empty_path(self):
        self.assertIn("not a plain path", self._bad_path(""))

    def test_a_dot_part(self):
        self.assertIn("not a plain path", self._bad_path("./one.java"))

    def test_a_doubled_slash(self):
        self.assertIn("not a plain path", self._bad_path("fail//one.java"))

    def test_a_null_character(self):
        self._bad_path("one\0.java")


class ASymbolicLink(_Tree):
    """A link is never followed, in or out of the folder."""

    def setUp(self):
        super().setUp()
        self.outside = self.root / "outside"
        self.outside.mkdir()
        (self.outside / "kept.java").write_bytes(b"kept")

    def _refused_path(self, name: str) -> None:
        self.record({name: "61"})
        self.assertIn("symbolic link", self._refused())
        self.assertEqual((self.outside / "kept.java").read_bytes(), b"kept")

    def test_a_folder_that_links_outside(self):
        (self.rule / "fail").symlink_to(self.outside)
        self._refused_path("fail/new.java")
        self.assertFalse((self.outside / "new.java").exists())

    def test_a_file_that_links_outside(self):
        (self.rule / "one.java").symlink_to(self.outside / "kept.java")
        self._refused_path("one.java")

    def test_a_link_to_a_file_that_does_not_exist(self):
        (self.rule / "one.java").symlink_to(self.outside / "new.java")
        self._refused_path("one.java")
        self.assertFalse((self.outside / "new.java").exists())

    def test_a_link_to_a_file_in_the_same_folder(self):
        (self.rule / "other.java").write_bytes(b"other")
        (self.rule / "one.java").symlink_to(self.rule / "other.java")
        self._refused_path("one.java")
        self.assertEqual((self.rule / "other.java").read_bytes(), b"other")

    def test_a_bytes_json_that_is_a_link(self):
        linked = self.outside / "linked.json"
        linked.write_text(json.dumps({"one.java": "61"}), encoding="utf-8")
        (self.rule / "bytes.json").symlink_to(linked)
        self.assertIn("symbolic link", self._refused())
        self.assertFalse((self.rule / "one.java").exists())


class TheFlavoursOwnFiles(unittest.TestCase):
    """Every sample written from hexadecimal still equals its entry."""

    def test_the_check_passes(self):
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            code = write_bytes.main(["--check"])
        self.assertEqual((code, errors.getvalue()), (0, ""))
