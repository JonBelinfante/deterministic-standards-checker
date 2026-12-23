# python-kind: test
"""Tests of the rules in rules/toplevel.py (STRUCT-004 to 011)."""

import unittest

from javacheck.rules import toplevel
from javacheck.sources import Source
from javacheck.syntax import parse

PACKAGE = "package com.example;\n"


def judge(rule_class, text, kind="application", path="A.java"):
    """Give the line and column of each finding of a rule in a text.

    Args:
        rule_class: The rule class.
        text: The Java text after the kind line.
        kind: The kind line's value, or None for no kind line.
        path: The path the file is judged under.

    Returns:
        The line and column of each finding.
    """
    head = "" if kind is None else f"// java-kind: {kind}\n"
    data = (head + text).encode("utf-8")
    source = Source(path, data, parse.parse(data))
    outcome = rule_class().check(source)
    return [(found.line, found.column) for found in outcome.findings]


def main_of(signature, extra=""):
    """Make a class with one method written as the signature says.

    Args:
        signature: The head of the method.
        extra: Members to add after it.

    Returns:
        The text of the file.
    """
    return f"{PACKAGE}class A {{\n{signature} {{ }}\n{extra}}}\n"


class TheStruct004Rule(unittest.TestCase):
    def judged(self, text, **kwargs):
        return judge(toplevel.Struct004, text, **kwargs)

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(toplevel.Struct004, toplevel.RULES)

    def test_a_qualified_string_is_accepted(self):
        text = main_of("public static void main(java.lang.String[] a)")
        self.assertEqual(self.judged(text), [])

    def test_a_string_with_type_arguments_is_not_accepted(self):
        text = main_of("public static void main(String<A>[] a)")
        self.assertEqual(len(self.judged(text)), 1)

    def test_another_element_type_is_wrong(self):
        text = main_of("public static void main(Object[] a)")
        self.assertEqual(self.judged(text), [(4, 20)])

    def test_two_dimensions_are_wrong(self):
        for signature in (
            "public static void main(String[][] a)",
            "public static void main(String[]... a)",
            "public static void main(String[] a[])",
        ):
            with self.subTest(signature=signature):
                self.assertEqual(self.judged(main_of(signature)), [(4, 20)])

    def test_a_primitive_parameter_is_wrong(self):
        text = main_of("public static void main(int[] a)")
        self.assertEqual(self.judged(text), [(4, 20)])

    def test_a_main_in_an_enum_counts(self):
        text = (
            PACKAGE + "enum A { ONE;\n"
            "public static void main(String[] a) { } }\n"
        )
        self.assertEqual(self.judged(text), [])

    def test_only_the_first_top_level_type_is_judged(self):
        text = (
            PACKAGE + "class A {\n"
            "public static void main(String[] a) { } }\n"
            "class B { void main() { } }\n"
        )
        self.assertEqual(self.judged(text), [])

    def test_an_abstract_main_without_a_body_is_wrong(self):
        text = f"{PACKAGE}interface A {{\nvoid main(String[] a);\n}}\n"
        self.assertEqual(self.judged(text), [(4, 6)])

    def test_a_library_is_not_judged(self):
        text = main_of("void run()")
        self.assertEqual(self.judged(text, kind="library"), [])


class TheStruct005Rule(unittest.TestCase):
    def judged(self, text, **kwargs):
        kwargs.setdefault("kind", "library")
        return judge(toplevel.Struct005, text, **kwargs)

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(toplevel.Struct005, toplevel.RULES)

    def test_a_main_in_an_anonymous_class_fails(self):
        text = (
            f"{PACKAGE}class A {{\nObject f() {{ return new Object() {{\n"
            "void main() { } }; }\n}\n"
        )
        self.assertEqual(self.judged(text), [(5, 6)])

    def test_a_main_in_an_enum_fails(self):
        text = f"{PACKAGE}enum A {{ ONE;\nvoid main() {{ }} }}\n"
        self.assertEqual(self.judged(text, kind="test"), [(4, 6)])

    def test_an_application_is_not_judged(self):
        text = main_of("void main()")
        self.assertEqual(self.judged(text, kind="application"), [])


