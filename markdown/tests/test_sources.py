# python-kind: test
"""Reading and parsing the input files (C-6)."""

import codecs
import os
from pathlib import Path
import tempfile
from typing import override
import unittest
from unittest import mock

from markdowncheck import deadline, sources
from markdowncheck.exits import DidNotRunError
from markdowncheck.syntax import parse, tree

TEXT = b"# Title\n"
NAME = "a.md"
OTHER = "b.md"


class _Clock:
    """A clock that moves only when a test moves it.

    Attributes:
        now: The time it gives, in nanoseconds.
    """

    def __init__(self):
        self.now = 0

    def __call__(self) -> int:
        return self.now


class _WithFolder(unittest.TestCase):
    """A test with a folder of its own.

    Attributes:
        root: The folder, which each test starts with empty.
    """

    @override
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def _write(self, name: str, data: bytes = TEXT) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def _paths(self, names: list[str]) -> list[str]:
        return [source.path for source in sources.load(self.root, names)]

    def _one(self, data: bytes) -> sources.Source:
        self._write(NAME, data)
        (source,) = sources.load(self.root, [NAME])
        return source


class TheConnectionToTheParser(_WithFolder):
    """What the parser gives for the bytes of a file."""

    def test_a_file_is_read_with_its_bytes_and_its_parse(self):
        source = self._one(TEXT)
        self.assertEqual(source.path, NAME)
        self.assertEqual(source.data, TEXT)
        self.assertEqual(source.parsed, parse.parse(TEXT))

    def test_utf_8_gives_a_document_with_its_blocks(self):
        source = self._one(TEXT)
        self.assertIsNone(source.parsed.error)
        document = source.parsed.document
        self.assertIsInstance(document, tree.Document)
        self.assertIsInstance(document.children[0], tree.Heading)

    def test_bytes_that_are_not_utf_8_are_still_a_source(self):
        source = self._one(b"# Title\n\xff\n")
        self.assertIsNone(source.parsed.document)
        self.assertEqual(source.parsed.error, parse.ENCODING)
        self.assertTrue(source.parsed.decoded.not_utf8)
        self.assertEqual((source.text, source.lines), ("", ()))

    def test_a_byte_order_mark_is_not_in_the_text(self):
        source = self._one(codecs.BOM_UTF8 + TEXT)
        self.assertTrue(source.parsed.decoded.bom)
        self.assertEqual(source.text, "# Title\n")

    def test_a_cr_lf_is_an_lf_in_the_text(self):
        source = self._one(b"one\r\ntwo\r\n")
        self.assertEqual(source.lines, ("one", "two"))

    def test_a_lone_cr_stays_in_its_line(self):
        self.assertEqual(self._one(b"one\rtwo\n").lines, ("one\rtwo",))

    def test_lines_end_at_an_lf_and_nowhere_else(self):
        line = "one\x0ctwo\x0bthree\x1cfour\x85five six seven"
        source = self._one(f"{line}\nlast\n".encode())
        self.assertEqual(source.lines, (line, "last"))

    def test_an_empty_file_has_no_lines(self):
        self.assertEqual(self._one(b"").lines, ())

    def test_a_last_line_without_an_lf_is_a_line(self):
        self.assertEqual(self._one(b"one\ntwo").lines, ("one", "two"))

    def test_a_blank_last_line_is_a_line(self):
        self.assertEqual(self._one(b"one\n\n").lines, ("one", ""))

    def test_a_parser_that_raises_stops_the_run_without_a_value(self):
        self._write(NAME)
        fault = KeyError("planted-marker")
        with (
            mock.patch.object(parse, "parse", side_effect=fault),
            self.assertRaises(DidNotRunError) as caught,
        ):
            sources.load(self.root, [NAME])
        self.assertEqual(
            caught.exception.reason, "the parser failed on a.md (KeyError)"
        )


class TheNames(_WithFolder):
    """How names become paths, and in what order."""

    def test_the_path_is_relative_with_slashes(self):
        self._write("docs/sub/a.md")
        self.assertEqual(self._paths(["docs/sub/a.md"]), ["docs/sub/a.md"])

    def test_the_files_are_sorted_by_path_in_byte_order(self):
        for name in (OTHER, "1.md", "\xe9.md", "z/a.md", "Y.md"):
            self._write(name)
        self.assertEqual(
            self._paths(["z/a.md", "\xe9.md", OTHER, "Y.md", "1.md"]),
            ["1.md", "Y.md", OTHER, "z/a.md", "\xe9.md"],
        )

    def test_the_order_of_the_names_does_not_change_the_result(self):
        for name in (NAME, OTHER, "c.md"):
            self._write(name)
        self.assertEqual(
            self._paths(["c.md", NAME, OTHER]),
            self._paths([OTHER, "c.md", NAME]),
        )

    def test_a_file_named_twice_is_read_once(self):
        self._write(NAME)
        (self.root / "link.md").symlink_to(self.root / NAME)
        with mock.patch.object(
            Path, "read_bytes", autospec=True, side_effect=Path.read_bytes
        ) as reader:
            found = self._paths([NAME, "./a.md", "link.md"])
        self.assertEqual(found, [NAME])
        self.assertEqual(reader.call_count, 1)

    def test_an_absolute_name_inside_the_root_is_accepted(self):
        self._write(NAME)
        self.assertEqual(self._paths([str(self.root / NAME)]), [NAME])

    def test_no_names_give_no_sources(self):
        self.assertEqual(sources.load(self.root, []), ())

    def test_the_suffix_is_not_looked_at(self):
        self._write("notes.txt")
        self.assertEqual(self._paths(["notes.txt"]), ["notes.txt"])


