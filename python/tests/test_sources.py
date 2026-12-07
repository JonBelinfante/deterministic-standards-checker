# python-kind: test
"""Reading the input files (C-1)."""

import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from pythoncheck import deadline, sources


class WithFolder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def write(self, name: str, data: bytes = b"x = 1\n") -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def paths(self, names: list[object]) -> list[object]:
        return [source.path for source in sources.load(self.root, names)]


class TheLoading(WithFolder):
    """Tests of the loading."""

    def test_a_file_is_read_with_its_bytes_and_its_parse(self):
        self.write("a.py", b"# python-kind: script\nx = 1\n")
        (source,) = sources.load(self.root, ["a.py"])
        self.assertEqual(source.path, "a.py")
        self.assertEqual(source.data, b"# python-kind: script\nx = 1\n")
        self.assertEqual(source.profile, "script")
        self.assertIsNotNone(source.parsed.module)

    def test_the_path_is_relative_with_slashes(self):
        self.write("pkg/sub/a.py")
        self.assertEqual(self.paths(["pkg/sub/a.py"]), ["pkg/sub/a.py"])

    def test_the_files_are_sorted_by_path_in_byte_order(self):
        for name in ("b.py", "B.py", "a.py", "é.py", "z/a.py", "Z.py"):
            self.write(name)
        self.assertEqual(
            self.paths(["z/a.py", "é.py", "b.py", "a.py", "Z.py",
                        "B.py"]),
            ["B.py", "Z.py", "a.py", "b.py", "z/a.py", "é.py"],
        )

    def test_the_order_of_the_names_does_not_change_the_result(self):
        for name in ("a.py", "b.py", "c.py"):
            self.write(name)
        self.assertEqual(self.paths(["c.py", "a.py", "b.py"]),
                         self.paths(["b.py", "c.py", "a.py"]))

    def test_a_file_named_twice_is_read_once(self):
        self.write("a.py")
        with mock.patch.object(
            Path, "read_bytes", autospec=True, side_effect=Path.read_bytes
        ) as reader:
            found = self.paths(["a.py", "./a.py", "sub/../a.py"])
        self.assertEqual(found, ["a.py"])
        self.assertEqual(reader.call_count, 1)

    def test_an_absolute_name_inside_the_root_is_accepted(self):
        self.write("a.py")
        self.assertEqual(self.paths([str(self.root / "a.py")]), ["a.py"])

    def test_no_names_give_no_sources(self):
        self.assertEqual(sources.load(self.root, []), ())

    def test_bytes_that_are_not_text_are_still_a_source(self):
        self.write("a.py", b"\xff\xfe\x00")
        (source,) = sources.load(self.root, ["a.py"])
        self.assertEqual(source.text, "")
        self.assertFalse(source.parsed.decoded.valid)


class TheTimeLimit(WithFolder):
    """Tests of the time limit."""

    def test_a_file_that_parses_in_time_is_read(self):
        self.write("a.py")
        found = sources.load(self.root, ["a.py"],
                             deadline.factory(lambda: 0))
        self.assertEqual(len(found), 1)

    def test_a_file_that_takes_too_long_to_parse_is_refused(self):
        self.write("a.py")
        ticks = iter([0, 5_000_000_001])
        with self.assertRaises(deadline.TimeLimitError):
            sources.load(self.root, ["a.py"],
                         deadline.factory(lambda: next(ticks)))

    def test_each_file_has_its_own_deadline(self):
        self.write("a.py")
        self.write("b.py")
        made = []

        def clock() -> int:
            made.append(1)
            return 0

        sources.load(self.root, ["a.py", "b.py", "a.py"],
                     deadline.factory(clock))
        self.assertEqual(len(made), 4)


class TheInputErrors(WithFolder):
    """Tests of the input errors."""

    def _refused(self, name: str) -> str:
        with self.assertRaises(sources.InputError) as caught:
            sources.load(self.root, [name])
        return str(caught.exception)

    def test_a_missing_file(self):
        self.assertEqual(self._refused("nope.py"),
                         "nope.py is missing or is not a file")

    def test_a_folder_is_not_a_file(self):
        (self.root / "dir").mkdir()
        self.assertEqual(self._refused("dir"),
                         "dir is missing or is not a file")
        self.assertEqual(self._refused(""), " is missing or is not a file")

    def test_a_name_outside_the_root(self):
        with tempfile.TemporaryDirectory() as other:
            outside = Path(other) / "x.py"
            outside.write_bytes(b"x = 1\n")
            self.assertEqual(self._refused(str(outside)),
                             f"{outside} is outside the root")
            self.assertEqual(self._refused("../" + outside.parent.name),
                             f"../{outside.parent.name} is outside the root")

    def test_a_link_that_leaves_the_root(self):
        with tempfile.TemporaryDirectory() as other:
            target = Path(other) / "x.py"
            target.write_bytes(b"x = 1\n")
            os.symlink(target, self.root / "link.py")
            self.assertEqual(self._refused("link.py"),
                             "link.py is outside the root")

    def test_a_link_inside_the_root_is_read_at_its_target(self):
        self.write("real.py")
        os.symlink(self.root / "real.py", self.root / "link.py")
        self.assertEqual(self.paths(["link.py"]), ["real.py"])

    def test_a_name_with_a_null_byte(self):
        self.assertEqual(self._refused("a\x00.py"),
                         "a\x00.py is outside the root")

    def test_a_name_that_is_too_long_for_the_system(self):
        name = "a" * 300 + ".py"
        self.assertEqual(self._refused(name), f"{name} cannot be read")

    def test_a_file_that_cannot_be_read(self):
        self.write("a.py")
        with mock.patch.object(Path, "read_bytes", side_effect=OSError):
            self.assertEqual(self._refused("a.py"), "a.py cannot be read")

    def test_one_bad_name_stops_the_load(self):
        self.write("a.py")
        with self.assertRaises(sources.InputError):
            sources.load(self.root, ["a.py", "nope.py"])


class TheSource(WithFolder):
    """Tests of the source."""

    def _lines(self, data: bytes) -> tuple[object, ...]:
        self.write("a.py", data)
        (source,) = sources.load(self.root, ["a.py"])
        return source.lines

    def test_the_lines_have_no_line_endings(self):
        self.assertEqual(self._lines(b"a\nb\n"), ("a", "b"))
        self.assertEqual(self._lines(b"a\r\nb\r\n"), ("a", "b"))
        self.assertEqual(self._lines(b"a\rb"), ("a", "b"))

    def test_a_last_line_without_an_ending_is_a_line(self):
        self.assertEqual(self._lines(b"a\nb"), ("a", "b"))

    def test_blank_lines_are_lines(self):
        self.assertEqual(self._lines(b"a\n\nb\n\n"), ("a", "", "b", ""))

    def test_an_empty_file_has_no_lines(self):
        self.assertEqual(self._lines(b""), ())

    def test_the_profile_is_none_without_a_declaration(self):
        self.write("a.py", b"x = 1\n")
        (source,) = sources.load(self.root, ["a.py"])
        self.assertIsNone(source.profile)

    def test_a_source_does_not_change(self):
        self.write("a.py")
        (source,) = sources.load(self.root, ["a.py"])
        with self.assertRaises(AttributeError):
            source.path = "b.py"