class TheStruct006Rule(unittest.TestCase):
    def judged(self, text, **kwargs):
        return judge(toplevel.Struct006, text, **kwargs)

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(toplevel.Struct006, toplevel.RULES)

    def test_a_package_with_annotations_is_a_package(self):
        text = "@Deprecated package com.example;\nclass A { }\n"
        self.assertEqual(self.judged(text, kind="library"), [])

    def test_an_empty_file_has_no_package(self):
        self.assertEqual(self.judged(""), [(1, 1)])

    def test_an_unnamed_package_fails_in_every_profile(self):
        for kind in ("application", "library", "test", None):
            with self.subTest(kind=kind):
                found = self.judged("class A { }\n", kind=kind)
                self.assertEqual(found, [(1, 1)])


class TheStruct007Rule(unittest.TestCase):
    def judged(self, text, **kwargs):
        return judge(toplevel.Struct007, text, **kwargs)

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(toplevel.Struct007, toplevel.RULES)

    def test_package_info_with_no_type_is_exempt_in_any_folder(self):
        text = f"{PACKAGE}"
        self.assertEqual(self.judged(text, path="a/b/package-info.java"), [])

    def test_a_look_alike_file_name_is_not_exempt(self):
        for path in (
            "my-package-info.java",
            "package-info.java.java",
            "Package-info.java",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.judged(PACKAGE, path=path), [(1, 1)])

    def test_package_info_with_two_types_gets_a_finding_for_the_second(self):
        text = f"{PACKAGE}class A {{ }}\nclass B {{ }}\n"
        found = self.judged(text, path="package-info.java")
        self.assertEqual(found, [(4, 7)])

    def test_an_annotation_type_after_a_class_fails_at_its_name(self):
        text = f"{PACKAGE}class A {{ }}\n@interface B {{ }}\n"
        self.assertEqual(self.judged(text), [(4, 12)])


class TheStruct011Rule(unittest.TestCase):
    def judged(self, text, **kwargs):
        return judge(toplevel.Struct011, text, **kwargs)

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(toplevel.Struct011, toplevel.RULES)

    def test_a_type_with_no_methods_has_no_finding(self):
        self.assertEqual(self.judged(f"{PACKAGE}class A {{ int x; }}\n"), [])

    def test_a_stray_semicolon_between_overloads_is_no_member(self):
        text = (
            PACKAGE + "class A {\nvoid f() { };\nvoid f(int a) { }\n}\n"
        )
        self.assertEqual(self.judged(text), [])

    def test_a_third_name_after_two_separated_ones_gives_two_findings(self):
        text = (
            PACKAGE + "class A {\nvoid f() { }\nint x;\nvoid f(int a) { }\n"
            "int y;\nvoid f(long a) { }\n}\n"
        )
        self.assertEqual(self.judged(text), [(6, 6), (8, 6)])

    def test_a_method_of_an_anonymous_class_is_not_a_method_of_the_outer(self):
        text = (
            PACKAGE + "class A {\n"
            "void f() { new Object() { void g() { } }; }\n"
            "void g() { }\n}\n"
        )
        self.assertEqual(self.judged(text), [])

    def test_the_overloads_of_an_enum_constant_body_are_judged(self):
        text = (
            PACKAGE + "enum A { ONE {\nvoid f() { }\nint x;\n"
            "void f(int a) { }\n};\n}\n"
        )
        self.assertEqual(self.judged(text), [(6, 6)])

    def test_an_enum_constant_with_no_body_is_fine(self):
        text = PACKAGE + "enum A { ONE, TWO(1);\nA() { }\nA(int a) { }\n}\n"
        self.assertEqual(self.judged(text), [])

    def test_a_compact_constructor_between_overloads_separates_them(self):
        text = (
            f"{PACKAGE}record A(int n) {{\nvoid f() {{ }}\nA {{ }}\n"
            "void f(int a) { }\n}\n"
        )
        self.assertEqual(self.judged(text), [(6, 6)])
