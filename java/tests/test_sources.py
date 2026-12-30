# python-kind: test
"""Reading the input files (C-1)."""

import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from javacheck import deadline, exits, sources

OK = b"class A {}\n"


class WithFolder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def write(self, name: str, data: bytes = OK) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def paths(self, names: list[str]) -> list[str]:
        return [source.path for source in sources.load(self.root, names)]


class TheLoading(WithFolder):
    """Tests of the loading."""

    def test_a_file_is_read_with_its_bytes_and_its_parse(self):
        data = b"// java-kind: library\nclass A {}\n"
        self.write("A.java", data)
        (source,) = sources.load(self.root, ["A.java"])
        self.assertEqual(source.path, "A.java")
        self.assertEqual(source.data, data)
        self.assertEqual(source.profile, "library")
        self.assertEqual(source.parsed.state, "parsed")
        self.assertIsNotNone(source.parsed.unit)

    def test_the_path_is_relative_with_slashes(self):
        self.write("com/example/A.java")
        self.assertEqual(
            self.paths(["com/example/A.java"]), ["com/example/A.java"]
        )

    def test_the_files_are_sorted_by_path_in_byte_order(self):
        for name in (
            "b.java",
            "B.java",
            "a.java",
            "\u00e9.java",
            "z/a.java",
            "Z.java",
        ):
            self.write(name)
        self.assertEqual(
            self.paths(
                [
                    "z/a.java",
                    "\u00e9.java",
                    "b.java",
                    "a.java",
                    "Z.java",
                    "B.java",
                ]
            ),
            [
                "B.java",
                "Z.java",
                "a.java",
                "b.java",
                "z/a.java",
                "\u00e9.java",
            ],
        )

    def test_the_order_of_the_names_does_not_change_the_result(self):
        for name in ("a.java", "b.java", "c.java"):
            self.write(name)
        self.assertEqual(
            self.paths(["c.java", "a.java", "b.java"]),
            self.paths(["b.java", "c.java", "a.java"]),
        )

    def test_a_file_named_twice_is_read_once(self):
        self.write("a.java")
        with mock.patch.object(
            Path, "read_bytes", autospec=True, side_effect=Path.read_bytes
        ) as reader:
            found = self.paths(["a.java", "./a.java", "sub/../a.java"])
        self.assertEqual(found, ["a.java"])
        self.assertEqual(reader.call_count, 1)

    def test_an_absolute_name_inside_the_root_is_accepted(self):
        self.write("a.java")
        self.assertEqual(self.paths([str(self.root / "a.java")]), ["a.java"])

    def test_no_names_give_no_sources(self):
        self.assertEqual(sources.load(self.root, []), ())

    def test_bytes_that_are_not_text_are_still_a_source(self):
        self.write("a.java", b"\xff\xfe\x00")
        (source,) = sources.load(self.root, ["a.java"])
        self.assertEqual(source.text, "")
        self.assertEqual(source.lines, ())
        self.assertEqual(source.parsed.state, "not-utf8")

    def test_a_file_that_does_not_parse_is_still_a_source(self):
        self.write("a.java", b"class {{{\n")
        (source,) = sources.load(self.root, ["a.java"])
        self.assertEqual(source.parsed.state, "not-parsed")


class TheTimeLimit(WithFolder):
    """Tests of the time limit."""

    def test_a_file_that_parses_in_time_is_read(self):
        self.write("a.java")
        found = sources.load(
            self.root, ["a.java"], deadline.factory(lambda: 0)
        )
        self.assertEqual(len(found), 1)

    def test_a_file_that_takes_too_long_to_parse_is_refused(self):
        self.write("a.java")
        ticks = iter([0, 5_000_000_001])
        with self.assertRaises(deadline.TimeLimitError):
            sources.load(
                self.root, ["a.java"], deadline.factory(lambda: next(ticks))
            )

    def test_a_time_limit_in_the_parser_is_not_a_parser_fault(self):
        self.write("a.java")
        error = deadline.TimeLimitError("a.java took too long")
        with (
            mock.patch("javacheck.syntax.parse.parse", side_effect=error),
            self.assertRaises(deadline.TimeLimitError) as caught,
        ):
            sources.load(self.root, ["a.java"])
        self.assertIs(caught.exception, error)

    def test_the_parser_polls_the_deadline(self):
        body = b"class A {\n" + b"int a;\n" * 400 + b"}\n"
        self.write("a.java", body)
        calls = []

        def clock() -> int:
            calls.append(1)
            return len(calls) * 10_000_000_000

        with self.assertRaises(deadline.TimeLimitError) as caught:
            sources.load(self.root, ["a.java"], deadline.factory(clock))
        self.assertIn("parsing", str(caught.exception))

    def test_each_file_has_its_own_deadline(self):
        self.write("a.java")
        self.write("b.java")
        made = []

        def clock() -> int:
            made.append(1)
            return 0

        sources.load(
            self.root, ["a.java", "b.java", "a.java"], deadline.factory(clock)
        )
        self.assertEqual(len(made), 4)


