# python-kind: test
"""Tests for bashcheck/sources.py.

Tests for bashcheck/sources.py: reading the declared files and
describing them once.
"""
import unittest

from bashcheck.sources import check_trail_path, InputError, SourceFile, load


def reader(files):
    """Make a reader over files held in memory.

    Args:
        files: The files, by path.

    Returns:
        The reader.
    """

    def read(name):
        try:
            return files[name]
        except KeyError:
            raise FileNotFoundError(
                2, "No such file or directory", name
            ) from None

    return read


class Loading(unittest.TestCase):
    def test_paths_are_relative_to_the_root_with_slashes(self):
        got = load(
            "/r",
            ["/r/a.sh", "/r/sub/b.sh"],
            reader({"/r/a.sh": b"a", "/r/sub/b.sh": b"b"}),
        )
        self.assertEqual([loaded.path for loaded in got], ["a.sh", "sub/b.sh"])

    def test_output_order_does_not_depend_on_input_order(self):
        files = {"/r/b.sh": b"", "/r/a.sh": b"", "/r/C.sh": b""}
        one = load("/r", ["/r/b.sh", "/r/a.sh", "/r/C.sh"], reader(files))
        two = load("/r", ["/r/C.sh", "/r/a.sh", "/r/b.sh"], reader(files))
        self.assertEqual(
            [loaded.path for loaded in one], [loaded.path for loaded in two]
        )
        self.assertEqual(
            [loaded.path for loaded in one], ["C.sh", "a.sh", "b.sh"]
        )  # byte order, not locale order

    def test_a_repeated_path_is_read_once(self):
        got = load(
            "/r",
            ["/r/a.sh", "/r/./a.sh", "/r/x/../a.sh"],
            reader({"/r/a.sh": b"", "/r/./a.sh": b"", "/r/x/../a.sh": b""}),
        )
        self.assertEqual([loaded.path for loaded in got], ["a.sh"])

    def test_no_files_is_an_error(self):
        with self.assertRaisesRegex(InputError, "no input files"):
            load("/r", [], reader({}))

    def test_a_file_outside_the_root_is_an_error(self):
        with self.assertRaisesRegex(InputError, "outside root"):
            load("/r", ["/elsewhere/a.sh"], reader({"/elsewhere/a.sh": b""}))
        with self.assertRaisesRegex(InputError, "outside root"):
            load("/r", ["/r/../a.sh"], reader({}))

    def test_a_trail_folder_that_cannot_be_looked_up_is_missing(self):
        with self.assertRaises(InputError) as caught:
            check_trail_path("a" * 5000 + "/out.trail", [])
        self.assertIn("folder does not exist", str(caught.exception))

    def test_an_empty_name_is_not_a_path(self):
        with self.assertRaisesRegex(ValueError, "no path specified"):
            load(".", [""])

    def test_the_root_itself_is_not_a_file(self):
        with self.assertRaisesRegex(InputError, "root itself"):
            load("/r", ["/r"], reader({}))

    def test_an_unreadable_file_is_an_error_that_names_it(self):
        with self.assertRaisesRegex(InputError, "cannot read a.sh"):
            load("/r", ["/r/a.sh"], reader({}))


class TheText(unittest.TestCase):
    def test_byte_order_mark_and_crlf_are_not_seen_by_the_parser(self):
        source = SourceFile("t.sh", b"\xef\xbb\xbfecho a\r\necho b\r\n")
        self.assertTrue(source.has_bom)
        self.assertEqual(source.text, "echo a\necho b\n")

    def test_lines_and_real_lines(self):
        source = SourceFile("t.sh", b"a\nb\n")
        self.assertEqual(source.lines, ["a", "b", ""])
        self.assertEqual(source.real_lines, [(1, "a"), (2, "b")])
        self.assertEqual(
            SourceFile("t.sh", b"a\nb").real_lines, [(1, "a"), (2, "b")]
        )
        self.assertEqual(SourceFile("t.sh", b"").real_lines, [])

    def test_line_starts(self):
        self.assertEqual(SourceFile("t.sh", b"ab\nc\n").line_starts, [0, 3, 5])

    def test_raw_position_is_in_bytes(self):
        source = SourceFile("t.sh", "é\nx\n".encode("utf-8"))
        self.assertEqual(source.raw_position(0), (1, 1))
        self.assertEqual(source.raw_position(3), (2, 1))
        self.assertEqual(source.raw_position(4), (2, 2))

    def test_invalid_bytes_do_not_parse(self):
        source = SourceFile("t.sh", b"echo ok\necho \xff\n")
        self.assertIsNone(source.outline)
        self.assertEqual(
            (source.parse_error.line, source.parse_error.col), (2, 6)
        )

    def test_a_parse_error_is_kept_not_raised(self):
        source = SourceFile("t.sh", b"if a; then\n  :\n")
        self.assertIsNone(source.outline)
        self.assertEqual(
            (source.parse_error.line, source.parse_error.col), (1, 1)
        )

    def test_a_good_file_has_an_outline_and_a_plan(self):
        source = SourceFile("t.sh", b"f() {\n  :\n}\n")
        self.assertIsNotNone(source.outline)
        self.assertIsNone(source.parse_error)
        self.assertIsNotNone(source.indent_plan)
        self.assertIsNone(SourceFile("t.sh", b"if\n").indent_plan)

    def test_each_fact_is_computed_once(self):
        source = SourceFile("t.sh", b"echo a\n")
        self.assertIs(source.outline, source.outline)
        self.assertIs(source.indent_plan, source.indent_plan)
