# python-kind: test
import unittest

from pythoncheck.syntax import decode


class ThePlainFile(unittest.TestCase):
    def test_plain_text_is_decoded_as_it_is(self):
        result = decode.decode(b"x = 1\n")
        self.assertEqual(result.text, "x = 1\n")
        self.assertTrue(result.valid)
        self.assertFalse(result.bom or result.cr)
        self.assertIsNone(result.null)
        self.assertIsNone(result.fault)

    def test_an_empty_file_is_valid_text(self):
        result = decode.decode(b"")
        self.assertEqual(result.text, "")
        self.assertTrue(result.valid)

    def test_multibyte_characters_are_decoded(self):
        self.assertEqual(decode.decode("é = 1\n".encode()).text, "é = 1\n")


class TheByteFlags(unittest.TestCase):
    def test_a_byte_order_mark_is_noted_and_removed(self):
        result = decode.decode(b"\xef\xbb\xbfx = 1\n")
        self.assertTrue(result.bom)
        self.assertEqual(result.text, "x = 1\n")

    def test_a_byte_order_mark_alone_is_an_empty_text(self):
        result = decode.decode(b"\xef\xbb\xbf")
        self.assertTrue(result.bom)
        self.assertEqual(result.text, "")

    def test_a_carriage_return_is_noted_and_the_text_gets_lf(self):
        result = decode.decode(b"a = 1\r\nb = 2\r\n")
        self.assertTrue(result.cr)
        self.assertEqual(result.text, "a = 1\nb = 2\n")

    def test_a_lone_carriage_return_is_a_line_ending(self):
        result = decode.decode(b"a = 1\rb = 2\n")
        self.assertTrue(result.cr)
        self.assertEqual(result.text, "a = 1\nb = 2\n")

    def test_a_null_byte_is_found_with_its_position(self):
        result = decode.decode(b"a = 1\nb = '\x00'\n")
        self.assertEqual(result.null, (2, 5))
        self.assertTrue(result.valid)

    def test_the_first_null_byte_is_the_one_reported(self):
        self.assertEqual(decode.decode(b"\x00\x00").null, (1, 0))

    def test_the_position_counts_characters_and_not_bytes(self):
        data = "é = '".encode() + b"\x00'\n"
        self.assertEqual(decode.decode(data).null, (1, 5))


class TheInvalidFile(unittest.TestCase):
    def test_invalid_utf8_does_not_raise_and_gives_no_text(self):
        result = decode.decode(b"a = 1\nb = '\xff'\n")
        self.assertFalse(result.valid)
        self.assertEqual(result.text, "")
        self.assertEqual(result.fault, (2, 5))

    def test_a_truncated_character_is_invalid(self):
        result = decode.decode(b"x = '\xc3'")
        self.assertFalse(result.valid)
        self.assertEqual(result.fault, (1, 5))

    def test_the_other_flags_are_still_noted_on_an_invalid_file(self):
        result = decode.decode(b"\xef\xbb\xbfa\r\n\xff")
        self.assertTrue(result.bom and result.cr)
        self.assertEqual(result.fault, (2, 0))

    def test_any_bytes_give_a_result(self):
        for value in range(256):
            with self.subTest(value=value):
                result = decode.decode(bytes([value]))
                self.assertIsInstance(result.valid, bool)