class TheInputErrors(WithFolder):
    """Tests of the input errors."""

    def _refused(self, name: str) -> str:
        with self.assertRaises(sources.InputError) as caught:
            sources.load(self.root, [name])
        return str(caught.exception)

    def test_a_missing_file(self):
        self.assertEqual(
            self._refused("nope.java"), "nope.java is missing or is not a file"
        )

    def test_a_folder_is_not_a_file(self):
        (self.root / "dir").mkdir()
        self.assertEqual(
            self._refused("dir"), "dir is missing or is not a file"
        )
        self.assertEqual(self._refused(""), " is missing or is not a file")

    def test_a_name_outside_the_root(self):
        with tempfile.TemporaryDirectory() as other:
            outside = Path(other) / "x.java"
            outside.write_bytes(OK)
            self.assertEqual(
                self._refused(str(outside)), f"{outside} is outside the root"
            )
            parent = "../" + outside.parent.name
            self.assertEqual(
                self._refused(parent), f"{parent} is outside the root"
            )

    def test_a_link_that_leaves_the_root(self):
        with tempfile.TemporaryDirectory() as other:
            target = Path(other) / "x.java"
            target.write_bytes(OK)
            os.symlink(target, self.root / "link.java")
            self.assertEqual(
                self._refused("link.java"), "link.java is outside the root"
            )

    def test_a_link_loop_is_outside_the_root_on_every_python(self):
        with mock.patch.object(Path, "resolve", side_effect=RuntimeError):
            self.assertEqual(
                self._refused("loop.java"), "loop.java is outside the root"
            )

    def test_a_parser_that_raises_is_a_did_not_run(self):
        self.write("a.java")
        with (
            mock.patch(
                "javacheck.syntax.parse.parse", side_effect=IndexError("text")
            ),
            self.assertRaises(exits.DidNotRunError) as caught,
        ):
            sources.load(self.root, ["a.java"])
        self.assertEqual(
            caught.exception.reason, "the parser failed on a.java (IndexError)"
        )

    def test_a_link_inside_the_root_is_read_at_its_target(self):
        self.write("Real.java")
        os.symlink(self.root / "Real.java", self.root / "link.java")
        self.assertEqual(self.paths(["link.java"]), ["Real.java"])

    def test_a_link_and_its_target_are_judged_once(self):
        self.write("Real.java")
        os.symlink(self.root / "Real.java", self.root / "link.java")
        self.assertEqual(self.paths(["link.java", "Real.java"]), ["Real.java"])

    def test_a_name_with_a_null_byte(self):
        self.assertEqual(
            self._refused("a\x00.java"), "a\x00.java is outside the root"
        )

    def test_a_name_that_is_too_long_for_the_system(self):
        name = "a" * 300 + ".java"
        self.assertEqual(self._refused(name), f"{name} cannot be read")

    def test_a_file_that_cannot_be_read(self):
        self.write("a.java")
        with mock.patch.object(Path, "read_bytes", side_effect=OSError):
            self.assertEqual(self._refused("a.java"), "a.java cannot be read")

    def test_one_bad_name_stops_the_load(self):
        self.write("a.java")
        with self.assertRaises(sources.InputError):
            sources.load(self.root, ["a.java", "nope.java"])


class TheSource(WithFolder):
    """Tests of the source."""

    def _lines(self, data: bytes) -> tuple[str, ...]:
        self.write("a.java", data)
        (source,) = sources.load(self.root, ["a.java"])
        return source.lines

    def test_the_lines_have_no_line_endings(self):
        self.assertEqual(self._lines(b"a\nb\n"), ("a", "b"))
        self.assertEqual(self._lines(b"a\r\nb\r\n"), ("a", "b"))
        self.assertEqual(self._lines(b"a\rb"), ("a", "b"))

    def test_the_text_keeps_its_carriage_returns(self):
        self.write("a.java", b"a\r\nb\n")
        (source,) = sources.load(self.root, ["a.java"])
        self.assertEqual(source.text, "a\r\nb\n")

    def test_the_form_feed_and_next_line_do_not_end_a_line(self):
        self.assertEqual(
            self._lines("a\x0cb\u0085c\u2028d\n".encode()),
            ("a\x0cb\u0085c\u2028d",),
        )

    def test_a_last_line_without_an_ending_is_a_line(self):
        self.assertEqual(self._lines(b"a\nb"), ("a", "b"))

    def test_blank_lines_are_lines(self):
        self.assertEqual(self._lines(b"a\n\nb\n\n"), ("a", "", "b", ""))

    def test_an_empty_file_has_no_lines(self):
        self.assertEqual(self._lines(b""), ())

    def test_a_byte_order_mark_is_not_in_the_first_line(self):
        self.assertEqual(self._lines(b"\xef\xbb\xbfa\n"), ("a",))

    def test_the_profile_is_none_without_a_declaration(self):
        self.write("a.java")
        (source,) = sources.load(self.root, ["a.java"])
        self.assertIsNone(source.profile)

    def test_a_source_does_not_change(self):
        self.write("a.java")
        (source,) = sources.load(self.root, ["a.java"])
        with self.assertRaises(AttributeError):
            source.path = "b.java"
