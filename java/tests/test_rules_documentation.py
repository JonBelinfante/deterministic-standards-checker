# python-kind: test
"""Tests of the rules in rules/documentation.py."""

import unittest

from javacheck.rules import documentation
from javacheck.sources import Source
from javacheck.syntax import parse


def run(rule, body, kind="library"):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The outcome of the rule.
    """
    head = f"// java-kind: {kind}\n\n" if kind else ""
    data = f"{head}package com.example;\n{body}\n".encode("utf-8")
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


def cls(members, doc="/** A. */\n"):
    """Wrap members in a class.

    Args:
        members: The member declarations, as text.
        doc: The Javadoc comment, as text.

    Returns:
        The source of the class.
    """
    return f"{doc}public class A {{\n{members}\n}}"


class TheDoc001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(documentation.Doc001, documentation.RULES)

    def test_a_file_with_nothing_public_is_not_applicable(self):
        self.assertFalse(run(documentation.Doc001, "class A { }").applicable)

    def test_an_undocumented_public_type_fails_at_its_name(self):
        self.assertEqual(
            found(documentation.Doc001, "public class A { }"), [(4, 14)]
        )

    def test_the_detail_names_no_value(self):
        detail = (
            run(documentation.Doc001, "public class Zq9x { }")
            .findings[0]
            .detail
        )
        self.assertNotIn("Zq9x", detail)

    def test_a_field_of_two_names_fails_for_each_name(self):
        body = cls("  public int a, b;")
        self.assertEqual(found(documentation.Doc001, body), [(6, 14), (6, 17)])

    def test_one_comment_documents_every_name_of_a_field(self):
        body = cls("  /** Both. */\n  public int a, b;")
        self.assertEqual(found(documentation.Doc001, body), [])

    def test_a_comment_after_an_annotation_documents_the_declaration(self):
        body = cls("  @Deprecated /** M. */ public void m() { }")
        self.assertEqual(found(documentation.Doc001, body), [])

    def test_an_override_is_exempt_and_a_qualified_one_too(self):
        body = cls(
            '  @Override public String toString() { return ""; }\n'
            "  @java.lang.Override public int hashCode() { return 1; }"
        )
        self.assertEqual(found(documentation.Doc001, body), [])

    def test_an_enum_constant_is_exempt(self):
        body = "/** E. */\npublic enum E { ONE, TWO }"
        self.assertEqual(found(documentation.Doc001, body), [])

    def test_a_member_of_a_local_class_is_not_judged(self):
        body = cls(
            "  /** M. */\n  public void m() { class L { public "
            "void n() { } } }"
        )
        self.assertEqual(found(documentation.Doc001, body), [])

    def test_a_test_file_is_not_judged(self):
        self.assertFalse(
            run(
                documentation.Doc001, "public class A { }", kind="test"
            ).applicable
        )

    def test_a_file_with_no_kind_line_is_not_judged(self):
        self.assertFalse(
            run(
                documentation.Doc001, "public class A { }", kind=None
            ).applicable
        )


class TheDoc002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(documentation.Doc002, documentation.RULES)

    def test_a_file_with_no_javadoc_is_not_applicable(self):
        self.assertFalse(
            run(documentation.Doc002, "// x\nclass A { }").applicable
        )

    def test_an_empty_comment_fails_at_its_opening(self):
        self.assertEqual(
            found(documentation.Doc002, "/** */\nclass A { }"), [(4, 1)]
        )

    def test_a_comment_of_tags_only_has_no_summary(self):
        self.assertEqual(
            found(documentation.Doc002, "/**\n * @return x\n */\nclass A { }"),
            [(4, 1)],
        )

    def test_an_empty_tag_fails_once_for_the_comment(self):
        body = (
            "/**\n * Does it.\n * @param a\n * @return\n * @throws "
            "E\n */\nclass A { }"
        )
        self.assertEqual(found(documentation.Doc002, body), [(4, 1)])

    def test_a_description_on_the_next_line_counts(self):
        body = (
            "/**\n * Does it.\n * @param a\n *     the value\n */\nclass A { }"
        )
        self.assertEqual(found(documentation.Doc002, body), [])

    def test_an_inherit_doc_summary_is_not_empty(self):
        self.assertEqual(
            found(documentation.Doc002, "/** {@inheritDoc} */\nclass A { }"),
            [],
        )

    def test_an_empty_deprecated_tag_is_not_judged(self):
        self.assertEqual(
            found(
                documentation.Doc002,
                "/** Old.\n * @deprecated\n */\nclass A { }",
            ),
            [],
        )

    def test_a_test_file_is_judged(self):
        self.assertEqual(
            found(documentation.Doc002, "/** */\nclass A { }", kind="test"),
            [(4, 1)],
        )

    def test_a_file_with_no_kind_line_is_judged(self):
        self.assertEqual(
            found(documentation.Doc002, "/** */\nclass A { }", kind=None),
            [(2, 1)],
        )


def method(doc, signature="public int m(int a, String b) { return a; }"):
    """Wrap code as a method of a class.

    Args:
        doc: The Javadoc comment, as text.
        signature: The method signature and body, as text.

    Returns:
        The source of the class.
    """
    return cls(f"  {doc}\n  {signature}")


class TheDoc003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(documentation.Doc003, documentation.RULES)

    def test_a_file_with_no_documented_method_is_not_applicable(self):
        self.assertFalse(
            run(documentation.Doc003, cls("  public void m() { }")).applicable
        )

    def test_matching_tags_pass(self):
        doc = "/**\n   * M.\n   * @param a x\n   * @param b y\n   */"
        self.assertEqual(found(documentation.Doc003, method(doc)), [])

    def test_a_missing_tag_fails_at_the_comment(self):
        doc = "/**\n   * M.\n   * @param a x\n   */"
        self.assertEqual(found(documentation.Doc003, method(doc)), [(6, 3)])

    def test_tags_out_of_order_and_an_extra_tag_are_one_finding(self):
        doc = (
            "/**\n   * M.\n   * @param b y\n   * @param a x\n   * "
            "@param c z\n   */"
        )
        self.assertEqual(len(found(documentation.Doc003, method(doc))), 1)

    def test_a_type_parameter_tag_is_allowed_anywhere(self):
        doc = (
            "/**\n   * M.\n   * @param a x\n   * @param <T> t\n   * "
            "@param b y\n   */"
        )
        self.assertEqual(found(documentation.Doc003, method(doc)), [])

    def test_a_varargs_and_a_receiver_parameter(self):
        doc = "/** M.\n   * @param a x\n   */"
        signature = "public void m(A this, String... a) { }"
        self.assertEqual(
            found(documentation.Doc003, method(doc, signature)), []
        )

    def test_an_override_and_an_inherit_doc_are_exempt(self):
        self.assertEqual(
            found(
                documentation.Doc003,
                method(
                    "/** M. */", "@Override public int m(int a) { return a; }"
                ),
            ),
            [],
        )
        self.assertEqual(
            found(documentation.Doc003, method("/** {@inheritDoc} */")), []
        )

    def test_a_tag_on_a_method_with_no_parameters_fails(self):
        doc = "/** M.\n   * @param a x\n   */"
        self.assertEqual(
            len(
                found(documentation.Doc003, method(doc, "public void m() { }"))
            ),
            1,
        )

    def test_a_compact_constructor_is_judged_by_the_components(self):
        record = (
            "/** R.\n * @param a x\n */\npublic record R(int a, int "
            "b) {\n  /** C.\n   * @param a x\n   */\n  public R { }\n}"
        )
        self.assertEqual(found(documentation.Doc003, record), [(8, 3)])

    def test_a_private_method_is_not_covered(self):
        self.assertEqual(
            found(
                documentation.Doc003,
                method("/** M. */", "private void m(int a) { }"),
            ),
            [],
        )

    def test_a_test_file_is_not_judged(self):
        self.assertFalse(
            run(
                documentation.Doc003, method("/** M. */"), kind="test"
            ).applicable
        )


class TheDoc004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(documentation.Doc004, documentation.RULES)

    def test_a_file_with_only_void_methods_is_not_applicable(self):
        self.assertFalse(
            run(
                documentation.Doc004,
                method("/** M. */", "public void m() { }"),
            ).applicable
        )

    def test_a_missing_return_tag_fails_at_the_comment(self):
        self.assertEqual(
            found(documentation.Doc004, method("/** M. */")), [(6, 3)]
        )

    def test_a_return_tag_and_an_inline_return_pass(self):
        self.assertEqual(
            found(
                documentation.Doc004, method("/** M.\n   * @return x\n   */")
            ),
            [],
        )
        self.assertEqual(
            found(documentation.Doc004, method("/** {@return x} */")), []
        )

    def test_a_void_method_and_a_constructor_need_none(self):
        self.assertEqual(
            found(
                documentation.Doc004,
                method("/** M. */", "public void m() { }"),
            ),
            [],
        )
        self.assertEqual(
            found(documentation.Doc004, method("/** M. */", "public A() { }")),
            [],
        )

    def test_a_void_class_type_is_a_value(self):
        self.assertEqual(
            len(
                found(
                    documentation.Doc004,
                    method("/** M. */", "public Void m() { return null; }"),
                )
            ),
            1,
        )

    def test_an_array_return_by_old_brackets_is_a_value(self):
        self.assertEqual(
            len(
                found(
                    documentation.Doc004,
                    method("/** M. */", "public int m()[] { return null; }"),
                )
            ),
            1,
        )

    def test_an_override_and_an_inherit_doc_are_exempt(self):
        self.assertEqual(
            found(
                documentation.Doc004,
                method("/** M. */", "@Override public int m() { return 1; }"),
            ),
            [],
        )
        self.assertEqual(
            found(
                documentation.Doc004, method("/** See {@inheritDoc} here. */")
            ),
            [],
        )

    def test_a_test_file_is_not_judged(self):
        self.assertFalse(
            run(
                documentation.Doc004, method("/** M. */"), kind="test"
            ).applicable
        )


class TheDoc005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(documentation.Doc005, documentation.RULES)

    def test_a_file_with_no_dangling_comment_is_clean(self):
        outcome = run(documentation.Doc005, "/** A. */\nclass A { }")
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_a_comment_before_a_statement_dangles_at_its_opening(self):
        body = "class A {\n  void m() {\n    /** X. */\n    int a = 1;\n  }\n}"
        self.assertEqual(found(documentation.Doc005, body), [(6, 5)])

    def test_a_comment_before_a_local_class_dangles(self):
        body = (
            "class A {\n  void m() {\n    /** X. */\n    class L { }\n  }\n}"
        )
        self.assertEqual(found(documentation.Doc005, body), [(6, 5)])

    def test_the_first_of_two_comments_in_a_row_dangles(self):
        self.assertEqual(
            found(documentation.Doc005, "/** A. */\n/** B. */\nclass A { }"),
            [(4, 1)],
        )

    def test_a_comment_between_an_annotation_and_the_modifiers_is_attached(
        self,
    ):
        self.assertEqual(
            found(
                documentation.Doc005,
                "@Deprecated /** A. */ public class A { }",
            ),
            [],
        )

    def test_a_comment_before_a_package_declaration_is_attached(self):
        data = b"// java-kind: library\n\n/** P. */\npackage com.example;\n"
        source = Source("package-info.java", data, parse.parse(data))
        self.assertEqual(documentation.Doc005().check(source).findings, ())

    def test_a_test_file_is_judged(self):
        self.assertEqual(
            found(documentation.Doc005, "class A { }\n/** X. */", kind="test"),
            [(5, 1)],
        )

    def test_a_file_with_no_kind_line_is_judged(self):
        self.assertEqual(
            found(documentation.Doc005, "class A { }\n/** X. */", kind=None),
            [(3, 1)],
        )
