# python-kind: test
"""Tests of the rules in rules/structure.py."""

import unittest

from javacheck.rules import structure
from javacheck.sources import Source
from javacheck.syntax import parse

KIND = b"// java-kind: library\n"


def source_of(data):
    """Make a source from bytes.

    Args:
        data: The bytes of the file.

    Returns:
        The source of the file.
    """
    return Source("A.java", data, parse.parse(data))


def places(rule, data):
    """Run a rule and list where it reports.

    Args:
        rule: The rule class to check with.
        data: The bytes of the file.

    Returns:
        The line and column of each finding.
    """
    outcome = rule().check(source_of(data))
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]


def newer(body):
    """Wrap a body in a file that uses a newer form.

    Args:
        body: The Java source after the header.

    Returns:
        The source of the file.
    """
    return places(structure.Struct002, KIND + body.encode("utf-8"))


class TheStruct001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(structure.Struct001, structure.RULES)

    def test_a_file_that_parses_passes(self):
        self.assertEqual(
            places(structure.Struct001, KIND + b"class A { }\n"), (True, [])
        )

    def test_a_file_that_does_not_parse_fails_at_the_start(self):
        data = KIND + b"class A {\n    int ;\n"
        self.assertEqual(places(structure.Struct001, data), (True, [(1, 1)]))

    def test_one_finding_for_many_errors(self):
        data = KIND + b"class A { int ; int ; } }\n"
        self.assertEqual(places(structure.Struct001, data)[1], [(1, 1)])

    def test_the_detail_names_the_kind_of_error_and_no_value(self):
        data = KIND + b"class A { int q9z7VALUE = ; }\n"
        found = structure.Struct001().check(source_of(data)).findings[0]
        self.assertIn("Java 21", found.detail)
        self.assertNotIn("q9z7VALUE", found.detail)

    def test_a_module_declaration_fails(self):
        self.assertEqual(
            places(structure.Struct001, KIND + b"module m { }\n")[1], [(1, 1)]
        )

    def test_newer_syntax_is_not_this_rules(self):
        data = KIND + b"class A { void f() { int _ = 1; } }\n"
        self.assertEqual(places(structure.Struct001, data), (False, []))

    def test_a_file_that_is_not_utf8_is_not_judged(self):
        self.assertEqual(
            places(structure.Struct001, b"\xff\xfe class A { }\n"), (False, [])
        )

    def test_a_newer_form_beside_another_error_is_not_newer(self):
        data = KIND + b"class A { void f() { int _ = 1 } }\n"
        self.assertEqual(places(structure.Struct001, data), (True, [(1, 1)]))
        self.assertEqual(places(structure.Struct002, data), (False, []))


class TheStruct002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(structure.Struct002, structure.RULES)

    def test_a_file_in_java_21_passes(self):
        self.assertEqual(newer("class A { int a_b; int _c; }\n"), (True, []))

    def test_an_unnamed_variable_is_reported_at_the_underscore(self):
        self.assertEqual(
            newer("class A {\n  void f() { int _ = 1; }\n}\n"),
            (True, [(3, 18)]),
        )

    def test_each_underscore_is_a_finding(self):
        text = (
            "class A {\n  void f(Object o) { if (o instanceof R(_, "
            "_)) { } }\n}\n"
        )
        self.assertEqual(newer(text), (True, [(3, 41), (3, 44)]))

    def test_an_underscore_beside_a_lambda_parameter_list(self):
        self.assertEqual(
            newer("class A { Object f = (_, b) -> b; }\n")[1], [(2, 23)]
        )

    def test_a_template_is_reported_at_its_processor(self):
        text = 'class A {\n  String s = STR."a \\{x}";\n}\n'
        self.assertEqual(newer(text), (True, [(3, 14)]))

    def test_a_template_with_no_processor_is_reported_at_the_string(self):
        self.assertEqual(
            newer('class A { String s = "a \\{x}"; }\n')[1], [(2, 22)]
        )

    def test_import_module_is_reported_at_import(self):
        self.assertEqual(
            newer("import module java.base;\nclass A { }\n"), (True, [(2, 1)])
        )

    def test_a_compact_source_method_is_reported_at_its_name(self):
        self.assertEqual(newer("void main() { }\n"), (True, [(2, 6)]))

    def test_a_compact_source_field_is_reported_at_its_first_name(self):
        self.assertEqual(newer("int a = 1, b = 2;\n"), (True, [(2, 5)]))


