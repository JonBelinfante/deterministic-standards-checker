# python-kind: test
"""Bytes to text: UTF-8, the byte order mark and carriage returns.

Markdown decisions 005 and 008, standard decisions A7, C1, C2 and C7,
and PRD section 10 (AC4).
"""

import codecs
import random
import unittest

from markdowncheck.syntax.decode import Decoded, decode

BOM = codecs.BOM_UTF8


def _text(text: str, first_cr: tuple[int, int] | None = None) -> Decoded:
    return Decoded(text, False, False, first_cr)


class Utf8(unittest.TestCase):
    def test_text_with_no_fault(self):
        cases = {
            b"": "",
            b"# Title\n": "# Title\n",
            b"no final newline": "no final newline",
            b"\n\n": "\n\n",
            "é ß 漢 \U0001f600\n".encode(): "é ß 漢 \U0001f600\n",
            b"a\x00b\n": "a\x00b\n",
            b"a\tb \x0c\x0b\n": "a\tb \x0c\x0b\n",
            "a\x85b c \n".encode(): "a\x85b c \n",
            b"\xf4\x8f\xbf\xbf": "\U0010ffff",
        }
        for data, text in cases.items():
            with self.subTest(data=data):
                self.assertEqual(decode(data), _text(text))


class ByteOrderMark(unittest.TestCase):
    def test_a_mark_at_the_start_is_removed_and_flagged(self):
        found = decode(BOM + b"# Title\n")
        self.assertEqual(found, Decoded("# Title\n", True, False, None))

    def test_a_file_of_the_mark_alone_is_empty(self):
        self.assertEqual(decode(BOM), Decoded("", True, False, None))

    def test_only_one_mark_is_removed(self):
        found = decode(BOM + BOM + b"a")
        self.assertEqual(found, Decoded("﻿a", True, False, None))

    def test_a_mark_after_the_start_is_a_character(self):
        found = decode(b"a" + BOM + b"b")
        self.assertEqual(found, _text("a﻿b"))

    def test_part_of_a_mark_is_not_a_mark(self):
        found = decode(b"\xef\xbb")
        self.assertEqual(found, Decoded("", False, True, None))


class CarriageReturns(unittest.TestCase):
    def test_the_cr_of_a_cr_lf_is_removed(self):
        cases = {
            b"\r\n": _text("\n", (1, 1)),
            b"ab\r\ncd\r\n": _text("ab\ncd\n", (1, 3)),
            b"ab\ncd\r\n": _text("ab\ncd\n", (2, 3)),
            b"\n\n\r\n": _text("\n\n\n", (3, 1)),
        }
        for data, expected in cases.items():
            with self.subTest(data=data):
                self.assertEqual(decode(data), expected)

    def test_a_lone_cr_is_kept(self):
        cases = {
            b"\r": _text("\r", (1, 1)),
            b"ab\rcd\n": _text("ab\rcd\n", (1, 3)),
            b"ab\r": _text("ab\r", (1, 3)),
            b"a\n\rb": _text("a\n\rb", (2, 1)),
            b"a\n\r": _text("a\n\r", (2, 1)),
        }
        for data, expected in cases.items():
            with self.subTest(data=data):
                self.assertEqual(decode(data), expected)

    def test_only_a_cr_directly_before_an_lf_is_removed(self):
        cases = {
            b"\r\r\n": _text("\r\n", (1, 1)),
            b"a\r\r\r\nb": _text("a\r\r\nb", (1, 2)),
            b"a\r \n": _text("a\r \n", (1, 2)),
            b"\n\r\n\r": _text("\n\n\r", (2, 1)),
        }
        for data, expected in cases.items():
            with self.subTest(data=data):
                self.assertEqual(decode(data), expected)

    def test_a_lone_cr_does_not_start_a_line(self):
        self.assertEqual(decode(b"a\rb\rc").first_cr, (1, 2))
        self.assertEqual(decode(b"a\nb\rc\r").first_cr, (2, 2))

    def test_the_column_counts_code_points(self):
        cases = {
            "é\r": (1, 2),
            "漢字\r\n": (1, 3),
            "\U0001f600\r": (1, 2),
            "é\r": (1, 3),
            "\t\r": (1, 2),
            "é\nab\r": (2, 3),
            "a b\r": (1, 4),
            "a\x0cb\r": (1, 4),
        }
        for text, place in cases.items():
            with self.subTest(text=text):
                self.assertEqual(decode(text.encode()).first_cr, place)

    def test_a_byte_order_mark_is_not_counted(self):
        self.assertEqual(decode(BOM + b"\r\n").first_cr, (1, 1))
        self.assertEqual(decode(BOM + b"ab\r").first_cr, (1, 3))
        self.assertEqual(decode(BOM + b"a\nb\r").first_cr, (2, 2))


