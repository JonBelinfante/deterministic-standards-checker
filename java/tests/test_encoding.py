# python-kind: test
"""Encoding and line ends (A-4; PRD AC4): every fault is a verdict.

A byte order mark, CR, LF and CR LF line ends, a lone CR, a null byte,
a control character, a bidirectional character, bytes that are not
UTF-8, a missing final newline and an empty file are each judged, in
both output formats. None of them raises, none gives exit 2 or 3, and
the same bytes give the same output every time. The positions are those
of the standard's section "How findings are reported". The bytes of a
file are never printed back.
"""

import io
import json
from pathlib import Path
import tempfile
import unittest

from javacheck import catalogue, cli, config
from javacheck.rules import registry

NAME = "com/example/Tiny.java"
CLEAN = (
    b"// java-kind: library\n"
    b"\n"
    b"package com.example;\n"
    b"\n"
    b"/**\n"
    b" * A holder of one number.\n"
    b" */\n"
    b"public final class Tiny {\n"
    b"  private final int size;\n"
    b"\n"
    b"  /**\n"
    b"   * Makes it.\n"
    b"   *\n"
    b"   * @param size the size\n"
    b"   */\n"
    b"  public Tiny(int size) {\n"
    b"    this.size = size;\n"
    b"  }\n"
    b"\n"
    b"  /**\n"
    b"   * Gives it.\n"
    b"   *\n"
    b"   * @return the size\n"
    b"   */\n"
    b"  public int getSize() {\n"
    b"    return size;\n"
    b"  }\n"
    b"}\n"
)
LINES = 28
BOM = b"\xef\xbb\xbf"
FORMATS = ("json", "text")
FAILS = {
    "json": '"result": "does-not-conform"',
    "text": "does not conform to the Java standard, version 1",
}
DATA = catalogue.Catalogue.load()
RULES = registry.all_rules(config.Thresholds())


def _edit(old: bytes, new: bytes) -> bytes:
    assert old in CLEAN
    return CLEAN.replace(old, new)


def _in_comment(piece: bytes) -> bytes:
    return _edit(b"Gives it.", b"Gives" + piece + b"it.")


def _in_other_comment(piece: bytes) -> bytes:
    return _edit(b"Makes it.", b"Makes" + piece + b"it.")


def _in_code(piece: bytes) -> bytes:
    return _edit(b"this.size = size;", piece + b" this.size = size;")


def _indented_by_tab(data: bytes) -> bytes:
    return data.replace(b"    this.size", b"\tthis.size")


def _run(data: bytes, output_format: str) -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / NAME
        target.parent.mkdir(parents=True)
        target.write_bytes(data)
        out, err = io.StringIO(), io.StringIO()
        argv = ["check", "--root", folder, "--format", output_format, NAME]
        code = cli.main(argv, data=DATA, rules=RULES, out=out, err=err)
    return code, out.getvalue(), err.getvalue()


def _found(data: bytes) -> list[tuple[str, int, int]]:
    # List the findings of a file as rule, line and column.
    #
    # Args:
    #     data: The bytes of the file.
    #
    # Returns:
    #     The findings in the order of the verdict. The run must give
    #     exit
    #     0 or 1 and nothing on standard error.
    code, out, err = _run(data, "json")
    assert code in (0, 1), (code, err)
    assert err == ""
    items = json.loads(out)["files"][0]["findings"]
    return [
        (item["rule"], item["location"]["line"], item["location"]["column"])
        for item in items
    ]


def _rules(data: bytes) -> list[str]:
    return [rule for rule, _, _ in _found(data)]


def _without(data: bytes, rule: str) -> list[tuple[str, int, int]]:
    return [item for item in _found(data) if item[0] != rule]


class TheCleanFile(unittest.TestCase):
    def test_the_clean_file_conforms_in_both_formats(self):
        self.assertEqual(_found(CLEAN), [])
        code, out, err = _run(CLEAN, "text")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("conforms to the Java standard, version 1", out)


