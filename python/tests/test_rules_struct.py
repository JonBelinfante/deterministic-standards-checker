# python-kind: test
"""The structure rules R4-1: STRUCT-001, STRUCT-002 and STRUCT-009."""

import unittest

from pythoncheck.rules import base, struct
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

HEADER = "# python-kind: library\n"
SECRET = "q9z7-VALUE-4411"


def source_of(data: bytes | str) -> Source:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def positions(rule, data: bytes | str) -> list:
    return [(f.line, f.column) for f in rule.check(source_of(data)).findings]


class TheParseRule(unittest.TestCase):
    rule = struct.Parses()

    def test_a_file_that_parses_is_applicable_with_no_finding(self):
        outcome = self.rule.check(source_of(HEADER + "x = 1\n"))
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, ())

    def test_each_kind_of_fault_has_its_own_fixed_words(self):
        cases = {
            "syntax": HEADER + "def f(:\n",
            "tokens": HEADER + "x = (1,\n",
            "nesting": HEADER + "x = " + "(" * 101 + "1" + ")" * 101 + "\n",
            "integer": HEADER + "x = 1" + "0" * 4000 + "\n",
        }
        details = {}
        for kind, text in cases.items():
            (found,) = self.rule.check(source_of(text)).findings
            details[kind] = found.detail
        self.assertEqual(
            details,
            {"syntax": "Python does not accept this syntax",
             "tokens": "Python does not accept this syntax",
             "nesting": "the nesting is deeper than the checker reads",
             "integer": "an integer literal has too many digits"},
        )

    def test_the_words_never_quote_the_file(self):
        text = f'{HEADER}x = "{SECRET}" +\n'
        (found,) = self.rule.check(source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)

    def test_a_file_that_is_not_text_is_not_applicable(self):
        outcome = self.rule.check(source_of(b"\xff\xfe\x00"))
        self.assertFalse(outcome.applicable)

    def test_a_file_with_a_newer_form_is_not_applicable(self):
        text = HEADER + 'x = t"a {b}"\n'
        self.assertFalse(self.rule.check(source_of(text)).applicable)

    def test_an_empty_file_parses(self):
        self.assertTrue(self.rule.check(source_of(b"")).applicable)

    def test_a_file_with_a_byte_order_mark_still_parses(self):
        data = b"\xef\xbb\xbf" + (HEADER + "x = 1\n").encode("utf-8")
        outcome = self.rule.check(source_of(data))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_a_file_with_carriage_returns_still_parses(self):
        data = (HEADER + "x = 1\n").replace("\n", "\r\n")
        self.assertEqual(self.rule.check(source_of(data)).findings, ())

    def test_every_profile_is_judged(self):
        for kind in ("script", "library", "test"):
            text = f"# python-kind: {kind}\ndef f(:\n"
            self.assertEqual(positions(self.rule, text), [(1, 1)])
        self.assertEqual(positions(self.rule, "def f(:\n"), [(1, 1)])


class TheNewerSyntaxRule(unittest.TestCase):
    rule = struct.NoNewerSyntax()

    def test_a_file_with_none_is_applicable_with_no_finding(self):
        outcome = self.rule.check(source_of(HEADER + "x = 1\n"))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_each_form_is_named_by_its_own_words(self):
        text = (HEADER + "def f[T=int](x: T) -> T:\n    return x\n"
                'y = t"a"\ntry:\n    pass\nexcept A, B:\n    pass\n')
        details = [f.detail for f in self.rule.check(source_of(text)).findings]
        self.assertEqual(
            details,
            ["type-parameter default is newer than 3.12",
             "template string is newer than 3.12",
             "except without brackets is newer than 3.12"],
        )

    def test_a_file_that_is_not_text_is_not_applicable(self):
        self.assertFalse(self.rule.check(source_of(b"\xff")).applicable)

    def test_a_file_that_does_not_parse_is_still_judged(self):
        outcome = self.rule.check(source_of(HEADER + "def f(:\n"))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_the_words_never_quote_the_file(self):
        text = f'{HEADER}x = t"{SECRET} {{y}}"\n'
        (found,) = self.rule.check(source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)

    def test_the_position_is_a_character_column(self):
        text = HEADER + 's = "\u00e9\u00e9"; x = t"a"\n'
        self.assertEqual(positions(self.rule, text), [(2, 15)])


