# python-kind: test
import unittest

from pythoncheck.syntax import tokens


def kinds(text):
    return [t.kind for t in tokens.tokenise(text).tokens]


class TheTokens(unittest.TestCase):
    def test_a_statement_is_split_into_its_tokens(self):
        result = tokens.tokenise("x = 1\n")
        self.assertIsNone(result.error)
        self.assertEqual(
            [(t.kind, t.text) for t in result.tokens],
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
        string = [t for t in found if t.kind == "STRING"][0]
        self.assertEqual(string.start, (1, 4))
        self.assertEqual(string.end, (1, 7))

    def test_comments_and_blank_lines_are_tokens(self):
        found = kinds("# note\n\nx = 1\n")
        self.assertIn("COMMENT", found)
        self.assertIn("NL", found)

    def test_a_file_without_a_final_newline_still_ends(self):
        self.assertEqual(kinds("x = 1")[-1], "ENDMARKER")

    def test_an_empty_text_has_an_endmarker_only(self):
        self.assertEqual(kinds(""), ["ENDMARKER"])

    def test_an_f_string_is_split_on_this_python(self):
        found = kinds('f"a{b}c"\n')
        self.assertIn("NAME", found)
        self.assertEqual(found[-1], "ENDMARKER")

    def test_indentation_is_tokens(self):
        found = kinds("if x:\n    y = 1\n")
        self.assertIn("INDENT", found)
        self.assertIn("DEDENT", found)


class TheFaults(unittest.TestCase):
    def check(self, text):
        result = tokens.tokenise(text)
        self.assertEqual(result.tokens, ())
        self.assertEqual(result.error.kind, "tokens")
        self.assertGreaterEqual(result.error.line, 1)
        self.assertGreaterEqual(result.error.column, 0)
        return result.error

    def test_an_unclosed_bracket_is_an_error_and_not_an_exception(self):
        self.check("x = (1,\n")

    def test_an_unterminated_triple_quote_is_an_error(self):
        self.check('x = """abc\n')

    def test_a_bad_dedent_is_an_error(self):
        self.check("if x:\n        y = 1\n    z = 2\n")

    def test_an_unterminated_string_is_an_error_or_an_error_token(self):
        result = tokens.tokenise("x = 'abc\n")
        self.assertTrue(result.error is not None or "ERRORTOKEN" in kinds("x = 'abc\n"))

    def test_a_character_python_cannot_use_is_handled(self):
        result = tokens.tokenise("x = $\n")
        self.assertIsInstance(result.tokens, tuple)
