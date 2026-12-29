# python-kind: test
"""Tests of the rules in rules/annotations.py."""

import unittest

from javacheck.rules import annotations
from javacheck.sources import Source
from javacheck.syntax import parse


def run(rule, body, kind="library", header="package com.example;\n"):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.
        header: The package line before the body.

    Returns:
        The outcome of the rule.
    """
    data = f"// java-kind: {kind}\n\n{header}{body}\n".encode("utf-8")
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
        for finding in run(rule, body, **kwargs).findings
    ]


def member(text):
    """Wrap a member in a class.

    Args:
        text: The snippet to wrap.

    Returns:
        The source of a class holding the member.
    """
    return "class A {\n" + text + "\n}"


class TheAnn001Rule(unittest.TestCase):
    rule = annotations.Ann001

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(self.rule, annotations.RULES)

    def test_a_file_with_no_declaration_is_not_applicable(self):
        self.assertFalse(run(self.rule, "").applicable)

    def test_an_annotation_on_the_line_of_a_modifier_fails(self):
        body = member("  @Deprecated public void f() { }")
        self.assertEqual(found(self.rule, body), [(5, 3)])

    def test_an_annotation_on_its_own_line_passes(self):
        body = member("  @Deprecated\n  public void f() { }")
        self.assertEqual(found(self.rule, body), [])

    def test_the_detail_names_no_value(self):
        body = member("  @Zq9x public void f() { }")
        detail = run(self.rule, body).findings[0].detail
        self.assertNotIn("Zq9x", detail)

    def test_two_on_one_line_are_two_findings(self):
        body = member(
            "  @A @B\n  public void g() { }\n  @C @D public void f() { }"
        )
        self.assertEqual(
            found(self.rule, body), [(5, 3), (5, 6), (7, 3), (7, 6)]
        )

    def test_a_type_with_no_modifier_is_judged(self):
        body = "@Entity class B { }"
        self.assertEqual(found(self.rule, body), [(4, 1)])

    def test_a_type_that_is_first_in_a_file_is_judged(self):
        data = b"// java-kind: library\n\n@Entity class B { }\n"
        source = Source("A.java", data, parse.parse(data))
        findings = self.rule().check(source).findings
        self.assertEqual(
            [(finding.line, finding.column) for finding in findings], [(3, 1)]
        )

    def test_a_constructor_with_no_modifier_is_judged(self):
        body = member("  @Inject A() { }")
        self.assertEqual(found(self.rule, body), [(5, 3)])


class TheAnn001RuleSecond(unittest.TestCase):
    rule = annotations.Ann001

    def test_a_method_with_no_modifier_is_not_judged(self):
        body = member("  @Nullable String f() { return null; }")
        self.assertEqual(found(self.rule, body), [])

    def test_an_annotation_after_a_modifier_is_not_judged(self):
        body = member("  public @Nullable String f() { return null; }")
        self.assertEqual(found(self.rule, body), [])

    def test_a_comment_beside_the_annotation_is_allowed(self):
        body = member("  /* a */ @Deprecated // b\n  public void f() { }")
        self.assertEqual(found(self.rule, body), [])

    def test_a_comment_then_a_modifier_fails(self):
        body = member("  @Deprecated /* a */ public void f() { }")
        self.assertEqual(found(self.rule, body), [(5, 3)])

    def test_code_before_the_annotation_fails(self):
        body = "class B { @Deprecated\n  public void f() { } }"
        self.assertEqual(found(self.rule, body), [(4, 11)])

    def test_a_modifier_after_a_multiline_annotation_fails(self):
        body = member('  @Named(\n    "a") public void f() { }')
        self.assertEqual(found(self.rule, body), [(5, 3)])

    def test_a_field_annotation_is_not_judged(self):
        self.assertEqual(found(self.rule, member("  @A private int x;")), [])

    def test_it_judges_every_kind_and_a_file_with_no_kind(self):
        body = member("  @A public void f() { }")
        for kind in ("application", "test", "none"):
            self.assertEqual(found(self.rule, body, kind=kind), [(5, 3)])

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(run(self.rule, "class {").applicable)


class TheAnn002Rule(unittest.TestCase):
    rule = annotations.Ann002

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(self.rule, annotations.RULES)

    def test_a_file_with_no_annotation_is_not_applicable(self):
        self.assertFalse(run(self.rule, "class A { }").applicable)

    def test_a_marker_with_brackets_fails_at_its_at_sign(self):
        body = member("  @Override()\n  void f() { }")
        self.assertEqual(found(self.rule, body), [(5, 3)])

    def test_the_detail_names_no_value(self):
        body = member("  @Zq9x()\n  void f() { }")
        self.assertNotIn("Zq9x", run(self.rule, body).findings[0].detail)

    def test_a_marker_without_brackets_passes(self):
        body = member("  @Override\n  void f() { }")
        self.assertEqual(found(self.rule, body), [])

    def test_an_annotation_with_an_argument_passes(self):
        body = member('  @Named("")\n  void f() { }')
        self.assertEqual(found(self.rule, body), [])

    def test_an_empty_array_argument_passes(self):
        body = member("  @Target({})\n  void f() { }")
        self.assertEqual(found(self.rule, body), [])

    def test_a_space_or_a_comment_inside_the_brackets_fails(self):
        body = member("  @A( )\n  @B ()\n  @C(/* x */)\n  void f() { }")
        self.assertEqual(found(self.rule, body), [(5, 3), (6, 3), (7, 3)])

    def test_an_inner_annotation_is_judged_at_its_own_at_sign(self):
        body = member("  @Outer(@Inner())\n  void f() { }")
        self.assertEqual(found(self.rule, body), [(5, 10)])


class TheAnn003Rule(unittest.TestCase):
    rule = annotations.Ann003

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(self.rule, annotations.RULES)

    def test_a_file_with_no_annotation_is_not_applicable(self):
        self.assertFalse(run(self.rule, "class A { }").applicable)

    def test_a_lone_value_name_fails_at_the_at_sign(self):
        body = member("  @Named(value = 1)\n  void f() { }")
        self.assertEqual(found(self.rule, body), [(5, 3)])

    def test_the_detail_names_no_value(self):
        body = member('  @Zq9x(value = "w8k")\n  void f() { }')
        detail = run(self.rule, body).findings[0].detail
        self.assertNotIn("Zq9x", detail)
        self.assertNotIn("w8k", detail)

    def test_the_short_form_passes(self):
        body = member("  @Named(1)\n  void f() { }")
        self.assertEqual(found(self.rule, body), [])

    def test_another_name_passes(self):
        body = member(
            "  @A(name = 1)\n  @B(values = 1)\n  @C(Value = 1)\n  void f() { }"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_a_second_argument_passes(self):
        body = member("  @A(value = 1, other = 2)\n  void f() { }")
        self.assertEqual(found(self.rule, body), [])

    def test_a_constant_called_value_passes(self):
        body = member("  @A(value)\n  void f() { }")
        self.assertEqual(found(self.rule, body), [])

    def test_an_inner_annotation_is_judged_on_its_own(self):
        body = member("  @Outer(@Inner(value = 1))\n  void f() { }")
        self.assertEqual(found(self.rule, body), [(5, 10)])


class TheAnn004Rule(unittest.TestCase):
    rule = annotations.Ann004

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(self.rule, annotations.RULES)

    def test_a_file_with_no_annotation_or_method_is_not_applicable(self):
        self.assertFalse(run(self.rule, "class A { }").applicable)

    def test_braces_round_one_element_fail_at_the_at_sign(self):
        body = member("  @Target({ElementType.TYPE})\n  void f() { }")
        self.assertEqual(found(self.rule, body), [(5, 3)])

    def test_the_detail_names_no_value(self):
        body = member('  @Zq9x({"w8k"})\n  void f() { }')
        detail = run(self.rule, body).findings[0].detail
        self.assertNotIn("Zq9x", detail)
        self.assertNotIn("w8k", detail)

    def test_a_trailing_comma_does_not_make_a_second_element(self):
        body = member('  @A({"a",})\n  void f() { }')
        self.assertEqual(found(self.rule, body), [(5, 3)])

    def test_an_empty_array_and_two_elements_pass(self):
        body = member('  @A({})\n  @B({"a", "b"})\n  void f() { }')
        self.assertEqual(found(self.rule, body), [])

    def test_two_faulty_arguments_are_one_finding(self):
        body = member('  @A(x = {"a"}, y = {"b"})\n  void f() { }')
        self.assertEqual(found(self.rule, body), [(5, 3)])

    def test_a_single_value_passes(self):
        body = member('  @A(x = "a")\n  void f() { }')
        self.assertEqual(found(self.rule, body), [])

    def test_an_ordinary_array_is_not_judged(self):
        body = member('  String[] x = {"a"};\n  void f() { }')
        self.assertEqual(found(self.rule, body), [])

    def test_a_method_without_a_default_is_not_judged(self):
        body = member("  void f() { }")
        self.assertEqual(found(self.rule, body), [])

    def test_a_default_of_one_element_fails_at_its_brace(self):
        body = '@interface B {\n  String[] roles() default {"a"};\n}'
        self.assertEqual(found(self.rule, body), [(5, 28)])

    def test_a_default_of_none_or_two_or_one_value_passes(self):
        body = (
            "@interface B {\n  String[] a() default {};\n"
            '  String[] b() default {"a", "b"};\n'
            '  String[] c() default "a";\n}'
        )
        self.assertEqual(found(self.rule, body), [])
