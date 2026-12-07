# python-kind: test
"""The module-level structure rules: STRUCT-003, 004, 006 and 008."""

import unittest

from pythoncheck.rules import base, toplevel
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

HEADER = "# python-kind: library\n"


def _source_of(data: bytes | str) -> Source:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, data: bytes | str) -> list[object]:
    return [(item.line, item.column)
            for item in rule.check(_source_of(data)).findings]


SCRIPT = "#!/usr/bin/env python3\n# python-kind: script\n"
MAIN = "def main() -> int:\n    return 0\n"


def _script(guard: str, body: str = MAIN) -> str:
    return SCRIPT + "import sys\n\n\n" + body + "\n\n" + guard


class TheEntryPointRule(unittest.TestCase):
    rule = toplevel.ScriptEntryPoint()

    def test_a_script_with_nothing_has_no_main_and_no_guard(self):
        self.assertEqual(_positions(self.rule, SCRIPT), [(1, 1), (1, 1)])

    def test_a_library_or_a_file_with_no_profile_is_not_judged(self):
        for text in (HEADER + "x = 1\n", "x = 1\n", "# python-kind: test\n"):
            self.assertFalse(self.rule.check(_source_of(text)).applicable)

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(SCRIPT + "def (:\n"))
                         .applicable)

    def test_an_async_main_is_not_main(self):
        text = _script('if __name__ == "__main__":\n    sys.exit(main())\n',
                      "async def main() -> int:\n    return 0\n")
        self.assertEqual(_positions(self.rule, text), [(1, 1)])

    def test_a_main_inside_a_class_is_not_main(self):
        text = _script('if __name__ == "__main__":\n    sys.exit(main())\n',
                      "class A:\n    def main(self):\n        return 0\n")
        self.assertEqual(_positions(self.rule, text), [(1, 1)])

    def test_a_guard_that_does_something_else_is_not_the_guard(self):
        for body in ("pass", "return_value = main()", "raise ValueError",
                     "raise SystemExit(main()) from None",
                     "raise SystemExit", "sys.exit(main(), 1)",
                     "sys.exit(main()) or 1", "other.exit(main())",
                     "sys.exit(code=main())", "sys.exit(main(1))"):
            text = _script(f'if __name__ == "__main__":\n    {body}\n')
            with self.subTest(body=body):
                self.assertEqual(len(_positions(self.rule, text)), 1)

    def test_a_comparison_with_other_names_is_not_a_guard(self):
        text = _script('if name == "__main__":\n    sys.exit(main())\n')
        self.assertEqual(_positions(self.rule, text), [(1, 1)])
        text = _script('if __name__ == "other":\n    sys.exit(main())\n')
        self.assertEqual(_positions(self.rule, text), [(1, 1)])
        text = _script("if __name__:\n    sys.exit(main())\n")
        self.assertEqual(_positions(self.rule, text), [(1, 1)])

    def test_a_chained_comparison_is_not_the_exact_guard(self):
        text = _script(
            'if __name__ == "__main__" == x:\n    sys.exit(main())\n')
        self.assertEqual(len(_positions(self.rule, text)), 1)
        text = _script('if __name__ != "__main__":\n    sys.exit(main())\n')
        self.assertEqual(len(_positions(self.rule, text)), 1)

    def test_a_guard_that_is_first_is_reported_as_not_last(self):
        guard = 'if __name__ == "__main__":\n    sys.exit(main())\n'
        text = SCRIPT + "import sys\n\n\n" + guard + "\n\n" + MAIN
        self.assertEqual(_positions(self.rule, text), [(6, 1)])

    def test_the_words_say_what_is_wrong(self):
        details = [item.detail for item in self.rule.check(_source_of(SCRIPT))
                   .findings]
        self.assertEqual(details, ["the script has no `main` function",
                                   "the file has no `__main__` guard"])


