# python-kind: test
"""Tests of the rules in rules/naming_members.py."""

import unittest

from javacheck.rules import naming_members
from javacheck.sources import Source
from javacheck.syntax import parse


def places(body, kind="library"):
    """Run a rule and list where it reports.

    Args:
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The line and column of each finding.
    """
    data = f"// java-kind: {kind}\n\npackage com.example;\n{body}\n".encode(
        "utf-8"
    )
    source = Source("A.java", data, parse.parse(data))
    outcome = naming_members.Name011().check(source)
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]


def found(body, **kwargs):
    """Run a rule and list where it reports.

    Args:
        body: The Java source after the header.
        **kwargs: The other options of `run`.

    Returns:
        The line and column of each finding.
    """
    return places(body, **kwargs)[1]


class TheName011Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(naming_members.Name011, naming_members.RULES)

    def test_it_is_for_an_application_and_a_library(self):
        self.assertEqual(naming_members.Name011.profiles, ("A", "L"))

    def test_a_file_with_no_method_is_not_applicable(self):
        self.assertEqual(places("class A { }"), (False, []))

    def test_a_verb_passes_and_a_noun_fails(self):
        self.assertEqual(found("class A { void run(int a) { } }"), [])
        self.assertEqual(found("class A { void item(int a) { } }"), [(4, 16)])

    def test_the_first_word_is_cut_at_a_capital_a_digit_or_an_underscore(self):
        for name in ("addItem", "add2", "add_item"):
            with self.subTest(name=name):
                self.assertEqual(
                    found(f"class A {{ void {name}(int a) {{ }} }}"), []
                )

    def test_a_name_with_no_first_word_fails(self):
        for name in ("Add", "_add", "a1", "ADD"):
            with self.subTest(name=name):
                self.assertEqual(
                    found(f"class A {{ void {name}(int a) {{ }} }}"), [(4, 16)]
                )

    def test_a_listed_word_that_is_a_prefix_of_another_fails(self):
        self.assertEqual(found("class A { void issue(int a) { } }"), [(4, 16)])

    def test_an_override_is_not_judged_even_when_qualified(self):
        self.assertEqual(
            found("class A { @Override void item(int a) { } }"), []
        )
        self.assertEqual(
            found("class A { @java.lang.Override void item(int a) { } }"), []
        )
        self.assertEqual(
            found("class A { @Deprecated void item(int a) { } }"), [(4, 28)]
        )

    def test_the_object_methods_are_not_judged(self):
        body = (
            "class A { boolean equals(Object o) { return true; } "
            'int hashCode() { return 1; } String toString() { return ""; } }'
        )
        self.assertEqual(found(body), [])
        self.assertEqual(
            found(
                "class A { boolean equals(java.lang.Object o) { "
                "return true; } }"
            ),
            [],
        )

    def test_the_object_methods_with_other_shapes_are_judged(self):
        self.assertEqual(
            found("class A { void equals(String o) { } }"), [(4, 16)]
        )
        self.assertEqual(
            found("class A { void equals(int[] o) { } }"), [(4, 16)]
        )
        self.assertEqual(
            found("class A { void equals(int o) { } }"), [(4, 16)]
        )
        self.assertEqual(found("class A { void equals() { } }"), [(4, 16)])

    def test_main_and_builder_are_not_judged(self):
        self.assertEqual(found("class A { void main(String[] a) { } }"), [])
        self.assertEqual(
            found("class A { void builder(int a, int b) { } }"), []
        )

    def test_a_method_whose_first_word_is_on_or_new_is_not_judged(self):
        body = "class A { void onClick(int a) { } void newItem(int a) { } }"
        self.assertEqual(found(body), [])


class TheName011RuleSecond(unittest.TestCase):
    def test_a_method_with_no_parameters_and_a_result_is_not_judged(self):
        self.assertEqual(found("class A { int total() { return 1; } }"), [])
        self.assertEqual(found("class A { void total() { } }"), [(4, 16)])
        self.assertEqual(
            found("class A { int total(int a) { return 1; } }"), [(4, 15)]
        )

    def test_a_method_with_no_parameters_named_for_a_field_is_not_judged(self):
        self.assertEqual(found("class A { int total; void total() { } }"), [])
        self.assertEqual(
            found("class A { int total; void total(int a) { } }"), [(4, 27)]
        )

    def test_a_field_of_another_class_does_not_exempt(self):
        body = "class A { int total; class B { void total() { } } }"
        self.assertEqual(found(body), [(4, 37)])

    def test_a_record_component_exempts_the_method_of_its_record(self):
        self.assertEqual(found("record A(int total) { void total() { } }"), [])

    def test_a_method_of_an_annotation_type_is_not_judged(self):
        self.assertEqual(
            found("@interface A { String[] value(); int count(); }"), []
        )

    def test_a_void_element_of_an_annotation_type_is_not_judged(self):
        self.assertEqual(places("@interface A { void total(); }"), (True, []))

    def test_a_method_of_an_interface_is_judged(self):
        self.assertEqual(found("interface A { void item(int a); }"), [(4, 20)])

    def test_a_method_of_a_builder_type_is_not_judged(self):
        self.assertEqual(
            found("class WidgetBuilder { void size(int a) { } }"), []
        )
        self.assertEqual(
            found("class A { class Builder { void size(int a) { } } }"), []
        )
        self.assertEqual(
            found("class BuilderA { void size(int a) { } }"), [(4, 23)]
        )

    def test_a_method_of_an_anonymous_class_is_judged_without_an_exemption(
        self,
    ):
        body = (
            "class A { int total; Object o = new Object() { void "
            "total() { } }; }"
        )
        self.assertEqual(found(body), [(4, 53)])

    def test_a_constructor_is_not_judged(self):
        self.assertEqual(places("class A { A(int a) { } }"), (False, []))

    def test_a_test_is_not_judged(self):
        self.assertEqual(
            places("class A { void item(int a) { } }", kind="test"),
            (False, []),
        )

    def test_the_detail_names_no_value(self):
        data = b"// java-kind: library\nclass A { void qz9x(int a) { } }\n"
        source = Source("A.java", data, parse.parse(data))
        detail = naming_members.Name011().check(source).findings[0].detail
        self.assertNotIn("qz9x", detail)