class TheFilesThatCannotBeUsed(_WithFolder):
    """The names that give an input error."""

    def _refused(self, name: str) -> str:
        with self.assertRaises(sources.InputError) as caught:
            sources.load(self.root, [name])
        return str(caught.exception)

    def test_a_missing_file(self):
        self.assertEqual(
            self._refused("no.md"), "no.md is missing or is not a file"
        )

    def test_a_name_below_a_file(self):
        self._write(NAME)
        self.assertEqual(
            self._refused("a.md/b.md"), "a.md/b.md is missing or is not a file"
        )

    def test_a_folder(self):
        (self.root / "folder").mkdir()
        self.assertEqual(
            self._refused("folder"), "folder is missing or is not a file"
        )

    def test_a_named_pipe_is_not_opened(self):
        os.mkfifo(self.root / "pipe.md")
        self.assertEqual(
            self._refused("pipe.md"), "pipe.md is missing or is not a file"
        )

    def test_a_name_outside_the_root(self):
        inner = self.root / "inner"
        inner.mkdir()
        self._write("out.md")
        name = str(self.root / "out.md")
        with self.assertRaisesRegex(sources.InputError, "is outside the root"):
            sources.load(inner, [name])

    def test_a_link_that_leads_outside_the_root(self):
        inner = self.root / "inner"
        inner.mkdir()
        self._write("out.md")
        (inner / "link.md").symlink_to(self.root / "out.md")
        with self.assertRaisesRegex(sources.InputError, "is outside the root"):
            sources.load(inner, ["link.md"])

    def test_a_name_with_a_null_character(self):
        self.assertIn("is outside the root", self._refused("a\0.md"))

    def test_a_loop_of_links(self):
        (self.root / "loop.md").symlink_to(self.root / "loop.md")
        self.assertEqual(self._refused("loop.md"), "loop.md cannot be read")

    def test_a_loop_of_links_that_resolving_raises_for(self):
        real = Path.resolve

        def resolve(path: Path, *, strict: bool = False) -> Path:
            if path.name == NAME:
                raise RuntimeError("Symlink loop")
            return real(path, strict=strict)

        with mock.patch.object(Path, "resolve", resolve):
            self.assertEqual(self._refused(NAME), "a.md cannot be read")

    def test_a_file_that_cannot_be_looked_at(self):
        self._write(NAME)
        with (
            mock.patch.object(Path, "resolve", lambda path: path),
            mock.patch.object(Path, "stat", side_effect=PermissionError),
        ):
            self.assertEqual(self._refused(NAME), "a.md cannot be read")

    def test_a_file_that_cannot_be_read(self):
        self._write(NAME)
        with mock.patch.object(Path, "read_bytes", side_effect=OSError):
            self.assertEqual(self._refused(NAME), "a.md cannot be read")


class TheTimeLimit(_WithFolder):
    """The limit on reading and parsing one file."""

    @override
    def setUp(self):
        super().setUp()
        self._write(NAME)
        self._write(OTHER)
        self.clock = _Clock()
        self.factory = deadline.factory(self.clock)

    def _load_taking(self, nanoseconds: int) -> tuple[sources.Source, ...]:
        real = parse.parse

        def slow(data: bytes) -> parse.Parsed:
            self.clock.now += nanoseconds
            return real(data)

        with mock.patch.object(parse, "parse", slow):
            return sources.load(self.root, [NAME, OTHER], self.factory)

    def test_a_file_that_takes_exactly_the_limit_is_read(self):
        found = self._load_taking(deadline.LIMIT_NANOSECONDS)
        self.assertEqual(len(found), 2)

    def test_a_file_that_takes_longer_to_parse_is_refused(self):
        with self.assertRaisesRegex(
            deadline.TimeLimitError, "5 seconds was reached at a.md"
        ):
            self._load_taking(deadline.LIMIT_NANOSECONDS + 1)

    def test_each_file_has_a_limit_of_its_own(self):
        self._load_taking(deadline.LIMIT_NANOSECONDS)
        self.assertEqual(self.clock.now, 2 * deadline.LIMIT_NANOSECONDS)

    def test_the_time_to_read_the_bytes_counts(self):
        real = Path.read_bytes

        def slow(path: Path) -> bytes:
            self.clock.now += deadline.LIMIT_NANOSECONDS + 1
            return real(path)

        with (
            mock.patch.object(Path, "read_bytes", slow),
            self.assertRaises(deadline.TimeLimitError),
        ):
            sources.load(self.root, [NAME], self.factory)


class ThePortableName(unittest.TestCase):
    def test_the_bytes_of_a_name_are_read_as_utf_8_whatever_the_locale(self):
        # What a process with an ASCII file system encoding is given
        # for the file name \u00e9.md.
        self.assertEqual(sources.portable_name("\udcc3\udca9.md"),
                         "\u00e9.md")

    def test_a_name_in_ascii_or_utf_8_is_unchanged(self):
        for name in ("docs/a.md", "\u00e9/\u266a.md"):
            self.assertEqual(sources.portable_name(name), name)

    def test_a_byte_that_is_not_utf_8_stays_a_lone_surrogate(self):
        self.assertEqual(sources.portable_name("\udcff.md"), "\udcff.md")

    def test_a_name_that_has_no_bytes_is_returned_as_it_is(self):
        self.assertEqual(sources.portable_name("\ud800.md"), "\ud800.md")