class TheTopLevelRules(unittest.TestCase):
    library = toplevel.LibraryTopLevel()
    script_rule = toplevel.ScriptTopLevel()

    def test_a_file_that_does_not_parse_is_not_judged(self):
        for rule, header in ((self.library, HEADER), (self.script_rule,
                                                      SCRIPT)):
            outcome = rule.check(_source_of(header + "def (:\n"))
            self.assertFalse(outcome.applicable)

    def test_an_empty_body_has_nothing_to_report(self):
        self.assertEqual(self.library.check(_source_of(HEADER)),
                         base.Outcome(True, ()))
        self.assertEqual(self.script_rule.check(_source_of(SCRIPT)),
                         base.Outcome(True, ()))

    def test_each_kind_of_profile_gets_its_own_rule(self):
        self.assertFalse(self.library.check(_source_of(SCRIPT)).applicable)
        self.assertFalse(self.script_rule.check(_source_of(HEADER)).applicable)

    def test_a_guard_is_found_whatever_its_comparison(self):
        for test in ('__name__ == "__main__"', '"__main__" == __name__',
                     '__name__ != "__main__"', '__name__ is "__main__"'):
            text = HEADER + f"if {test}:\n    pass\n"
            with self.subTest(test=test):
                (found,) = self.library.check(_source_of(text)).findings
                self.assertEqual(found.detail,
                                 "a library or test has no `__main__` guard")

    def test_other_names_in_an_if_are_not_a_guard(self):
        for test in ("__name__", 'x == "__main__"', '__name__ == "x"', "x"):
            text = HEADER + f"if {test}:\n    pass\n"
            with self.subTest(test=test):
                (found,) = self.library.check(_source_of(text)).findings
                self.assertIn("not an import", found.detail)

    def test_names_unpacked_with_a_star_are_constants(self):
        text = HEADER + "FIRST, *REST = [1, 2, 3]\n[A, B] = 1, 2\n"
        self.assertEqual(_positions(self.library, text), [])

    def test_a_target_that_is_not_a_name_is_not_a_constant(self):
        text = HEADER + "first.x, *rest = [1, 2, 3]\n"
        self.assertEqual(_positions(self.library, text), [(2, 1)])
        text = HEADER + "A = B.c = 1\n"
        self.assertEqual(_positions(self.library, text), [(2, 1)])

    def test_typing_type_checking_is_allowed(self):
        text = HEADER + "import typing\nif typing.TYPE_CHECKING:\n    pass\n"
        self.assertEqual(_positions(self.library, text), [])
        text = HEADER + "import typing\nif other.TYPE_CHECKING:\n    pass\n"
        self.assertEqual(_positions(self.library, text), [(3, 1)])

    def test_an_annotated_name_is_a_constant_and_an_attribute_is_not(self):
        text = HEADER + "A: int = 1\nb.c: int = 1\n"
        self.assertEqual(_positions(self.library, text), [(3, 1)])

    def test_the_docstring_may_only_be_first(self):
        text = HEADER + '"""Doc."""\n"""Again."""\n'
        self.assertEqual(_positions(self.library, text), [(3, 1)])
        text = HEADER + "42\n"
        self.assertEqual(_positions(self.library, text), [(2, 1)])
        text = HEADER + "b'bytes'\n"
        self.assertEqual(_positions(self.library, text), [(2, 1)])

    def test_the_words_say_what_is_wrong(self):
        outcome = self.library.check(_source_of(HEADER + "print(1)\n"))
        (found,) = outcome.findings
        self.assertEqual(
            found.detail,
            "a statement at module level that is not an import, a "
            "constant, a definition or `__all__`")

    def test_a_script_may_have_the_guard_and_a_library_may_not(self):
        text = "if __name__ == \"__main__\":\n    pass\n"
        self.assertEqual(_positions(self.script_rule, SCRIPT + text), [])
        self.assertEqual(_positions(self.library, HEADER + text), [(2, 1)])


class TheExportsRule(unittest.TestCase):
    rule = toplevel.DeclaresItsExports()

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(HEADER + "def (:\n"))
                         .applicable)

    def test_a_script_and_a_test_are_not_judged(self):
        for kind in ("script", "test"):
            text = f"# python-kind: {kind}\nx = 1\n"
            self.assertFalse(self.rule.check(_source_of(text)).applicable)

    def test_a_library_with_no_all_fails_at_line_1(self):
        self.assertEqual(_positions(self.rule, HEADER + "x = 1\n"), [(1, 1)])

    def test_each_kind_of_definition_may_be_listed(self):
        text = (HEADER + "from typing import TypeAlias\n"
                '__all__ = ["f", "g", "C", "A", "B", "X", "Y", "D"]\n'
                "def f(): pass\nasync def g(): pass\nclass C: pass\n"
                "type A = int\nB: TypeAlias = int\nX = 1\nY: int = 2\n"
                "D = E = 3\n")
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_name_that_is_imported_is_not_a_definition(self):
        text = HEADER + 'import os\n__all__ = ["os"]\n'
        self.assertEqual(_positions(self.rule, text), [(3, 12)])

    def test_the_position_is_that_of_the_entry(self):
        text = HEADER + '__all__ = ["a",\n           "missing"]\na = 1\n'
        self.assertEqual(_positions(self.rule, text), [(3, 12)])

    def test_a_value_that_is_not_a_list_or_tuple_fails_at_the_statement(self):
        for value in ("sorted(['a'])", "{'a'}", "'a'", "[n for n in x]",
                      "NAMES", "['a'] + ['b']"):
            text = HEADER + f"a = 1\n__all__ = {value}\n"
            with self.subTest(value=value):
                self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_an_entry_that_is_not_a_string_fails_at_the_entry(self):
        text = HEADER + "a = 1\n__all__ = [a, 1, b'a', 'a']\n"
        self.assertEqual(_positions(self.rule, text),
                         [(3, 12), (3, 15), (3, 18)])

    def test_every_assignment_to_all_is_judged(self):
        text = (HEADER + 'a = 1\nb = 1\n__all__ = ["a"]\n'
                '__all__ += ["b", "c"]\n')
        self.assertEqual(_positions(self.rule, text), [(5, 18)])
        text = HEADER + 'a = 1\n__all__: list[str] = ["a"]\n'
        self.assertEqual(_positions(self.rule, text), [])

    def test_an_empty_all_is_allowed(self):
        self.assertEqual(_positions(self.rule, HEADER + "__all__ = []\n"), [])
        self.assertEqual(_positions(self.rule, HEADER + "__all__ = ()\n"), [])

    def test_an_assignment_to_a_name_that_is_not_all_is_not_all(self):
        text = HEADER + '__all_names__ = ["a"]\na = 1\n'
        self.assertEqual(_positions(self.rule, text), [(1, 1)])

    def test_the_words_never_quote_the_entry(self):
        text = HEADER + '__all__ = ["q9z7-VALUE-4411"]\n'
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertNotIn("q9z7", found.detail)


class TheFamily(unittest.TestCase):
    def test_the_rules_apply_to_the_profiles_of_the_standard(self):
        profiles = {cls.rule_id[-3:]: cls.profiles for cls in toplevel.RULES}
        self.assertEqual(
            profiles,
            {"003": ("S",), "004": ("L", "T"), "006": ("L",),
             "008": ("S",)},
        )
