# python-kind: test
import unittest
from unittest import mock

from pythoncheck.syntax import errors, tokens


def _kinds(text):
    return [token.kind for token in tokens.tokenise(text).tokens]


class TheTokens(unittest.TestCase):
    def test_a_statement_is_split_into_its_tokens(self):
        result = tokens.tokenise("x = 1\n")
        self.assertIsNone(result.error)
        self.assertEqual(
            [(item.kind, item.text) for item in result.tokens],
            [
                ("NAME", "x"),
                ("OP", "="),
                ("NUMBER", "1"),
                ("NEWLINE", "\n"),
                ("ENDMARKER", ""),
            ],
        )

    def test_positions_start_at_line_1_column_0(self):
        first = tokens.tokenise("x = 1\n").tokens[0]
        self.assertEqual((first.start, first.end), ((1, 0), (1, 1)))

    def test_columns_count_characters_and_not_bytes(self):
        found = tokens.tokenise("é = 'ü'\n").tokens
        string = [item for item in found if item.kind == "STRING"][0]
        self.assertEqual(string.start, (1, 4))
        self.assertEqual(string.end, (1, 7))

    def test_comments_and_blank_lines_are_tokens(self):
        found = _kinds("# note\n\nx = 1\n")
        self.assertIn("COMMENT", found)
        self.assertIn("NL", found)

    def test_a_file_without_a_final_newline_still_ends(self):
        self.assertEqual(_kinds("x = 1")[-1], "ENDMARKER")

    def test_an_empty_text_has_an_endmarker_only(self):
        self.assertEqual(_kinds(""), ["ENDMARKER"])

    def test_an_f_string_is_split_on_this_python(self):
        found = _kinds('f"a{b}c"\n')
        self.assertIn("NAME", found)
        self.assertEqual(found[-1], "ENDMARKER")

    def test_indentation_is_tokens(self):
        found = _kinds("if x:\n    y = 1\n")
        self.assertIn("INDENT", found)
        self.assertIn("DEDENT", found)


class TheFaults(unittest.TestCase):
    def _check(self, text):
        result = tokens.tokenise(text)
        self.assertEqual(result.tokens, ())
        self.assertEqual(result.error.kind, "tokens")
        self.assertEqual((result.error.line, result.error.column), (1, 0))

    def test_an_unclosed_bracket_is_an_error_and_not_an_exception(self):
        self._check("x = (1,\n")

    def test_an_unterminated_triple_quote_is_an_error(self):
        self._check('x = """abc\n')

    def test_a_bad_dedent_is_an_error(self):
        self._check("if x:\n        y = 1\n    z = 2\n")

    def test_an_unterminated_string_is_an_error_or_an_error_token(self):
        result = tokens.tokenise("x = 'abc\n")
        self.assertTrue(
            result.error is not None or "ERRORTOKEN" in _kinds("x = 'abc\n")
        )

    def test_the_exceptions_of_the_tokenizer_become_the_same_error(self):
        for fault in (SystemError, ValueError, SyntaxError, IndentationError):
            with self.subTest(fault=fault.__name__):
                with mock.patch("tokenize.generate_tokens", side_effect=fault):
                    result = tokens.tokenise("x = 1\n")
                self.assertEqual(result.tokens, ())
                self.assertEqual(result.error,
                                 errors.ParseError(1, 0, "tokens"))

    def test_a_character_python_cannot_use_is_handled(self):
        result = tokens.tokenise("x = $\n")
        self.assertIsInstance(result.tokens, tuple)