class TheDeclarationRule(unittest.TestCase):
    rule = struct.DeclaresItsProfile()

    def test_a_declared_file_has_no_finding(self):
        for kind in ("script", "library", "test"):
            outcome = self.rule.check(source_of(f"# python-kind: {kind}\n"))
            self.assertEqual(outcome, base.Outcome(True, ()))

    def test_a_file_with_no_declaration_fails_at_line_1(self):
        self.assertEqual(positions(self.rule, "x = 1\n"), [(1, 1)])

    def test_a_file_that_is_not_text_has_no_declaration(self):
        self.assertEqual(positions(self.rule, b"\xff\xfe"), [(1, 1)])

    def test_the_words_do_not_quote_the_file(self):
        (found,) = self.rule.check(source_of(f"# {SECRET}\n")).findings
        self.assertNotIn(SECRET, found.detail)


SCRIPT = "#!/usr/bin/env python3\n# python-kind: script\n"
MAIN = "def main() -> int:\n    return 0\n"


def script(guard: str, body: str = MAIN) -> str:
    return SCRIPT + "import sys\n\n\n" + body + "\n\n" + guard


class TheEntryPointRule(unittest.TestCase):
    rule = struct.ScriptEntryPoint()

    def test_a_script_with_nothing_has_no_main_and_no_guard(self):
        self.assertEqual(positions(self.rule, SCRIPT), [(1, 1), (1, 1)])

    def test_a_library_or_a_file_with_no_profile_is_not_judged(self):
        for text in (HEADER + "x = 1\n", "x = 1\n", "# python-kind: test\n"):
            self.assertFalse(self.rule.check(source_of(text)).applicable)

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(self.rule.check(source_of(SCRIPT + "def (:\n"))
                         .applicable)

    def test_an_async_main_is_not_main(self):
        text = script('if __name__ == "__main__":\n    sys.exit(main())\n',
                      "async def main() -> int:\n    return 0\n")
        self.assertEqual(positions(self.rule, text), [(1, 1)])

    def test_a_main_inside_a_class_is_not_main(self):
        text = script('if __name__ == "__main__":\n    sys.exit(main())\n',
                      "class A:\n    def main(self):\n        return 0\n")
        self.assertEqual(positions(self.rule, text), [(1, 1)])

    def test_a_guard_that_does_something_else_is_not_the_guard(self):
        for body in ("pass", "return_value = main()", "raise ValueError",
                     "raise SystemExit(main()) from None",
                     "raise SystemExit", "sys.exit(main(), 1)",
                     "sys.exit(main()) or 1", "other.exit(main())",
                     "sys.exit(code=main())", "sys.exit(main(1))"):
            text = script(f'if __name__ == "__main__":\n    {body}\n')
            with self.subTest(body=body):
                self.assertEqual(len(positions(self.rule, text)), 1)

    def test_a_comparison_with_other_names_is_not_a_guard(self):
        text = script('if name == "__main__":\n    sys.exit(main())\n')
        self.assertEqual(positions(self.rule, text), [(1, 1)])
        text = script('if __name__ == "other":\n    sys.exit(main())\n')
        self.assertEqual(positions(self.rule, text), [(1, 1)])
        text = script('if __name__:\n    sys.exit(main())\n')
        self.assertEqual(positions(self.rule, text), [(1, 1)])

    def test_a_chained_comparison_is_not_the_exact_guard(self):
        text = script(
            'if __name__ == "__main__" == x:\n    sys.exit(main())\n')
        self.assertEqual(len(positions(self.rule, text)), 1)
        text = script('if __name__ != "__main__":\n    sys.exit(main())\n')
        self.assertEqual(len(positions(self.rule, text)), 1)

    def test_a_guard_that_is_first_is_reported_as_not_last(self):
        guard = 'if __name__ == "__main__":\n    sys.exit(main())\n'
        text = SCRIPT + "import sys\n\n\n" + guard + "\n\n" + MAIN
        self.assertEqual(positions(self.rule, text), [(6, 1)])

    def test_the_words_say_what_is_wrong(self):
        details = [f.detail for f in self.rule.check(source_of(SCRIPT))
                   .findings]
        self.assertEqual(details, ["the script has no `main` function",
                                   "the file has no `__main__` guard"])


