# python-kind: test
"""Tests of the rules in rules/naming.py."""

import unittest

from javacheck.rules import naming
from javacheck.sources import Source
from javacheck.syntax import parse


def places(rule, body, kind="library", package="package com.example;\n"):
    """Run a rule and list where it reports.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.
        package: The package line before the body.

    Returns:
        The line and column of each finding.
    """
    data = f"// java-kind: {kind}\n\n{package}{body}\n".encode("utf-8")
    source = Source("A.java", data, parse.parse(data))
    outcome = rule().check(source)
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]


def found(rule, body, **kwargs):
    """Run a rule and list where it reports.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        **kwargs: The other options of `run`.

    Returns:
        The line and column of each finding.
    """
    return places(rule, body, **kwargs)[1]


class TheName001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name001, naming.RULES)

    def test_a_file_with_no_type_is_not_applicable(self):
        self.assertEqual(places(naming.Name001, ""), (False, []))

    def test_a_single_capital_passes(self):
        self.assertEqual(found(naming.Name001, "class A { }"), [])

    def test_a_dollar_fails(self):
        self.assertEqual(found(naming.Name001, "class A$B { }"), [(4, 7)])

    def test_the_detail_names_no_value(self):
        data = b"// java-kind: library\nclass q9z7 { }\n"
        source = Source("A.java", data, parse.parse(data))
        detail = naming.Name001().check(source).findings[0].detail
        self.assertNotIn("q9z7", detail)


class TheName002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name002, naming.RULES)

    def test_a_file_with_only_constructors_is_not_applicable(self):
        self.assertEqual(
            places(naming.Name002, "class A { A() { } }"), (False, [])
        )

    def test_a_test_may_use_underscores(self):
        body = "class A { void a_b() { } }"
        self.assertEqual(found(naming.Name002, body, kind="test"), [])

    def test_a_library_may_not(self):
        body = "class A { void a_b() { } }"
        self.assertEqual(found(naming.Name002, body), [(4, 16)])

    def test_a_single_letter_method_passes(self):
        self.assertEqual(found(naming.Name002, "class A { void a() { } }"), [])

    def test_an_application_may_not_use_underscores(self):
        body = "class A { void a_b() { } }"
        self.assertEqual(
            found(naming.Name002, body, kind="application"), [(4, 16)]
        )


class TheName003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name003, naming.RULES)

    def test_a_file_with_no_value_is_not_applicable(self):
        self.assertEqual(places(naming.Name003, "class A { }"), (False, []))

    def test_a_counter_in_a_for_header_is_judged(self):
        body = "class A { void f() { for (int Bad = 0; Bad < 1; Bad++) { } } }"
        self.assertEqual(found(naming.Name003, body), [(4, 31)])

    def test_two_names_of_one_declaration_are_two_findings(self):
        self.assertEqual(
            found(naming.Name003, "class A { int Aa, Bb; }"),
            [(4, 15), (4, 19)],
        )

    def test_a_resource_variable_is_judged(self):
        body = "class A { void f() { try (var Res = open()) { } } }"
        self.assertEqual(found(naming.Name003, body), [(4, 31)])

    def test_a_resource_that_names_an_existing_variable_is_not_a_declaration(
        self,
    ):
        body = "class A { void f(Open held) { try (held) { } } }"
        self.assertEqual(found(naming.Name003, body), [])

    def test_a_static_final_field_in_either_style_passes(self):
        body = (
            "class A { final static int MAX_SIZE = 1; static final "
            "int top = 1; }"
        )
        self.assertEqual(found(naming.Name003, body), [])

    def test_a_static_final_field_in_neither_fails(self):
        body = "class A { static final int Max_Size = 1; }"
        self.assertEqual(found(naming.Name003, body), [(4, 28)])

    def test_a_method_parameter_with_a_digit_passes(self):
        self.assertEqual(
            found(naming.Name003, "class A { void f(int a2) { } }"), []
        )


