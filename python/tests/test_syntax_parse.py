# python-kind: test
import unittest
from unittest import mock

from pythoncheck.syntax import errors, parse, tokens


def _read(text):
    return parse.parse(text.encode("utf-8"))


class ThePlainFile(unittest.TestCase):
    def test_a_good_file_has_a_profile_tokens_and_a_tree(self):
        result = _read("# python-kind: library\nx = 1\n")
        self.assertEqual(result.profile, "library")
        self.assertIsNone(result.error)
        self.assertEqual(result.newer, ())
        self.assertIsNotNone(result.tokens.tokens)
        self.assertIsNotNone(result.module)

    def test_a_file_with_no_declaration_still_gets_a_tree(self):
        result = _read("x = 1\n")
        self.assertIsNone(result.profile)
        self.assertIsNotNone(result.module)

    def test_an_empty_file_parses(self):
        result = _read("")
        self.assertIsNone(result.error)
        self.assertIsNotNone(result.module)

    def test_a_byte_order_mark_and_crlf_do_not_stop_the_parse(self):
        result = parse.parse(b"\xef\xbb\xbf# python-kind: test\r\nx = 1\r\n")
        self.assertEqual(result.profile, "test")
        self.assertTrue(result.decoded.bom and result.decoded.cr)
        self.assertIsNone(result.error)
        self.assertIsNotNone(result.module)


class TheFaults(unittest.TestCase):
    def test_invalid_utf8_gives_no_tokens_and_no_tree(self):
        result = parse.parse(b"x = '\xff'\n")
        self.assertFalse(result.decoded.valid)
        self.assertIsNone(result.tokens)
        self.assertIsNone(result.module)
        self.assertIsNone(result.error)
        self.assertIsNone(result.profile)

    def test_a_null_byte_is_a_syntax_error_at_its_own_line(self):
        result = parse.parse(b"# python-kind: test\nx = 1\ny = '\x00'\n")
        self.assertEqual(result.error, errors.ParseError(3, 0, "syntax"))
        self.assertEqual(result.profile, "test")
        self.assertIsNone(result.module)

    def test_a_syntax_error_is_at_line_1_and_has_no_tree(self):
        result = _read("a = 1\ndef f(:\n")
        self.assertEqual(result.error, errors.ParseError(1, 0, "syntax"))
        self.assertIsNone(result.module)

    def test_the_profile_is_still_read_when_the_file_does_not_parse(self):
        result = _read("# python-kind: script\ndef f(:\n")
        self.assertEqual(result.profile, "script")

    def test_a_file_over_a_limit_fails_without_a_parse(self):
        text = "x = " + "(" * 101 + "1" + ")" * 101 + "\n"
        result = _read(text)
        self.assertEqual(result.error.kind, "nesting")
        self.assertIsNone(result.tree)

    def test_any_bytes_give_a_result(self):
        for data in (b"", b"\x00", b"\xff\xfe", b"\r", b"\n" * 5, b"(" * 300):
            with self.subTest(data=data[:6]):
                self.assertIsInstance(parse.parse(data), parse.Parsed)


class TheNewerForms(unittest.TestCase):
    def test_a_newer_form_is_found_and_no_tree_is_built(self):
        for text in ("def f[T=int](): pass\n", "x = t'a'\n",
                     "try:\n    pass\nexcept A, B:\n    pass\n"):
            with self.subTest(text=text):
                result = _read(text)
                self.assertEqual(len(result.newer), 1)
                self.assertIsNone(result.tree)
                self.assertIsNone(result.error)
                self.assertIsNone(result.module)

    def test_a_file_with_a_newer_form_has_no_tokens_for_the_rules(self):
        self.assertIsNone(_read("x = t'a'\n").tokens)

    def test_the_profile_is_read_from_a_file_with_a_newer_form(self):
        result = _read("# python-kind: library\nx = t'a'\n")
        self.assertEqual(result.profile, "library")

    def test_a_newer_form_in_a_file_that_cannot_be_split_is_not_seen(self):
        result = _read("x = (1,\nt'x'\n")
        self.assertEqual(result.newer, ())
        self.assertEqual(result.error.kind, "syntax")


class TheTwoFaultsAtOnce(unittest.TestCase):
    def test_a_split_fault_with_a_tree_gives_the_split_error(self):
        broken = tokens.Tokens((), errors.ParseError(1, 0, "tokens"))
        with mock.patch("pythoncheck.syntax.tokens.tokenise",
                        return_value=broken):
            result = _read("x = 1\n")
        self.assertEqual(result.error, errors.ParseError(1, 0, "tokens"))

    def test_a_tree_error_wins_over_a_split_error(self):
        broken = tokens.Tokens((), errors.ParseError(1, 0, "tokens"))
        with mock.patch("pythoncheck.syntax.tokens.tokenise",
                        return_value=broken):
            result = _read("x = (\n")
        self.assertEqual(result.error.kind, "syntax")