class TheByteOrderMark(unittest.TestCase):
    def test_a_byte_order_mark_is_one_finding_at_the_start(self):
        self.assertEqual(_found(BOM + CLEAN), [("JAV-LAY-001", 1, 1)])

    def test_the_mark_is_not_a_column_of_the_first_line(self):
        crlf = BOM + CLEAN.replace(b"\n", b"\r\n")
        plain = CLEAN.replace(b"\n", b"\r\n")
        self.assertEqual(_found(crlf)[1:], _found(plain))

    def test_the_mark_changes_no_other_position(self):
        data = _indented_by_tab(CLEAN)
        self.assertEqual(
            _without(BOM + data, "JAV-LAY-001"), [("JAV-LAY-003", 17, 1)]
        )

    def test_two_marks_are_one_finding_and_a_file_that_does_not_parse(self):
        self.assertEqual(
            _found(BOM + BOM + CLEAN),
            [("JAV-LAY-001", 1, 1), ("JAV-STRUCT-001", 1, 1)],
        )

    def test_a_file_of_only_the_mark_is_judged(self):
        self.assertEqual(
            _rules(BOM),
            [
                "JAV-LAY-001",
                "JAV-STRUCT-003",
                "JAV-STRUCT-006",
                "JAV-STRUCT-007",
            ],
        )

    def test_the_escape_of_the_mark_in_a_string_is_not_a_mark(self):
        data = _in_code(b'String s = "\\ufeff";')
        self.assertNotIn("JAV-LAY-001", _rules(data))


class TheLineEnds(unittest.TestCase):
    def test_every_crlf_is_a_finding_at_the_cr_of_its_line(self):
        found = _found(CLEAN.replace(b"\n", b"\r\n"))
        self.assertEqual({rule for rule, _, _ in found}, {"JAV-LAY-002"})
        self.assertEqual(
            [line for _, line, _ in found], list(range(1, LINES + 1))
        )
        self.assertEqual(found[0], ("JAV-LAY-002", 1, 22))
        self.assertEqual(found[-1], ("JAV-LAY-002", LINES, 2))

    def test_every_lone_cr_is_a_line_end_too(self):
        crlf = _found(CLEAN.replace(b"\n", b"\r\n"))
        self.assertEqual(_found(CLEAN.replace(b"\n", b"\r")), crlf)

    def test_a_cr_in_the_middle_of_a_line_is_one_finding(self):
        data = _in_comment(b"\r")
        self.assertEqual(_found(data), [("JAV-LAY-002", 21, 11)])

    def test_a_mixture_is_judged_line_by_line(self):
        data = _edit(b"Gives it.\n", b"Gives it.\r\n")
        data = data.replace(b"Makes it.\n", b"Makes it.\r")
        self.assertEqual(
            _found(data), [("JAV-LAY-002", 12, 15), ("JAV-LAY-002", 21, 15)]
        )

    def test_a_cr_followed_by_a_crlf_is_two_line_ends(self):
        data = _edit(b"Gives it.\n", b"Gives it.\r\r\n")
        self.assertEqual(
            _found(data), [("JAV-LAY-002", 21, 15), ("JAV-LAY-002", 22, 1)]
        )

    def test_a_final_crlf_is_a_final_newline_and_one_finding(self):
        data = CLEAN[:-1] + b"\r\n"
        self.assertEqual(_found(data), [("JAV-LAY-002", LINES, 2)])

    def test_line_numbers_are_the_same_for_every_line_end(self):
        tabbed = _indented_by_tab(CLEAN)
        for end in (b"\n", b"\r\n", b"\r"):
            with self.subTest(end=end):
                data = tabbed.replace(b"\n", end)
                self.assertEqual(
                    _without(data, "JAV-LAY-002"), [("JAV-LAY-003", 17, 1)]
                )

    def test_the_other_line_separators_do_not_end_a_line(self):
        for piece in ("\u2028", "\u2029", "\u0085", "\x0b", "\x0c", "\x1c"):
            with self.subTest(piece=repr(piece)):
                data = _indented_by_tab(
                    _in_other_comment(piece.encode("utf-8"))
                )
                found = _without(data, "JAV-LAY-006")
                self.assertEqual(found, [("JAV-LAY-003", 17, 1)])


