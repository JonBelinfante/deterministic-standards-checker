# python-kind: test
"""Tests of the rules in rules/classes_extra.py."""

import unittest

from javacheck.rules import classes_extra
from javacheck.sources import Source
from javacheck.syntax import parse


def outcome(rule, body, kind="library"):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The outcome of the rule.
    """
    kind_line = "" if kind is None else f"// java-kind: {kind}\n"
    data = (
        f"{kind_line}\npackage com.example;\nimport "
        f"java.io.Serializable;\n{body}\n"
    ).encode()
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


def found(rule, body, **kwargs):
    """Run a rule and list where it reports.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        **kwargs: The other options of `run`.

    Returns:
        The line and column of each finding.
    """
    return [
        (finding.line, finding.column)
        for finding in outcome(rule, body, **kwargs).findings
    ]


class _TheCls007RuleSetup(unittest.TestCase):
    """The helpers shared by the tests of TheCls007Rule."""

    def check(self, body, **kwargs):
        return found(classes_extra.Cls007, body, **kwargs)


class TheCls007Rule(_TheCls007RuleSetup):
    """The first part of the tests of TheCls007Rule."""

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(classes_extra.Cls007, classes_extra.RULES)

    def test_an_unused_field_is_reported_at_its_name(self):
        self.assertEqual(
            self.check("class A { private int count; }"), [(5, 23)]
        )

    def test_a_used_field_is_not_reported(self):
        body = "class A { private int count; int get() { return count; } }"
        self.assertEqual(self.check(body), [])

    def test_a_longer_identifier_is_not_a_use(self):
        body = "class A { private int count; int counter; }"
        self.assertEqual(self.check(body), [(5, 23)])

    def test_each_declarator_is_a_field(self):
        body = "class A { private int a, b; int g() { return a; } }"
        self.assertEqual(self.check(body), [(5, 26)])

    def test_overloads_are_one_name_at_the_first(self):
        body = "class A { private void f() {} private void f(int x) {} }"
        self.assertEqual(self.check(body), [(5, 24)])

    def test_a_call_of_one_overload_uses_them_all(self):
        body = (
            "class A { private void f() {} private void f(int x) {} "
            "void g() { f(); } }"
        )
        self.assertEqual(self.check(body), [])

    def test_a_non_private_overload_is_not_a_use(self):
        body = "class A { void f() {} private void f(int x) {} }"
        self.assertEqual(self.check(body), [(5, 36)])

    def test_a_method_that_only_calls_itself_is_reported(self):
        body = "class A { private void f() { f(); } }"
        self.assertEqual(self.check(body), [(5, 24)])

    def test_a_call_inside_another_uncalled_overload_is_not_a_use(self):
        body = "class A { private void f() {} private void f(int x) { f(); } }"
        self.assertEqual(self.check(body), [(5, 24)])

    def test_a_field_whose_initialiser_ends_in_its_own_name_is_reported(self):
        body = "class A { private int count = this.count; }"
        self.assertEqual(self.check(body), [(5, 23)])


class TheCls007RuleSecond(_TheCls007RuleSetup):
    """The second part of the tests of TheCls007Rule."""

    def test_a_field_read_only_in_its_own_initialiser_is_reported(self):
        body = "class A { private int n = n + 1; }"
        self.assertEqual(self.check(body), [(5, 23)])

    def test_another_declaration_of_the_name_is_not_a_use(self):
        body = "class A { private int size; int size() { return 0; } }"
        self.assertEqual(self.check(body), [(5, 23)])

    def test_an_annotation_exempts_only_its_own_overload(self):
        body = (
            "class A { @Deprecated private void f() {} private void "
            "f(int x) {} }"
        )
        self.assertEqual(self.check(body), [(5, 56)])

    def test_a_javadoc_link_is_not_a_use(self):
        body = "class A { private int n; \n/** {@link #n} */\n int m; }"
        self.assertEqual(self.check(body), [(5, 23)])

    def test_members_of_a_local_class_are_judged(self):
        body = "class A { void m() { class L { private int x; } } }"
        self.assertEqual(self.check(body), [(5, 44)])

    def test_members_of_an_anonymous_class_are_judged(self):
        body = "class A { Object o = new Object() { private int x; }; }"
        self.assertEqual(self.check(body), [(5, 49)])

    def test_members_of_an_enum_constant_body_are_judged(self):
        body = "enum E { X { private int x; }; }"
        self.assertEqual(self.check(body), [(5, 26)])

    def test_a_record_component_is_not_judged(self):
        self.assertEqual(self.check("record R(int x) {}"), [])

    def test_a_method_reference_is_a_use(self):
        body = "class A { private void f() {} Runnable r = this::f; }"
        self.assertEqual(self.check(body), [])

    def test_a_field_named_like_the_uid_is_exempt_but_a_method_is_not(self):
        field = "class A { private static final long serialVersionUID = 1L; }"
        method = "class A { private void serialVersionUID() {} }"
        self.assertEqual(self.check(field), [])
        self.assertEqual(self.check(method), [(5, 24)])

    def test_a_field_named_like_a_serialisation_method_is_judged(self):
        self.assertEqual(
            self.check("class A { private int readObject; }"), [(5, 23)]
        )


class TheCls007RuleThird(_TheCls007RuleSetup):
    """The third part of the tests of TheCls007Rule."""

    def test_an_annotated_member_is_not_judged(self):
        body = (
            "class A { @Deprecated private int x; @Deprecated private "
            "void y() {} }"
        )
        self.assertEqual(self.check(body), [])

    def test_a_constructor_is_not_judged(self):
        self.assertEqual(self.check("class A { private A() {} }"), [])

    def test_a_non_private_member_is_not_judged(self):
        self.assertEqual(
            self.check("class A { int x; protected void y() {} }"), []
        )

    def test_a_private_type_is_not_judged(self):
        self.assertEqual(
            self.check("class A { private static class B {} }"), []
        )

    def test_a_name_in_a_comment_or_string_is_not_a_use(self):
        body = 'class A { private int x; String s = "x"; /* x */ }'
        self.assertEqual(self.check(body), [(5, 23)])

    def test_findings_are_in_document_order_across_types(self):
        body = (
            "class A { private int a; class B { private int b; } "
            "private int c; }"
        )
        self.assertEqual(self.check(body), [(5, 23), (5, 48), (5, 65)])

    def test_every_kind_is_judged(self):
        body = "class A { private int x; }"
        for kind in ("application", "library", "test"):
            self.assertEqual(self.check(body, kind=kind), [(5, 23)])
        self.assertEqual(self.check(body, kind=None), [(4, 23)])

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        self.assertEqual(self.check("class A { private int x"), [])

    def test_the_detail_names_no_value(self):
        detail = (
            outcome(classes_extra.Cls007, "class A { private int secret; }")
            .findings[0]
            .detail
        )
        self.assertNotIn("secret", detail)


class TheCls008Rule(unittest.TestCase):
    def check(self, body, **kwargs):
        return found(classes_extra.Cls008, body, **kwargs)

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(classes_extra.Cls008, classes_extra.RULES)

    def test_a_serialisable_class_without_the_field_is_reported(self):
        self.assertEqual(
            self.check("class A implements Serializable {}"), [(5, 7)]
        )

    def test_the_field_of_any_visibility_passes(self):
        body = (
            "class A implements Serializable { static final long "
            "serialVersionUID = 1L; }"
        )
        self.assertEqual(self.check(body), [])

    def test_the_qualified_name_is_judged(self):
        self.assertEqual(
            self.check("class A implements java.io.Serializable {}"), [(5, 7)]
        )

    def test_a_field_of_a_wrong_shape_does_not_count(self):
        shapes = (
            "final long serialVersionUID = 1L;",
            "static long serialVersionUID = 1L;",
            "static final int serialVersionUID = 1;",
            "static final Long serialVersionUID = 1L;",
            "static final long serialVersionUid = 1L;",
            "static final long serialVersionUID[] = null;",
        )
        for shape in shapes:
            body = f"class A implements Serializable {{ {shape} }}"
            self.assertEqual(self.check(body), [(5, 7)], shape)

    def test_a_serializable_that_is_not_the_jdk_name_is_not_judged(self):
        self.assertEqual(
            self.check(
                "class Serializable {} class A implements Serializable {}"
            ),
            [],
        )

    def test_a_class_is_judged_on_its_own_implements_clause(self):
        body = (
            "class A implements Serializable { static final long "
            "serialVersionUID = 1L; class B implements Serializable {} "
            "class C extends A {} }"
        )
        self.assertEqual(self.check(body), [(5, 82)])

    def test_an_enum_a_record_and_an_interface_are_not_judged(self):
        self.assertEqual(
            self.check(
                "enum E implements Serializable { X } "
                "record R() implements Serializable {} "
                "interface I extends Serializable {}"
            ),
            [],
        )

    def test_an_anonymous_class_is_not_judged(self):
        body = "class A { Object o = new Serializable() {}; }"
        self.assertEqual(self.check(body), [])

    def test_other_members_do_not_hide_the_missing_field(self):
        body = (
            "class A implements Serializable { static { } "
            "static final int helper() { return 1; } int n; A() {} }"
        )
        self.assertEqual(self.check(body), [(5, 7)])

    def test_a_class_without_implements_is_not_judged(self):
        self.assertEqual(self.check("class A extends Object {}"), [])

    def test_every_kind_is_judged(self):
        body = "class A implements Serializable {}"
        for kind in ("application", "library", "test"):
            self.assertEqual(self.check(body, kind=kind), [(5, 7)])
        self.assertEqual(self.check(body, kind=None), [(4, 7)])

    def test_the_detail_names_no_value(self):
        detail = (
            outcome(
                classes_extra.Cls008, "class Secret implements Serializable {}"
            )
            .findings[0]
            .detail
        )
        self.assertNotIn("Secret", detail)