class NotUtf8(unittest.TestCase):
    def test_each_kind_of_invalid_bytes_is_flagged(self):
        cases = {
            "a continuation byte alone": b"\x80",
            "a byte UTF-8 never uses": b"\xff",
            "Latin-1": b"caf\xe9\n",
            "a sequence cut off at the end": b"a\xe2\x82",
            "a sequence cut off by an LF": b"\xe2\x82\n",
            "an overlong null": b"\xc0\x80",
            "an overlong slash": b"\xe0\x80\xaf",
            "a surrogate": b"\xed\xa0\x80",
            "beyond U+10FFFF": b"\xf4\x90\x80\x80",
            "UTF-16": "# Title\n".encode("utf-16"),
        }
        for name, data in cases.items():
            with self.subTest(case=name):
                self.assertEqual(decode(data), Decoded("", False, True, None))

    def test_a_byte_order_mark_is_still_flagged(self):
        found = decode(BOM + b"\xff")
        self.assertEqual(found, Decoded("", True, True, None))

    def test_the_first_cr_is_still_found(self):
        cases = {
            b"\r\xff": (1, 1),
            b"ab\r\n\xff": (1, 3),
            b"\xff\ncd\r": (2, 3),
            b"a\rb\xff\r\n": (1, 2),
            b"\xff\n\n\r\n": (3, 1),
        }
        for data, place in cases.items():
            with self.subTest(data=data):
                self.assertEqual(decode(data), Decoded("", False, True, place))

    def test_each_byte_is_one_column(self):
        self.assertEqual(decode(b"\xc3\xa9\xff\r").first_cr, (1, 4))
        self.assertEqual(decode(b"\xc3\xa9\r\n\xff").first_cr, (1, 3))

    def test_a_byte_order_mark_is_not_counted(self):
        self.assertEqual(decode(BOM + b"a\r\xff").first_cr, (1, 2))


def _scan(characters: str | bytes) -> tuple[int, int] | None:
    """Find the first CR by reading one character at a time.

    Args:
        characters: The text or bytes of a file, without a byte order
            mark.

    Returns:
        The line and column of the first CR, or None.
    """
    cr, line_feed = ("\r", "\n") if isinstance(characters, str) else (13, 10)
    line, column = 1, 1
    for character in characters:
        if character == cr:
            return line, column
        line, column = (
            (line + 1, 1) if character == line_feed else (line, column + 1)
        )
    return None


def _expected(data: bytes) -> Decoded:
    bom = data[:3] == BOM
    body = data[3:] if bom else data
    try:
        text = str(body, "utf-8")
    except UnicodeDecodeError:
        return Decoded("", bom, True, _scan(body))
    lines = text.split("\n")
    ended = [line.removesuffix("\r") for line in lines[:-1]]
    return Decoded("\n".join(ended + lines[-1:]), bom, False, _scan(text))


class RandomBytes(unittest.TestCase):
    def test_any_bytes_give_the_result_of_a_plain_reading(self):
        source = random.Random(20261217)
        pieces = [
            b"a", b" ", b"\t", b"\n", b"\r", b"\r\n", b"#", b"\x00", BOM,
            b"\xc3\xa9", b"\xe6\xbc\xa2", b"\xf0\x9f\x98\x80",
            b"\xff", b"\x80", b"\xe2\x82", b"\xed\xa0\x80",
        ]
        for number in range(5000):
            data = b"".join(source.choices(pieces, k=source.randrange(12)))
            with self.subTest(number=number, data=data):
                self.assertEqual(decode(data), _expected(data))
