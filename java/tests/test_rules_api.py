# python-kind: test
"""Tests of the rules in rules/api.py."""

import unittest

from javacheck.rules import api
from javacheck.sources import Source
from javacheck.syntax import parse

UTIL = "import java.util.{};\n"


def run(rule, body, kind="library"):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The outcome of the rule.
    """
    head = "" if kind is None else f"// java-kind: {kind}\n\n"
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


class TheApi001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api.Api001, api.RULES)

    def test_a_file_with_no_declaration_is_not_applicable(self):
        self.assertFalse(run(api.Api001, "").applicable)

    def test_an_array_of_the_type_is_judged_by_its_element(self):
        body = UTIL.format("Vector") + "class A {\n  Vector<String>[] a;\n}"
        self.assertEqual(found(api.Api001, body), [(6, 3)])

    def test_a_creation_of_an_array_of_the_type_is_judged(self):
        body = (
            UTIL.format("Stack") + "class A {\n  Object a = new Stack[2];\n}"
        )
        self.assertEqual(found(api.Api001, body), [(6, 18)])

    def test_a_cast_to_an_array_of_the_type_is_not_judged(self):
        body = (
            UTIL.format("Stack") + "class A {\n  Object a = (Stack[]) null;\n}"
        )
        self.assertEqual(found(api.Api001, body), [])

    def test_a_type_argument_of_a_cast_is_judged(self):
        body = UTIL.format("Stack") + (
            "class A {\n  Object a = (java.util.List<Stack<String>>) null;\n}"
        )
        self.assertEqual(len(found(api.Api001, body)), 1)

    def test_a_type_variable_bound_is_judged(self):
        body = UTIL.format("Stack") + "class A<T extends Stack<String>> {\n}"
        self.assertEqual(found(api.Api001, body), [(5, 19)])

    def test_an_override_signature_with_a_type_argument_is_exempt(self):
        body = (
            UTIL.format("Stack")
            + UTIL.format("List")
            + (
                "class A {\n  @Override\n  List<Stack<String>> "
                "m() { return null; }\n}"
            )
        )
        self.assertEqual(found(api.Api001, body), [])


class TheApi001RuleSecond(unittest.TestCase):
    def test_a_type_in_an_anonymous_method_of_an_override_is_judged(self):
        body = UTIL.format("Stack") + (
            "class A {\n  @Override\n  public Object m() {\n"
            "    return new Object() {\n      Stack<String> f() { return null;"
            " }\n"
            "    };\n  }\n}"
        )
        self.assertEqual(len(found(api.Api001, body)), 1)

    def test_a_qualified_override_annotation_exempts(self):
        body = UTIL.format("Stack") + (
            "class A {\n  @java.lang.Override\n  Stack<String> "
            "m() { return null; }\n}"
        )
        self.assertEqual(found(api.Api001, body), [])

    def test_an_interface_method_with_no_body_in_the_signature_passes(self):
        body = UTIL.format("Stack") + (
            "interface A {\n  @Override\n  Stack<String> m();\n}"
        )
        self.assertEqual(found(api.Api001, body), [])

    def test_a_method_with_other_annotations_is_judged(self):
        body = UTIL.format("Stack") + (
            "class A {\n  @Deprecated\n  Stack<String> m() { return null; }\n}"
        )
        self.assertEqual(len(found(api.Api001, body)), 1)

    def test_string_buffer_imported_from_java_lang_is_judged(self):
        body = (
            "import java.lang.StringBuffer;\nclass A {\n  StringBuffer b;\n}"
        )
        self.assertEqual(len(found(api.Api001, body)), 1)

    def test_vector_imported_from_another_package_passes(self):
        body = "import java.awt.Vector;\nclass A {\n  Vector b;\n}"
        self.assertEqual(found(api.Api001, body), [])

    def test_a_file_of_no_kind_is_judged(self):
        body = UTIL.format("Vector") + "class A {\n  Vector<String> a;\n}"
        self.assertEqual(len(found(api.Api001, body, kind=None)), 1)

    def test_the_detail_names_no_value(self):
        body = UTIL.format("Vector") + "class A {\n  Vector<String> a;\n}"
        detail = run(api.Api001, body).findings[0].detail
        self.assertNotIn("Vector", detail)


class TheApi002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api.Api002, api.RULES)

    def test_the_import_line_is_not_a_use(self):
        self.assertEqual(
            found(api.Api002, UTIL.format("Date") + "class A {\n}"), []
        )

    def test_a_static_call_on_the_name_is_a_use(self):
        body = (
            UTIL.format("Calendar")
            + "class A {\n  Object a = Calendar.getInstance();\n}"
        )
        self.assertEqual(found(api.Api002, body), [(6, 14)])

    def test_a_qualified_static_call_is_a_use_at_the_first_part(self):
        body = "class A {\n  Object a = java.util.Calendar.getInstance();\n}"
        self.assertEqual(found(api.Api002, body), [(5, 14)])

    def test_a_qualified_method_reference_is_a_use(self):
        body = "class A {\n  Object a = java.util.Date::new;\n}"
        self.assertEqual(found(api.Api002, body), [(5, 14)])

    def test_a_qualified_class_literal_is_one_use(self):
        body = "class A {\n  Object a = java.util.Date.class;\n}"
        self.assertEqual(len(found(api.Api002, body)), 1)

    def test_a_qualified_name_of_another_package_passes(self):
        body = "class A {\n  Object a = java.sql.Date.class;\n}"
        self.assertEqual(found(api.Api002, body), [])

    def test_a_name_the_file_declares_passes_in_an_expression(self):
        body = (
            UTIL.format("Date")
            + "class A {\n  Object a = Date.now();\n  class Date { }\n}"
        )
        self.assertEqual(found(api.Api002, body), [])

    def test_a_wildcard_import_is_not_a_jdk_name(self):
        body = "import java.util.*;\nclass A {\n  Object a = Date.class;\n}"
        self.assertEqual(found(api.Api002, body), [])

    def test_a_type_variable_bound_is_a_use(self):
        body = UTIL.format("Date") + "class A<T extends Date> {\n}"
        self.assertEqual(len(found(api.Api002, body)), 1)

    def test_an_array_method_reference_is_a_use(self):
        body = UTIL.format("Date") + "class A {\n  Object a = Date[]::new;\n}"
        self.assertEqual(len(found(api.Api002, body)), 1)

    def test_the_detail_names_no_value(self):
        body = "class A {\n  java.util.Date d;\n}"
        self.assertNotIn("Date", run(api.Api002, body).findings[0].detail)


class TheApi003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api.Api003, api.RULES)

    def test_two_chained_calls_are_two_findings(self):
        body = (
            "class A {\n  void m(A a) throws Throwable {\n    "
            "a.finalize().finalize();\n  }\n}"
        )
        self.assertEqual(found(api.Api003, body), [(6, 5), (6, 5)])

    def test_a_declaration_with_parameters_passes(self):
        body = "class A {\n  void finalize(int a) { }\n}"
        self.assertEqual(found(api.Api003, body), [])

    def test_a_call_with_arguments_passes(self):
        body = (
            "class A {\n  void m(A a) throws Throwable {\n    "
            "a.finalize(1);\n    finalize(a);\n  }\n}"
        )
        self.assertEqual(found(api.Api003, body), [])

    def test_a_call_in_a_lambda_is_judged(self):
        body = "class A {\n  Runnable r = () -> finalize();\n}"
        self.assertEqual(len(found(api.Api003, body)), 1)

    def test_a_call_on_a_call_result_is_at_the_start(self):
        body = (
            "class A {\n  void m() throws Throwable {\n    "
            "get().x().finalize();\n  }\n}"
        )
        self.assertEqual(found(api.Api003, body), [(6, 5)])

    def test_the_detail_names_no_value(self):
        body = "class A {\n  void finalize() { }\n}"
        self.assertNotIn("A", run(api.Api003, body).findings[0].detail)


class TheApi004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api.Api004, api.RULES)

    def test_main_of_the_top_level_type_of_an_application_passes(self):
        body = (
            "class A {\n  static void main(String[] a) {\n    "
            "System.exit(1);\n  }\n}"
        )
        self.assertEqual(found(api.Api004, body, kind="application"), [])

    def test_main_of_a_file_of_no_kind_is_judged(self):
        body = (
            "class A {\n  static void main(String[] a) {\n    "
            "System.exit(1);\n  }\n}"
        )
        self.assertEqual(len(found(api.Api004, body, kind=None)), 1)

    def test_a_field_initialiser_of_an_anonymous_class_in_main_is_judged(self):
        body = (
            "class A {\n  static void main(String[] a) {\n"
            "    Object o = new Object() {\n      int x = f(Runtime.getRuntime"
            "().halt(1));\n"
            "    };\n  }\n}"
        )
        self.assertEqual(len(found(api.Api004, body, kind="application")), 1)

    def test_an_argument_of_an_anonymous_creation_in_main_belongs_to_main(
        self,
    ):
        body = (
            "class A {\n  static void main(String[] a) {\n"
            "    Object o = new Object(System.exit(1)) { };\n  }\n}"
        )
        self.assertEqual(found(api.Api004, body, kind="application"), [])

    def test_main_of_an_enum_in_the_file_is_not_the_main(self):
        body = (
            "class A {\n  enum E {\n    X;\n    static void main(String[] a) {"
            "\n"
            "      System.exit(1);\n    }\n  }\n}"
        )
        self.assertEqual(len(found(api.Api004, body, kind="application")), 1)

    def test_a_field_initialiser_is_judged(self):
        body = "class A {\n  Object o = f(System.exit(1));\n}"
        self.assertEqual(len(found(api.Api004, body, kind="application")), 1)

    def test_get_runtime_with_another_second_call_passes(self):
        body = (
            "class A {\n  void m() {\n    Runtime.getRuntime().gc();\n  }\n}"
        )
        self.assertEqual(found(api.Api004, body), [])

    def test_exit_without_get_runtime_passes(self):
        body = "class A {\n  void m() {\n    Runtime.exit(1);\n  }\n}"
        self.assertEqual(found(api.Api004, body), [])

    def test_a_chain_that_is_only_a_name_and_a_field_passes(self):
        body = "class A {\n  Object o = java.lang.X.y;\n}"
        self.assertEqual(found(api.Api004, body), [])

    def test_a_short_qualified_chain_passes(self):
        body = "class A {\n  Object o = java.lang;\n}"
        self.assertEqual(found(api.Api004, body), [])

    def test_a_call_on_a_call_result_passes(self):
        body = "class A {\n  void m() {\n    f().exit(1);\n  }\n}"
        self.assertEqual(found(api.Api004, body), [])

    def test_the_detail_names_no_value(self):
        body = "class A {\n  void m() {\n    System.exit(1);\n  }\n}"
        self.assertNotIn("System", run(api.Api004, body).findings[0].detail)


class TheApi005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api.Api005, api.RULES)

    def test_a_qualified_runtime_variable_counts(self):
        body = (
            "class A {\n  void m(java.lang.Runtime r) throws Exception {\n"
            '    r.exec("x");\n  }\n}'
        )
        self.assertEqual(found(api.Api005, body), [(6, 5)])

    def test_a_for_each_variable_counts(self):
        body = (
            "class A {\n  void m(java.util.List<Runtime> l) throws Exception {"
            "\n"
            '    for (Runtime r : l) {\n      r.exec("x");\n    }\n  }\n}'
        )
        self.assertEqual(found(api.Api005, body), [(7, 7)])

    def test_a_pattern_variable_counts(self):
        body = (
            "class A {\n  void m(Object o) throws Exception {\n"
            '    if (o instanceof Runtime r) {\n      r.exec("x");\n    }\n  }'
            "\n}"
        )
        self.assertEqual(len(found(api.Api005, body)), 1)

    def test_a_resource_variable_counts(self):
        body = (
            "class A {\n  void m() throws Exception {\n"
            '    try (Runtime r = Runtime.getRuntime()) {\n      r.exec("x");'
            "\n    }\n  }\n}"
        )
        self.assertEqual(len(found(api.Api005, body)), 1)

    def test_an_array_of_runtime_is_not_a_variable_declared_runtime(self):
        body = (
            "class A {\n  void m(Runtime[] r) throws Exception {\n    "
            'r.exec("x");\n  }\n}'
        )
        self.assertEqual(found(api.Api005, body), [])

    def test_an_array_declarator_is_not_a_variable_declared_runtime(self):
        body = (
            "class A {\n  void m() throws Exception {\n    Runtime "
            'r[] = null;\n    r.exec("x");\n  }\n}'
        )
        self.assertEqual(found(api.Api005, body), [])

    def test_a_this_field_of_another_type_passes(self):
        body = (
            "class A {\n  Shell s;\n  void m() {\n    "
            'this.s.exec("x");\n  }\n}'
        )
        self.assertEqual(found(api.Api005, body), [])

    def test_a_this_call_passes(self):
        body = 'class A {\n  void m() {\n    this.exec("x");\n  }\n}'
        self.assertEqual(found(api.Api005, body), [])

    def test_a_call_on_a_call_result_passes(self):
        body = 'class A {\n  void m() {\n    f().exec("x");\n  }\n}'
        self.assertEqual(found(api.Api005, body), [])

    def test_get_runtime_then_another_call_passes(self):
        body = (
            "class A {\n  void m() {\n    Runtime.getRuntime().gc();\n  }\n}"
        )
        self.assertEqual(found(api.Api005, body), [])

    def test_two_files_in_a_row_are_judged_by_their_own_variables(self):
        rule = api.Api005()
        first = 'class A {\n  void m(Runtime r) {\n    r.exec("x");\n  }\n}'
        second = 'class A {\n  void m(Shell r) {\n    r.exec("x");\n  }\n}'
        for body, expected in ((first, 1), (second, 0), (first, 1)):
            data = f"package a;\n{body}\n".encode("utf-8")
            source = Source("A.java", data, parse.parse(data))
            self.assertEqual(len(rule.check(source).findings), expected)

    def test_the_detail_names_no_value(self):
        body = (
            "class A {\n  void m() {\n    "
            'Runtime.getRuntime().exec("x");\n  }\n}'
        )
        self.assertNotIn('"x"', run(api.Api005, body).findings[0].detail)


class TheApi006Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api.Api006, api.RULES)

    def test_it_applies_to_applications_and_libraries_only(self):
        self.assertEqual(api.Api006.profiles, ("A", "L"))

    def test_a_test_file_is_not_applicable(self):
        body = "class A {\n  void m(F f) {\n    f.setAccessible(true);\n  }\n}"
        self.assertFalse(run(api.Api006, body, kind="test").applicable)

    def test_a_file_of_no_kind_is_not_applicable(self):
        body = "class A {\n  void m(F f) {\n    f.setAccessible(true);\n  }\n}"
        self.assertFalse(run(api.Api006, body, kind=None).applicable)

    def test_a_call_inside_an_argument_is_found(self):
        body = (
            "class A {\n  void m(F f) {\n    g(f.trySetAccessible());\n  }\n}"
        )
        self.assertEqual(found(api.Api006, body), [(6, 7)])

    def test_two_calls_in_a_chain_are_two_findings(self):
        body = (
            "class A {\n  void m(F f) {\n    "
            "f.setAccessible(true).trySetAccessible();\n  }\n}"
        )
        self.assertEqual(len(found(api.Api006, body)), 2)

    def test_a_field_with_the_name_passes(self):
        body = (
            "class A {\n  boolean m(F f) {\n    return "
            "f.setAccessible;\n  }\n}"
        )
        self.assertEqual(found(api.Api006, body), [])

    def test_the_detail_names_no_value(self):
        body = "class A {\n  void m(F f) {\n    f.setAccessible(true);\n  }\n}"
        self.assertNotIn(
            "setAccessible", run(api.Api006, body).findings[0].detail
        )
