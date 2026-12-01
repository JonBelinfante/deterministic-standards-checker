# python-kind: test
"""Literal facts (F-8): cases from LAY-005, RE-002 and NUM-002."""

import ast
import unittest

from pythoncheck import literals


def _texts(nodes) -> list[object]:
    return [node.value for node in nodes]


class TheUnbreakableLines(unittest.TestCase):
    def test_a_line_with_only_a_url_is_exempt(self):
        for line in (
            "https://example.com/a/very/long/path",
            "    http://example.com/x",
            "# https://example.com/a/very/long/path?query=1#top",
            "#https://example.com/x",
            "ftp://host/file",
            "file:///usr/share/doc",
        ):
            with self.subTest(line=line):
                self.assertTrue(literals.is_unbreakable(line))

    def test_a_line_with_only_one_string_is_exempt(self):
        for line in (
            '    "a-long-string-with-no-spaces",',
            "    'a-long-string',",
            '"x"',
            '    r"C:\\long\\path",',
            '    b"bytes",',
            '    rb"bytes",',
            '    f"{x}",',
            '    "https://example.com/a",',
            '    # "quoted-in-a-comment"',
            '""',
        ):
            with self.subTest(line=line):
                self.assertTrue(literals.is_unbreakable(line))

    def test_any_other_line_is_not_exempt(self):
        for line in (
            "",
            "    ",
            "#",
            "x = 1",
            "See https://example.com/a/very/long/path for more",
            "# See https://example.com/x",
            '    "two words",',
            'x = "https://example.com/a"',
            "https://",
            "://example.com",
            "1http://x",
            '"unterminated',
            '"',
            "'",
            'print("a")',
            "name,",
            "r",
        ):
            with self.subTest(line=line):
                self.assertFalse(literals.is_unbreakable(line))


class TheRawStrings(unittest.TestCase):
    def test_the_prefix_is_read_in_lower_case(self):
        for literal, expected in {
            'r"x"': "r", 'R"x"': "r", 'rb"x"': "rb", 'Rb"x"': "rb",
            'BR"x"': "br", '"x"': "", "'x'": "", 'f"x"': "f",
            'u"x"': "u", 'tr"x"': "tr", '"""x"""': "", 'rf"""x"""': "rf",
        }.items():
            with self.subTest(literal=literal):
                self.assertEqual(literals.prefix(literal), expected)

    def test_a_text_with_no_quote_is_all_prefix(self):
        self.assertEqual(literals.prefix("Rb"), "rb")
        self.assertEqual(literals.prefix(""), "")

    def test_a_raw_string_has_an_r(self):
        for literal in ('r"x"', "R'x'", 'rb"x"', 'bR"x"', 'rf"x"',
                        'r"""x"""'):
            with self.subTest(literal=literal):
                self.assertTrue(literals.is_raw(literal))

    def test_other_strings_are_not_raw(self):
        for literal in ('"x"', "'x'", 'b"x"', 'f"x"', 'u"x"', '"""r"""',
                        '"\\\\d"'):
            with self.subTest(literal=literal):
                self.assertFalse(literals.is_raw(literal))


class TheDocstrings(unittest.TestCase):
    def test_a_docstring_is_the_first_string_of_a_body(self):
        source = (
            '"""Module."""\nclass C:\n    """Class."""\n'
            '    def m(self):\n        """Method."""\n'
            'async def f():\n    """Async."""\n'
            'def g():\n    """Second."""\n    """Not one."""\n'
        )
        found = literals.docstrings(ast.parse(source))
        self.assertEqual(
            sorted(_texts(found)),
            ["Async.", "Class.", "Method.", "Module.", "Second."],
        )

    def test_a_first_statement_that_is_not_a_string_is_not_one(self):
        source = "x = 'a'\ndef f():\n    1\ndef g():\n    pass\nclass C: ...\n"
        self.assertEqual(literals.docstrings(ast.parse(source)), ())

    def test_an_empty_module_has_none(self):
        self.assertEqual(literals.docstrings(ast.parse("")), ())

    def test_a_bytes_first_statement_is_not_a_docstring(self):
        self.assertEqual(literals.docstrings(ast.parse("b'x'\n")), ())


class TheStringLiterals(unittest.TestCase):
    def found(self, source: str) -> list[object]:
        return _texts(literals.string_literals(ast.parse(source)))

    def test_they_are_in_source_order(self):
        source = "def f():\n    a = 'x'\n    return ['y', 'z']\nb = 'w'\n"
        self.assertEqual(self.found(source), ["x", "y", "z", "w"])

    def test_docstrings_are_left_out(self):
        source = '"""Doc."""\ndef f():\n    """Doc."""\n    return "x"\n'
        self.assertEqual(self.found(source), ["x"])

    def test_the_parts_of_an_f_string_are_left_out(self):
        source = "a = f'x{b}y{c!r:>{w}}'\nd = 'z'\n"
        self.assertEqual(self.found(source), ["z"])

    def test_bytes_and_numbers_are_left_out(self):
        self.assertEqual(self.found("a = b'x'\nb = 1\nc = None\n"), [])

    def test_a_joined_string_is_one_literal(self):
        self.assertEqual(self.found("a = 'x' 'y'\n"), ["xy"])


class TheRepeatedStrings(unittest.TestCase):
    def found(self, source: str) -> list[object]:
        return [
            _texts(group) for group in literals.repeated(ast.parse(source))
        ]

    def test_twice_is_allowed_and_three_times_is_found(self):
        self.assertEqual(self.found("a = 'x'\nb = 'x'\n"), [])
        self.assertEqual(
            self.found("a = 'x'\nb = 'x'\nc = 'x'\n"), [["x", "x", "x"]]
        )

    def test_the_empty_string_is_left_out(self):
        self.assertEqual(self.found("a = ''\nb = ''\nc = ''\nd = ''\n"), [])

    def test_docstrings_are_left_out(self):
        source = (
            '"""x"""\ndef f():\n    """x"""\ndef g():\n    """x"""\n'
            'class C:\n    """x"""\n'
        )
        self.assertEqual(self.found(source), [])

    def test_a_docstring_text_used_as_a_value_still_counts(self):
        source = '"""x"""\na = "x"\nb = "x"\nc = "x"\n'
        self.assertEqual(self.found(source), [["x", "x", "x"]])

    def test_the_groups_are_in_the_order_of_first_appearance(self):
        source = (
            "a = 'b'\nc = 'a'\nd = 'a'\ne = 'a'\nf = 'b'\ng = 'b'\n"
        )
        self.assertEqual(
            self.found(source), [["b", "b", "b"], ["a", "a", "a"]]
        )

    def test_the_same_text_in_f_strings_does_not_count(self):
        source = "a = f'x{1}'\nb = f'x{1}'\nc = f'x{1}'\n"
        self.assertEqual(self.found(source), [])

    def test_bytes_and_strings_are_different_literals(self):
        source = "a = b'x'\nb = 'x'\nc = 'x'\n"
        self.assertEqual(self.found(source), [])
