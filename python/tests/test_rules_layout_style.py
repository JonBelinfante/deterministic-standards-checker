# python-kind: test
"""The layout rules R5-3: LAY-009 to LAY-013."""

import unittest

from pythoncheck.rules import layout_style
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(data: bytes | str) -> Source:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, data: bytes | str) -> list[object]:
    return [(item.line, item.column)
            for item in rule.check(_source_of(data)).findings]


class TheOneStatementRule(unittest.TestCase):
    rule = layout_style.OneStatementPerLine()

    def test_a_file_with_no_tokens_is_not_judged(self):
        for data in (b"\xff", (LIB + 'x = t"a"; y = 1\n').encode()):
            self.assertFalse(self.rule.check(_source_of(data)).applicable)

    def test_an_async_header_is_a_header(self):
        text = LIB + "async def f(): pass\n"
        self.assertEqual(_positions(self.rule, text), [(2, 16)])
        text = LIB + "async def f():\n    async for i in x: pass\n"
        self.assertEqual(_positions(self.rule, text), [(3, 23)])

    def test_a_soft_keyword_is_not_a_header(self):
        text = LIB + "match: int = 1\ncase: int = 2\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_colon_with_nothing_after_it_has_no_body_on_the_line(self):
        text = LIB + "if x:\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_semicolon_straight_after_a_colon_is_a_semicolon_only(self):
        text = LIB + "if x:; y = 1\n"
        self.assertEqual(_positions(self.rule, text), [(2, 6)])

    def test_a_lambda_in_a_header_is_not_the_colon_of_the_header(self):
        text = LIB + "if f(lambda: 1):\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_multi_line_header_with_the_body_below_is_fine(self):
        text = LIB + "if (a and\n        b):\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_multi_line_header_with_a_body_after_it_is_found(self):
        text = LIB + "if (a and\n        b): pass\n"
        self.assertEqual(_positions(self.rule, text), [(3, 13)])

    def test_the_words_say_which_fault(self):
        text = LIB + "x = 1; y = 2\nif x: pass\n"
        details = [item.detail for item in self.rule.check(_source_of(text))
                   .findings]
        self.assertEqual(details, ["a semicolon",
                                   "a body on the line of its header"])


class TheBackslashRule(unittest.TestCase):
    rule = layout_style.NoBackslashContinuation()

    def test_a_file_with_no_tokens_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff")).applicable)

    def test_a_file_that_does_not_parse_is_still_judged_if_it_tokenises(self):
        text = LIB + "x = = 1 + \\\n    2\n"
        self.assertEqual(_positions(self.rule, text), [(2, 11)])

    def test_a_multi_line_string_with_a_backslash_and_code_after(self):
        text = LIB + 'x = """a \\\nb""" + \\\n    "c"\n'
        self.assertEqual(_positions(self.rule, text), [(3, 8)])

    def test_the_column_is_a_character_column(self):
        text = LIB + 'x = "\u00e9" + \\\n    "c"\n'
        self.assertEqual(_positions(self.rule, text), [(2, 11)])


class TheQuoteRule(unittest.TestCase):
    rule = layout_style.QuoteStyle()

    def test_a_file_with_no_tokens_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff")).applicable)

    def test_an_f_string_over_lines_is_judged_as_one_literal(self):
        text = LIB + "y = 1\nx = f'''a\n{y}\nb'''\n"
        self.assertEqual(_positions(self.rule, text), [(3, 5)])
        text = LIB + 'y = 1\nx = f"""a\n{y}\nb"""\n'
        self.assertEqual(_positions(self.rule, text), [])

    def test_an_f_string_inside_an_f_string_is_one_literal(self):
        text = LIB + "y = 1\nx = f\"{f'{y}'}\"\n"
        self.assertEqual(_positions(self.rule, text), [])
        text = LIB + "y = 1\nx = f'{f\"{y}\"}'\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_string_next_to_another_is_judged_on_its_own(self):
        text = LIB + "x = (\"a\"\n     'b')\n"
        self.assertEqual(_positions(self.rule, text), [(3, 6)])

    def test_the_words_say_which_fault(self):
        text = LIB + "x = 'a'\ny = '''b'''\n"
        details = [item.detail for item in self.rule.check(_source_of(text))
                   .findings]
        self.assertEqual(details, ["a string with single quotes",
                                   "a string with triple single quotes"])

    def test_a_string_that_is_part_of_a_type_comment_is_not_a_string(self):
        self.assertEqual(_positions(self.rule, LIB + "x = 1  # 'a'\n"), [])

    def test_the_column_is_a_character_column(self):
        text = LIB + "x = ('\u00e9', 'b')\n"
        self.assertEqual(_positions(self.rule, text), [(2, 6), (2, 11)])


class TheTupleRule(unittest.TestCase):
    rule = layout_style.SingleElementTuple()

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(LIB + "x = = 1,\n"))
                         .applicable)

    def test_a_file_with_no_tuple_is_applicable_only_if_it_has_one(self):
        self.assertFalse(self.rule.check(_source_of(LIB + "x = 1\n"))
                         .applicable)
        self.assertTrue(self.rule.check(_source_of(LIB + "x = (1,)\n"))
                        .applicable)

    def test_the_column_counts_characters(self):
        text = LIB + 's = "\u00e9"; x = 1,\n'
        self.assertEqual(_positions(self.rule, text), [(2, 14)])

    def test_a_tuple_in_a_f_string_expression(self):
        text = LIB + 'x = f"{1,}"\n'
        self.assertEqual(_positions(self.rule, text), [(2, 8)])


class TheBracketsRule(unittest.TestCase):
    rule = layout_style.NoRedundantParentheses()

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(LIB + "return (x\n"))
                         .applicable)

    def test_a_bare_return_has_nothing_to_wrap(self):
        text = LIB + "def f():\n    return\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_unary_operator_other_than_not_is_not_judged(self):
        text = LIB + "def f(x):\n    return -(x)\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_not_of_a_comparison_keeps_its_brackets(self):
        text = LIB + "def f(x, y):\n    return not (x == y)\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_value_over_several_lines_is_a_continuation(self):
        text = (LIB + "def f(x, y):\n    if (x and\n            y):\n"
                "        pass\n")
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_test_that_is_a_call_with_its_own_brackets(self):
        text = (LIB + "def f(x):\n    if x(1):\n        pass\n"
                "    return x(1)\n")
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_column_counts_characters(self):
        text = LIB + 'def f(x):\n    y = "\u00e9"; return (x)\n'
        self.assertEqual(_positions(self.rule, text), [(3, 14)])

    def test_a_walrus_in_an_if_is_reported_and_one_in_a_return_is_not(self):
        text = (LIB + "def f(x):\n    if (y := x):\n"
                "        return (y := 1)\n")
        self.assertEqual(_positions(self.rule, text), [(3, 5)])

    def test_the_words_say_what_is_wrong(self):
        (found,) = self.rule.check(_source_of(
            LIB + "def f(x):\n    return (x)\n")).findings
        self.assertEqual(found.detail, "brackets that mean nothing")


class TheFamily(unittest.TestCase):
    def test_every_rule_applies_to_every_profile(self):
        for cls in layout_style.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"))
        self.assertEqual([cls.rule_id[-3:] for cls in layout_style.RULES],
                         ["009", "010", "011", "012", "013"])
