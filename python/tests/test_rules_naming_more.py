# python-kind: test
"""The naming rules R6-2: NAME-006 to NAME-011."""

import ast
import unittest

from pythoncheck.rules import naming_files, naming_members
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"
TEST = "# python-kind: test\n"


def _source_of(text: str, path: str = "a.py") -> Source:
    raw = text.encode("utf-8")
    return Source(path, raw, parse.parse(raw))


def _positions(rule, text: str, path: str = "a.py") -> list[object]:
    outcome = rule.check(_source_of(text, path))
    return [(item.line, item.column) for item in outcome.findings]


class TheFileNameRules(unittest.TestCase):
    def test_the_stem_is_the_name_without_the_folder_and_the_extension(self):
        self.assertEqual(naming_files.stem_of("a/b/json.py"), "json")
        self.assertEqual(naming_files.stem_of("json.py"), "json")
        self.assertEqual(naming_files.stem_of("json"), "json")

    def test_a_file_in_a_folder_is_judged_by_its_own_name(self):
        rule = naming_files.NoModuleShadowing()
        self.assertEqual(_positions(rule, LIB, "pkg/json.py"), [(1, 1)])
        self.assertEqual(_positions(rule, LIB, "json/mine.py"), [])

    def test_a_file_that_is_not_text_is_still_judged_by_its_name(self):
        rule = naming_files.NoModuleShadowing()
        outcome = rule.check(Source("os.py", b"\xff", parse.parse(b"\xff")))
        self.assertEqual(len(outcome.findings), 1)

    def test_a_name_with_no_extension_is_not_a_python_name(self):
        rule = naming_files.FileNameForm()
        self.assertEqual(_positions(rule, LIB, "script"), [(1, 1)])
        self.assertEqual(_positions(rule, LIB, "pkg/my_file.py"), [])

    def test_the_form_of_a_stem(self):
        for stem in ("a", "a_b", "_a", "__a__", "a1", "a_"):
            self.assertTrue(naming_files.is_lower_with_under(stem), stem)
        for stem in ("", "A", "1a", "a-b", "a b", "a.b", "\u00e9"):
            self.assertFalse(naming_files.is_lower_with_under(stem), stem)


class TheTestNameRule(unittest.TestCase):
    rule = naming_files.TestNames()

    def test_a_file_that_does_not_parse_is_judged_by_its_name_only(self):
        self.assertEqual(_positions(self.rule, TEST + "def (:\n", "t.py"),
                         [(1, 1)])
        self.assertEqual(_positions(self.rule, TEST + "def (:\n",
                                   "test_t.py"), [])

    def test_a_file_in_a_folder_is_judged_by_its_own_name(self):
        self.assertEqual(_positions(self.rule, TEST, "tests/test_a.py"), [])
        self.assertEqual(_positions(self.rule, TEST, "test_dir/a.py"),
                         [(1, 1)])

    def test_an_assert_in_a_nested_function_does_not_count(self):
        text = TEST + "def helper():\n    def inner():\n        assert 1\n"
        self.assertEqual(_positions(self.rule, text, "test_a.py"), [])

    def test_a_class_nested_in_a_class_is_not_judged(self):
        text = (TEST + "class A:\n    class B:\n        def check(self):\n"
                "            assert 1\n")
        self.assertEqual(_positions(self.rule, text, "test_a.py"), [])

    def test_an_assert_in_a_branch_counts(self):
        text = TEST + "def check(value):\n    if value:\n        assert 1\n"
        self.assertEqual(_positions(self.rule, text, "test_a.py"), [(2, 1)])

    def test_calls_that_check(self):
        for call in ("self.assertTrue(1)", "self.assertRaises(E)",
                     "self.fail('x')", "pytest.raises(E)"):
            text = TEST + f"def check(self):\n    {call}\n"
            with self.subTest(call=call):
                self.assertEqual(_positions(self.rule, text, "test_a.py"),
                                 [(2, 1)])

    def test_calls_that_do_not_check(self):
        for call in ("self.run()", "print(1)", "check(1)", "x.y.z()"):
            text = TEST + f"def check(self):\n    {call}\n"
            with self.subTest(call=call):
                self.assertEqual(_positions(self.rule, text, "test_a.py"), [])


class TheMemberRules(unittest.TestCase):
    def test_the_decorator_names(self):
        function = ast.parse(
            "@a.b\n@c(1)\n@d\n@e.f(2)\ndef g():\n    pass\n").body[0]
        self.assertEqual(naming_members.decorator_names(function),
                         {"b", "c", "d", "f"})

    def test_a_decorator_that_is_not_a_name_has_no_name(self):
        function = ast.parse("@table[0]\ndef g():\n    pass\n").body[0]
        self.assertEqual(naming_members.decorator_names(function), set())

    def test_what_the_first_parameter_is_called(self):
        def expected(text: str) -> str:
            return naming_members.expected_first(ast.parse(text).body[0])

        self.assertEqual(expected("def m(self): pass"), "self")
        self.assertEqual(expected("@classmethod\ndef m(cls): pass"), "cls")
        self.assertEqual(expected("@staticmethod\ndef m(): pass"), "")
        self.assertEqual(expected("def __new__(cls): pass"), "cls")

    def test_a_lambda_in_a_class_is_not_a_method(self):
        rule = naming_members.FirstParameter()
        text = LIB + "class Holder:\n    fn = lambda value: value\n"
        self.assertEqual(_positions(rule, text), [])

    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in naming_members.RULES:
            self.assertFalse(cls().check(_source_of(LIB + "def (:\n"))
                             .applicable)

    def test_the_words_say_what_is_wrong(self):
        rule = naming_members.FirstParameter()
        (found,) = rule.check(_source_of(
            LIB + "class A:\n    def m(this):\n        pass\n")).findings
        self.assertEqual(found.detail,
                         "the first parameter of a method is not `self`")

    def test_a_dunder_that_python_defines_is_listed(self):
        rule = naming_members.NoInventedDunders()
        for name in ("__init__", "__all__", "__slots__", "__version__",
                     "__replace__", "__getstate__"):
            text = LIB + f"class A:\n    def {name}(self):\n        pass\n"
            with self.subTest(name=name):
                self.assertEqual(_positions(rule, text), [])

    def test_findings_are_in_the_order_of_the_file(self):
        rule = naming_members.NoInventedDunders()
        text = (LIB + "class A:\n    def __a_b__(self):\n"
                "        self.__c_d__ = 1\n\n    __e_f__ = 2\n")
        self.assertEqual(_positions(rule, text), [(3, 5), (4, 9), (6, 5)])
        rule = naming_members.NoMangledNames()
        text = (LIB + "class A:\n    def __a(self):\n        self.__b = 1\n\n"
                "    __c = 2\n")
        self.assertEqual(_positions(rule, text), [(3, 5), (4, 9), (6, 5)])

    def test_every_rule_applies_to_the_profiles_of_the_standard(self):
        profiles = {
            cls.rule_id[-3:]: cls.profiles
            for cls in naming_files.RULES + naming_members.RULES
        }
        self.assertEqual(profiles, {
            "006": ("S", "L", "T"), "007": ("T",), "008": ("S", "L", "T"),
            "009": ("S", "L", "T"), "010": ("S", "L", "T"),
            "011": ("S", "L", "T")})