class TheName004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name004, naming.RULES)

    def test_a_file_with_no_constant_is_not_applicable(self):
        self.assertEqual(
            places(naming.Name004, "class A { int count; }"), (False, [])
        )

    def test_a_field_that_is_not_static_final_is_not_applicable(self):
        self.assertEqual(
            places(naming.Name004, "class A { static int Bad = 1; }"),
            (False, []),
        )

    def test_a_private_static_final_primitive_is_judged(self):
        self.assertEqual(
            found(
                naming.Name004, "class A { private static final int bad = 1; }"
            ),
            [(4, 36)],
        )

    def test_a_constant_in_the_right_style_passes(self):
        self.assertEqual(
            places(
                naming.Name004, "class A { static final int MAX_SIZE = 1; }"
            ),
            (True, []),
        )

    def test_a_listed_java_lang_name_needs_no_import(self):
        body = 'class A { static final String bad = ""; }'
        self.assertEqual(found(naming.Name004, body), [(4, 31)])

    def test_a_listed_name_declared_in_the_file_is_not_a_jdk_name(self):
        body = "class A { static final String bad = null; class String { } }"
        self.assertEqual(found(naming.Name004, body), [])

    def test_a_listed_name_imported_from_the_right_package_is_judged(self):
        body = (
            "import java.time.Instant;\nclass A { static final "
            "Instant bad = null; }"
        )
        self.assertEqual(found(naming.Name004, body), [(5, 32)])

    def test_a_listed_name_from_the_wrong_package_is_not_judged(self):
        body = (
            "import java.util.Instant;\nclass A { static final "
            "Instant bad = null; }"
        )
        self.assertEqual(found(naming.Name004, body), [])

    def test_a_listed_name_in_the_wrong_package_written_in_full_is_not_judged(
        self,
    ):
        body = "class A { static final java.util.Path bad = null; }"
        self.assertEqual(found(naming.Name004, body), [])

    def test_a_listed_name_written_in_full_is_judged(self):
        body = "class A { static final java.nio.file.Path bad = null; }"
        self.assertEqual(found(naming.Name004, body), [(4, 43)])

    def test_an_array_is_not_judged_by_type_or_by_brackets(self):
        body = (
            "class A { static final int[] bad = null; static final "
            "int other[] = null; }"
        )
        self.assertEqual(found(naming.Name004, body), [])

    def test_an_unlisted_class_is_not_judged(self):
        body = "class A { static final Object bad = null; }"
        self.assertEqual(found(naming.Name004, body), [])

    def test_serial_version_uid_is_exempt_and_only_that_name(self):
        body = (
            "class A { static final long serialVersionUID = 1; static "
            "final long serialVersionUid = 1; }"
        )
        self.assertEqual(found(naming.Name004, body), [(4, 69)])

    def test_the_second_name_of_a_declaration_is_judged(self):
        body = "class A { static final int ONE = 1, two = 2; }"
        self.assertEqual(found(naming.Name004, body), [(4, 37)])


class TheName005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name005, naming.RULES)

    def test_an_enum_without_constants_is_not_applicable(self):
        self.assertEqual(places(naming.Name005, "enum A { ; }"), (False, []))

    def test_digits_after_the_first_letter_pass(self):
        self.assertEqual(found(naming.Name005, "enum A { ONE_2, B }"), [])


class TheName006Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name006, naming.RULES)

    def test_a_file_with_no_package_is_not_applicable(self):
        self.assertEqual(
            places(naming.Name006, "class A { }", package=""), (False, [])
        )

    def test_a_package_of_two_lower_case_parts_passes(self):
        self.assertEqual(
            places(naming.Name006, "class A { }", package="package a.b;\n"),
            (True, []),
        )

    def test_an_annotation_before_the_package_does_not_move_the_finding(self):
        data = b"// java-kind: library\n\n@Deprecated\npackage Bad;\n"
        source = Source("package-info.java", data, parse.parse(data))
        outcome = naming.Name006().check(source)
        self.assertEqual(
            [(finding.line, finding.column) for finding in outcome.findings],
            [(4, 9)],
        )