class TheControlCharacters(unittest.TestCase):
    def test_a_null_byte_in_a_comment_is_one_finding(self):
        self.assertEqual(
            _found(_in_comment(b"\x00")), [("JAV-LAY-006", 21, 11)]
        )

    def test_a_null_byte_in_a_string_is_one_finding_of_its_own(self):
        found = _found(_in_code(b'String s = "a\x00b";'))
        self.assertIn(("JAV-LAY-006", 17, 18), found)
        self.assertNotIn("JAV-STRUCT-001", [rule for rule, _, _ in found])

    def test_a_null_byte_in_code_is_a_file_that_does_not_parse(self):
        data = _edit(b"return size;", b"return size;\x00")
        self.assertEqual(_found(data), [("JAV-STRUCT-001", 1, 1)])

    def test_each_kind_of_control_character_in_a_comment(self):
        for piece in (
            b"\x01",
            b"\x1f",
            b"\x7f",
            "\u0085".encode("utf-8"),
            "\u009f".encode("utf-8"),
            b"\x0c",
        ):
            with self.subTest(piece=piece):
                self.assertEqual(
                    _found(_in_comment(piece)), [("JAV-LAY-006", 21, 11)]
                )

    def test_a_form_feed_at_the_end_of_a_line_is_two_findings(self):
        data = _edit(b"Gives it.\n", b"Gives it.\x0c\n")
        self.assertEqual(
            _found(data), [("JAV-LAY-004", 21, 15), ("JAV-LAY-006", 21, 15)]
        )

    def test_a_control_character_in_code_is_a_file_that_does_not_parse(self):
        for piece in (b"\x01", b"\x7f", "\u0085".encode("utf-8")):
            with self.subTest(piece=piece):
                data = _edit(b"return size;", b"return size;" + piece)
                self.assertEqual(_found(data), [("JAV-STRUCT-001", 1, 1)])

    def test_a_bidirectional_character_in_a_comment_or_string(self):
        for piece in ("\u202a", "\u202e", "\u2066", "\u2069"):
            with self.subTest(piece=repr(piece)):
                data = _in_comment(piece.encode("utf-8"))
                self.assertEqual(_found(data), [("JAV-LAY-006", 21, 11)])
                text = f'String s = "a{piece}b";'.encode("utf-8")
                found = _found(_in_code(text))
                self.assertIn(("JAV-LAY-006", 17, 18), found)

    def test_a_bidirectional_character_in_code_does_not_parse(self):
        data = _in_code("int a\u202eb = 1;".encode("utf-8"))
        self.assertEqual(_found(data), [("JAV-STRUCT-001", 1, 1)])

    def test_the_characters_next_to_the_bidirectional_ones_are_no_finding(
        self,
    ):
        for piece in ("\u2029", "\u202f", "\u2065", "\u206a", "\u00a0"):
            with self.subTest(piece=repr(piece)):
                data = _in_comment(piece.encode("utf-8"))
                self.assertNotIn("JAV-LAY-006", _rules(data))

    def test_a_tab_is_not_a_control_finding(self):
        self.assertEqual(
            _found(_indented_by_tab(CLEAN)), [("JAV-LAY-003", 17, 1)]
        )


NOT_UTF8 = {
    "a lone latin-1 byte": b"\xe9",
    "a cut sequence in the middle": b"\xc3(",
    "an overlong form": b"\xc0\xaf",
    "a surrogate": b"\xed\xa0\x80",
    "above the last code point": b"\xf4\x90\x80\x80",
    "two bad bytes": b"\xff\xfe",
    "a stray continuation byte": b"\x80",
}