class TheStruct002RuleSecond(unittest.TestCase):
    def test_only_the_first_top_level_member_is_reported(self):
        self.assertEqual(newer("int a;\nvoid main() { }\n")[1], [(2, 5)])

    def test_each_statement_before_super_is_reported(self):
        text = (
            "class A extends B {\n  A() {\n    f();\n    int x = 1;\n "
            "   super(x);\n  }\n}\n"
        )
        self.assertEqual(newer(text), (True, [(4, 5), (5, 5)]))

    def test_a_statement_before_this_is_reported(self):
        text = "class A {\n  A() { }\n  A(int a) { f(); this(); }\n}\n"
        self.assertEqual(newer(text)[1], [(4, 14)])

    def test_a_primitive_pattern_is_reported_at_the_type(self):
        text = (
            "class A {\n  boolean f(Object o) { return o instanceof "
            "int i; }\n}\n"
        )
        self.assertEqual(newer(text)[1], [(3, 45)])

    def test_every_primitive_pattern_of_a_switch_is_reported(self):
        text = (
            "class A {\n  void f(Object o) {\n    switch (o) {\n"
            "      case int i -> { }\n      case final long n -> { }\n      de"
            "fault -> { }\n"
            "    }\n  }\n}\n"
        )
        self.assertEqual(newer(text)[1], [(5, 12), (6, 18)])

    def test_what_stays_java_21(self):
        for text in (
            "record R(int x) { }\nclass A { boolean f(Object o) { "
            "return o instanceof R(int x); } }\n",
            "class A { boolean f(Object o) { return o instanceof "
            "int[] a; } }\n",
            "class A { int f(int n) { switch (n) { case 1: return "
            "1; default: return 2; } } }\n",
            "interface A { }\n",
            "enum A { X }\n",
            "",
        ):
            with self.subTest(text=text):
                self.assertEqual(newer(text), (True, []))

    def test_a_file_that_does_not_parse_is_not_judged(self):
        data = KIND + b"class A { void f() { int _ = compute() } }\n"
        self.assertEqual(places(structure.Struct002, data), (False, []))

    def test_a_file_that_is_not_utf8_is_not_judged(self):
        self.assertEqual(
            places(structure.Struct002, b"\xff class A { }\n"), (False, [])
        )

    def test_the_detail_quotes_no_value(self):
        text = "class A { void f() { int _ = q9z7VALUE; } }\n"
        data = KIND + text.encode("utf-8")
        found = structure.Struct002().check(source_of(data)).findings[0]
        self.assertNotIn("q9z7VALUE", found.detail)


class TheStruct003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(structure.Struct003, structure.RULES)

    def test_each_kind_passes(self):
        for kind in ("application", "library", "test"):
            with self.subTest(kind=kind):
                data = f"// java-kind: {kind}\nclass A {{ }}\n".encode("utf-8")
                self.assertEqual(places(structure.Struct003, data), (True, []))

    def test_no_declaration_fails_at_the_start(self):
        self.assertEqual(
            places(structure.Struct003, b"class A { }\n"), (True, [(1, 1)])
        )

    def test_the_line_must_be_exactly_right(self):
        for line in (
            "// java-kind: script",
            "// java-kind: Library",
            "//java-kind: library",
            "// java-kind:library",
            " // java-kind: library",
            "// java-kind: library.",
            "// java-kind: library ",
            "// java-kind: library\t",
            "// java-kind: library test",
            "/* java-kind: library */",
        ):
            with self.subTest(line=line):
                data = f"{line}\nclass A {{ }}\n".encode("utf-8")
                self.assertEqual(
                    places(structure.Struct003, data), (True, [(1, 1)])
                )

    def test_only_line_1_counts(self):
        data = b"\n// java-kind: library\nclass A { }\n"
        self.assertEqual(places(structure.Struct003, data), (True, [(1, 1)]))

    def test_the_line_ends_at_cr_or_crlf(self):
        for end in ("\r\n", "\r"):
            with self.subTest(end=end):
                data = f"// java-kind: library{end}class A {{ }}{end}".encode(
                    "utf-8"
                )
                self.assertEqual(places(structure.Struct003, data), (True, []))

    def test_a_byte_order_mark_is_absent_for_this_rule(self):
        data = b"\xef\xbb\xbf// java-kind: library\nclass A { }\n"
        self.assertEqual(places(structure.Struct003, data), (True, []))

    def test_a_file_that_does_not_parse_or_is_newer_is_not_judged(self):
        for data in (
            b"class A {\n",
            b"void main() { }\n",
            b"\xff class A { }\n",
        ):
            with self.subTest(data=data):
                self.assertEqual(
                    places(structure.Struct003, data), (False, [])
                )

    def test_a_file_with_no_declaration_gets_only_the_rules_for_every_kind(
        self,
    ):
        rule = structure.Struct003()
        self.assertEqual(set(rule.profiles), {"A", "L", "T"})
        self.assertTrue(rule.applies_to(None))