class TheName007Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name007, naming.RULES)

    def test_a_file_with_no_type_variable_is_not_applicable(self):
        self.assertEqual(places(naming.Name007, "class A { }"), (False, []))

    def test_the_forms_that_pass(self):
        for name in ("T", "K", "T2", "T9", "RequestT", "TT", "AT"):
            with self.subTest(name=name):
                self.assertEqual(
                    found(naming.Name007, f"class A<{name}> {{ }}"), []
                )

    def test_the_forms_that_fail(self):
        for name in (
            "t",
            "T12",
            "Item",
            "requestT",
            "Requestt",
            "t1",
            "A_T",
            "T_",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    found(naming.Name007, f"class A<{name}> {{ }}"), [(4, 9)]
                )

    def test_a_bound_is_judged_once_at_the_declaration(self):
        body = "class A<T extends Comparable<T>> { }"
        self.assertEqual(found(naming.Name007, body), [])

    def test_a_test_is_judged_too(self):
        self.assertEqual(
            found(naming.Name007, "class A<Item> { }", kind="test"), [(4, 9)]
        )

    def test_the_detail_names_no_value(self):
        data = b"// java-kind: library\nclass A<Qz9x> { }\n"
        source = Source("A.java", data, parse.parse(data))
        self.assertNotIn(
            "Qz9x", naming.Name007().check(source).findings[0].detail
        )


class TheName008Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name008, naming.RULES)

    def test_an_ascii_file_passes(self):
        self.assertEqual(
            places(naming.Name008, "class A_1 { int b_2; }"), (True, [])
        )

    def test_a_dollar_fails_at_its_token(self):
        self.assertEqual(
            found(naming.Name008, "class A { int a$b; }"), [(4, 15)]
        )

    def test_a_use_is_judged_as_well_as_a_declaration(self):
        body = "class A { int a$b; int c() { return a$b; } }"
        self.assertEqual(found(naming.Name008, body), [(4, 15), (4, 37)])

    def test_a_unicode_escape_is_judged_as_the_character_it_stands_for(self):
        self.assertEqual(
            found(naming.Name008, "class A { int caf\\u00e9; }"), [(4, 15)]
        )

    def test_an_escape_for_an_ascii_letter_passes(self):
        self.assertEqual(found(naming.Name008, "class A { int \\u0061; }"), [])

    def test_a_non_ascii_character_in_a_literal_or_comment_passes(self):
        body = "class A { String s = \"é$\"; /* é$ */ char c = 'é'; }"
        self.assertEqual(found(naming.Name008, body), [])

    def test_a_keyword_is_not_an_identifier(self):
        self.assertEqual(found(naming.Name008, "class A { int _; }"), [])

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        self.assertEqual(
            places(naming.Name008, "class A { int a$b }"), (False, [])
        )


class TheName009Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name009, naming.RULES)

    def test_a_file_with_no_declaration_is_not_applicable(self):
        self.assertEqual(places(naming.Name009, ""), (False, []))

    def test_a_method_a_type_a_constant_and_a_label_are_judged(self):
        cases = {
            "method": "class Aa { void m() { } }",
            "type": "class Aa { class B { } }",
            "enum constant": "enum Aa { X }",
            "label": "class Aa { void run() { a: while (true) { break a; } "
            "} }",
        }
        for label, body in cases.items():
            with self.subTest(label=label):
                self.assertEqual(len(found(naming.Name009, body)), 1)

    def test_a_use_of_a_name_is_not_judged(self):
        body = (
            "class Aa { int count; int run() { return count + this.count; } }"
        )
        self.assertEqual(found(naming.Name009, body), [])

    def test_a_constructor_is_not_judged_for_its_type_name(self):
        self.assertEqual(found(naming.Name009, "class Aa { Aa() { } }"), [])

    def test_a_counter_in_the_header_of_a_basic_for_passes(self):
        body = (
            "class Aa { void run() { for (int i = 0, j = 1; i < j; "
            "i++) { } } }"
        )
        self.assertEqual(found(naming.Name009, body), [])

    def test_a_counter_in_a_for_header_is_judged_beside_another_letter(self):
        body = (
            "class Aa { void run() { for (int i = 0, n = 1; i < n; "
            "i++) { } } }"
        )
        self.assertEqual(found(naming.Name009, body), [(4, 41)])

    def test_a_counter_of_an_enhanced_for_is_judged(self):
        body = "class Aa { void run(int[] xs) { for (int i : xs) { } } }"
        self.assertEqual(found(naming.Name009, body), [(4, 42)])