class TheBytesThatAreNotUtf8(unittest.TestCase):
    def test_each_case_is_one_finding_at_the_start(self):
        for label, piece in NOT_UTF8.items():
            with self.subTest(case=label):
                data = _in_comment(piece)
                self.assertEqual(_found(data), [("JAV-LAY-001", 1, 1)])

    def test_a_cut_sequence_at_the_end_of_the_file(self):
        self.assertEqual(_found(CLEAN[:-1] + b"\xc3"), [("JAV-LAY-001", 1, 1)])

    def test_the_bad_bytes_are_the_only_finding_of_a_file_that_is_wrong(self):
        data = _in_comment(b"\xe9") + b"}"
        self.assertEqual(_found(data), [("JAV-LAY-001", 1, 1)])
        data = _in_comment(b"\xe9").replace(b"final class", b"final")
        self.assertEqual(_found(data), [("JAV-LAY-001", 1, 1)])

    def test_the_line_ends_of_such_a_file_are_judged_on_the_bytes(self):
        # Java decision 005: LAY-001 and LAY-002 judge a file that is
        # not UTF-8, and no other rule does.
        data = _in_comment(b"\xe9").replace(b"\n", b"\r\n")
        found = _found(data)
        self.assertEqual(found[0], ("JAV-LAY-001", 1, 1))
        self.assertEqual(
            [item[:2] for item in found[1:]],
            [("JAV-LAY-002", line) for line in range(1, LINES + 1)],
        )

    def test_the_other_layout_rules_do_not_judge_such_a_file(self):
        # A tab, a form feed and a missing final newline are not judged.
        data = _indented_by_tab(_in_comment(b"\xe9\x0c"))[:-1]
        self.assertEqual(_found(data), [("JAV-LAY-001", 1, 1)])

    def test_each_bad_byte_is_one_column(self):
        # The standard counts code points and says nothing of a byte
        # that is no code point; the checker counts one column each.
        data = _in_comment(b"\xe9\xe9").replace(b"\n", b"\r\n")
        self.assertIn(("JAV-LAY-002", 21, 16), _found(data))

    def test_a_file_of_only_bad_bytes_is_judged(self):
        for data in (b"\xff", b"// java-kind: library\n\xff\n"):
            with self.subTest(data=data):
                self.assertEqual(_found(data), [("JAV-LAY-001", 1, 1)])

    def test_the_bad_bytes_are_not_printed_back(self):
        data = _in_comment(b"\xe9\xff\xfe")
        for output_format in FORMATS:
            with self.subTest(output_format=output_format):
                code, out, err = _run(data, output_format)
                self.assertEqual((code, err), (1, ""))
                for shown in ("\ufffd", "\xe9", "\xff", "\xfe", "\\xe9"):
                    self.assertNotIn(shown, out)

    def test_valid_non_ascii_text_is_not_a_finding(self):
        piece = "caf\u00e9 \u4e2d\u6587 \U0001f600".encode("utf-8")
        self.assertEqual(_found(_in_comment(piece)), [])