class TheTopLevelRules(unittest.TestCase):
    library = struct.LibraryTopLevel()
    script_rule = struct.ScriptTopLevel()

    def test_a_file_that_does_not_parse_is_not_judged(self):
        for rule, header in ((self.library, HEADER), (self.script_rule,
                                                      SCRIPT)):
            outcome = rule.check(source_of(header + "def (:\n"))
            self.assertFalse(outcome.applicable)

    def test_an_empty_body_has_nothing_to_report(self):
        self.assertEqual(self.library.check(source_of(HEADER)),
                         base.Outcome(True, ()))
        self.assertEqual(self.script_rule.check(source_of(SCRIPT)),
                         base.Outcome(True, ()))

    def test_each_kind_of_profile_gets_its_own_rule(self):
        self.assertFalse(self.library.check(source_of(SCRIPT)).applicable)
        self.assertFalse(self.script_rule.check(source_of(HEADER)).applicable)

    def test_a_guard_is_found_whatever_its_comparison(self):
        for test in ('__name__ == "__main__"', '"__main__" == __name__',
                     '__name__ != "__main__"', '__name__ is "__main__"'):
            text = HEADER + f"if {test}:\n    pass\n"
            with self.subTest(test=test):
                (found,) = self.library.check(source_of(text)).findings
                self.assertEqual(found.detail,
                                 "a library or test has no `__main__` guard")

    def test_other_names_in_an_if_are_not_a_guard(self):
        for test in ("__name__", 'x == "__main__"', '__name__ == "x"', "x"):
            text = HEADER + f"if {test}:\n    pass\n"
            with self.subTest(test=test):
                (found,) = self.library.check(source_of(text)).findings
                self.assertIn("not an import", found.detail)

    def test_names_unpacked_with_a_star_are_constants(self):
        text = HEADER + "FIRST, *REST = [1, 2, 3]\n[A, B] = 1, 2\n"
        self.assertEqual(positions(self.library, text), [])

    def test_a_target_that_is_not_a_name_is_not_a_constant(self):
        text = HEADER + "first.x, *rest = [1, 2, 3]\n"
        self.assertEqual(positions(self.library, text), [(2, 1)])
        text = HEADER + "A = B.c = 1\n"
        self.assertEqual(positions(self.library, text), [(2, 1)])

    def test_typing_type_checking_is_allowed(self):
        text = HEADER + "import typing\nif typing.TYPE_CHECKING:\n    pass\n"
        self.assertEqual(positions(self.library, text), [])
        text = HEADER + "import typing\nif other.TYPE_CHECKING:\n    pass\n"
        self.assertEqual(positions(self.library, text), [(3, 1)])

    def test_an_annotated_name_is_a_constant_and_an_attribute_is_not(self):
        text = HEADER + "A: int = 1\nb.c: int = 1\n"
        self.assertEqual(positions(self.library, text), [(3, 1)])

    def test_the_docstring_may_only_be_first(self):
        text = HEADER + '"""Doc."""\n"""Again."""\n'
        self.assertEqual(positions(self.library, text), [(3, 1)])
        text = HEADER + "42\n"
        self.assertEqual(positions(self.library, text), [(2, 1)])
        text = HEADER + "b'bytes'\n"
        self.assertEqual(positions(self.library, text), [(2, 1)])

    def test_the_words_say_what_is_wrong(self):
        outcome = self.library.check(source_of(HEADER + "print(1)\n"))
        (found,) = outcome.findings
        self.assertEqual(
            found.detail,
            "a statement at module level that is not an import, a "
            "constant, a definition or `__all__`")

    def test_a_script_may_have_the_guard_and_a_library_may_not(self):
        text = "if __name__ == \"__main__\":\n    pass\n"
        self.assertEqual(positions(self.script_rule, SCRIPT + text), [])
        self.assertEqual(positions(self.library, HEADER + text), [(2, 1)])


class TheFamily(unittest.TestCase):
    def test_the_rules_are_listed_with_their_identifiers(self):
        self.assertEqual(
            sorted(cls.id for cls in struct.RULES),
            ["PYT-STRUCT-001", "PYT-STRUCT-002", "PYT-STRUCT-003",
             "PYT-STRUCT-004", "PYT-STRUCT-008", "PYT-STRUCT-009"],
        )

    def test_each_rule_applies_to_the_profiles_of_the_standard(self):
        profiles = {cls.id[-3:]: cls.profiles for cls in struct.RULES}
        self.assertEqual(
            profiles,
            {"001": ("S", "L", "T"), "002": ("S", "L", "T"),
             "003": ("S",), "004": ("L", "T"), "008": ("S",),
             "009": ("S", "L", "T")},
        )