class TheName009RuleSecond(unittest.TestCase):
    def test_a_counter_inside_the_body_of_a_for_is_judged(self):
        body = "class Aa { void run() { for (;;) { int i = 0; } } }"
        self.assertEqual(found(naming.Name009, body), [(4, 40)])

    def test_e_is_allowed_for_a_catch_parameter_only(self):
        body = (
            "class Aa { void run() { try { } catch (Exception e) { } "
            "int e = 0; } }"
        )
        self.assertEqual(len(found(naming.Name009, body)), 1)

    def test_a_lambda_parameter_passes_and_a_variable_in_its_body_fails(self):
        body = (
            "class Aa { Runnable fn = () -> { int x = 0; }; Fn gn = a -> a; }"
        )
        self.assertEqual(len(found(naming.Name009, body)), 1)

    def test_a_resource_is_judged(self):
        body = "class Aa { void run() { try (var r = open()) { } } }"
        self.assertEqual(len(found(naming.Name009, body)), 1)

    def test_a_name_of_two_characters_passes(self):
        self.assertEqual(
            found(naming.Name009, "class Aa { int x1; int _a; }"), []
        )

    def test_an_underscore_is_not_a_letter(self):
        self.assertEqual(found(naming.Name009, "class Aa { int _; }"), [])

    def test_a_non_ascii_letter_is_not_a_single_ascii_letter(self):
        self.assertEqual(found(naming.Name009, "class Aa { int é; }"), [])

    def test_a_test_is_judged_too(self):
        self.assertEqual(
            found(naming.Name009, "class Aa { int x; }", kind="test"),
            [(4, 16)],
        )


class TheName010Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming.Name010, naming.RULES)

    def test_it_is_for_a_test_only(self):
        self.assertEqual(naming.Name010.profiles, ("T",))

    def test_a_file_with_no_type_is_not_applicable(self):
        self.assertEqual(places(naming.Name010, "", kind="test"), (False, []))

    def test_the_endings_that_pass(self):
        for name in ("ATest", "ATests", "AIT", "Test", "IT"):
            with self.subTest(name=name):
                body = f"class {name} {{ }}"
                self.assertEqual(
                    places(naming.Name010, body, kind="test"), (True, [])
                )

    def test_the_endings_that_fail(self):
        for name in ("A", "TestA", "ATestCase", "Atest", "AIt", "ATESTS"):
            with self.subTest(name=name):
                body = f"class {name} {{ }}"
                self.assertEqual(
                    found(naming.Name010, body, kind="test"), [(4, 7)]
                )

    def test_only_the_first_top_level_type_is_judged(self):
        body = "class ATest { }\nclass B { }"
        self.assertEqual(found(naming.Name010, body, kind="test"), [])
        body = "class B { }\nclass ATest { }"
        self.assertEqual(found(naming.Name010, body, kind="test"), [(4, 7)])

    def test_a_library_is_not_judged(self):
        self.assertEqual(places(naming.Name010, "class A { }"), (False, []))

    def test_an_enum_is_judged_like_a_class(self):
        self.assertEqual(
            found(naming.Name010, "enum A { X }", kind="test"), [(4, 6)]
        )