class TheEnds(unittest.TestCase):
    def test_no_final_newline_is_one_finding_after_the_last_character(self):
        self.assertEqual(_found(CLEAN[:-1]), [("JAV-LAY-004", LINES, 2)])

    def test_two_final_newlines_are_one_finding_on_the_empty_line(self):
        self.assertEqual(
            _found(CLEAN + b"\n"), [("JAV-LAY-004", LINES + 1, 1)]
        )

    def test_trailing_white_space_is_one_finding_at_its_first_column(self):
        data = _edit(b"Gives it.\n", b"Gives it.  \n")
        self.assertEqual(_found(data), [("JAV-LAY-004", 21, 15)])

    def test_an_empty_file_is_a_verdict_without_a_kind(self):
        self.assertEqual(
            _found(b""),
            [
                ("JAV-STRUCT-003", 1, 1),
                ("JAV-STRUCT-006", 1, 1),
                ("JAV-STRUCT-007", 1, 1),
            ],
        )

    def test_a_file_of_one_newline_is_the_same(self):
        self.assertEqual(_found(b"\n"), _found(b""))

    def test_a_file_of_only_its_kind_line_is_judged(self):
        self.assertEqual(
            _rules(b"// java-kind: library\n"),
            ["JAV-STRUCT-006", "JAV-STRUCT-007"],
        )
        self.assertEqual(
            _rules(b"// java-kind: library"),
            ["JAV-LAY-004", "JAV-STRUCT-006", "JAV-STRUCT-007"],
        )

    def test_a_kind_line_with_crlf_is_still_read(self):
        found = _found(CLEAN.replace(b"\n", b"\r\n"))
        self.assertNotIn("JAV-STRUCT-003", [rule for rule, _, _ in found])


class TheColumns(unittest.TestCase):
    def test_a_column_counts_code_points_and_not_bytes_or_units(self):
        text = 'String s = "\u00e9\U0001f600"; int x = 1\t;'
        data = _in_code(text.encode("utf-8"))
        found = _found(data)
        self.assertIn(("JAV-LAY-003", 17, 31), found)

    def test_an_escape_counts_as_the_characters_it_is_written_with(self):
        data = _in_code(b'String s = "\\u00e9"; int x = 1\t;')
        self.assertIn(("JAV-LAY-003", 17, 35), _found(data))


FAULTS = {
    "a byte order mark": BOM + CLEAN,
    "CR LF": CLEAN.replace(b"\n", b"\r\n"),
    "a lone CR": CLEAN.replace(b"\n", b"\r"),
    "a null byte": _in_comment(b"\x00"),
    "a null byte in code": _edit(b"return size;", b"return size;\x00"),
    "a control character": _in_comment(b"\x01"),
    "a bidirectional character": _in_comment(b"\xe2\x80\xae"),
    "bytes that are not UTF-8": _in_comment(b"\xe9"),
    "no final newline": CLEAN[:-1],
    "an empty file": b"",
    "everything at once": BOM
    + _in_comment(b"\x00\xff").replace(b"\n", b"\r\n")[:-2],
}


class EveryFaultIsAVerdict(unittest.TestCase):
    def test_each_gives_exit_1_and_a_verdict_in_both_formats(self):
        for label, data in FAULTS.items():
            for output_format in FORMATS:
                with self.subTest(fault=label, output_format=output_format):
                    code, out, err = _run(data, output_format)
                    self.assertEqual((code, err), (1, ""))
                    self.assertIn(FAILS[output_format], out)

    def test_each_gives_the_same_bytes_twice(self):
        for label, data in FAULTS.items():
            for output_format in FORMATS:
                with self.subTest(fault=label, output_format=output_format):
                    self.assertEqual(
                        _run(data, output_format), _run(data, output_format)
                    )

    def test_each_is_judged_by_all_135_rules(self):
        for label, data in FAULTS.items():
            with self.subTest(fault=label):
                result = json.loads(_run(data, "json")[1])
                self.assertEqual(result["header"]["rulesChecked"], 135)
                self.assertEqual(result["result"], "does-not-conform")
                self.assertEqual(
                    result["files"][0]["result"], "does-not-conform"
                )

    def test_the_text_and_json_formats_name_the_same_findings(self):
        for label, data in FAULTS.items():
            with self.subTest(fault=label):
                text = _run(data, "text")[1]
                for rule, line, column in _found(data):
                    self.assertIn(f"{NAME}:{line}:{column}  {rule}", text)

    def test_everything_at_once_is_the_two_judgements_of_the_bytes(self):
        found = _found(FAULTS["everything at once"])
        self.assertEqual(found[0], ("JAV-LAY-001", 1, 1))
        self.assertEqual({rule for rule, _, _ in found[1:]}, {"JAV-LAY-002"})
