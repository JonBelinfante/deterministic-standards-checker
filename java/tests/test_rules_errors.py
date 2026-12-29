# python-kind: test
"""Tests of the rules in the three `errors` modules."""

import unittest

from javacheck.rules import errors, errors_flow, errors_resources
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


def method(inner, head="void m()"):
    """Wrap code as a method of a class.

    Args:
        inner: The statements inside the method.
        head: The head of the declaration.

    Returns:
        The source of the class.
    """
    return f"class A {{\n  {head} {{\n{inner}\n  }}\n}}"


class TheModules(unittest.TestCase):
    def test_each_rule_is_one_of_the_rules_of_its_module(self):
        for module, rules in (
            (
                errors,
                (errors.Err001, errors.Err002, errors.Err003, errors.Err004),
            ),
            (errors_flow, (errors_flow.Err005, errors_flow.Err007)),
            (errors_resources, (errors_resources.Err006,)),
        ):
            for rule in rules:
                self.assertIn(rule, module.RULES)

    def test_a_file_with_no_declaration_is_not_applicable(self):
        for rule in (
            errors.Err001,
            errors_flow.Err007,
            errors_resources.Err006,
        ):
            self.assertFalse(run(rule, "").applicable)

    def test_the_details_name_no_value(self):
        body = method("    try { f(); } catch (Exception secret) { }")
        for rule in (errors.Err001, errors.Err002):
            for finding in run(rule, body).findings:
                self.assertNotIn("secret", finding.detail)


class TheErr001Rule(unittest.TestCase):
    def test_an_empty_catch_fails_at_the_keyword(self):
        body = method("    try { f(); } catch (Exception e) { }")
        self.assertEqual(found(errors.Err001, body), [(6, 18)])

    def test_a_catch_with_a_statement_passes(self):
        body = method("    try { f(); } catch (Exception e) { g(); }")
        self.assertEqual(found(errors.Err001, body), [])

    def test_a_qualified_close_alone_in_the_try_is_exempt(self):
        body = method("    try { a.b.close(); } catch (Exception e) { }")
        self.assertEqual(found(errors.Err001, body), [])

    def test_a_close_that_is_chained_further_is_not_exempt(self):
        body = method("    try { a.close().f(); } catch (Exception e) { }")
        self.assertEqual(len(found(errors.Err001, body)), 1)

    def test_a_close_in_a_new_expression_statement_is_not_exempt(self):
        body = method("    try { int x = 1; } catch (Exception e) { }")
        self.assertEqual(len(found(errors.Err001, body)), 1)

    def test_a_declaration_in_the_try_is_not_a_close(self):
        body = method("    try { int close; } catch (Exception e) { }")
        self.assertEqual(len(found(errors.Err001, body)), 1)

    def test_a_file_with_no_kind_line_is_judged(self):
        body = method("    try { f(); } catch (Exception e) { }")
        self.assertEqual(len(found(errors.Err001, body, kind=None)), 1)


class TheErr002Rule(unittest.TestCase):
    def test_a_swallowed_exception_fails(self):
        body = method("    try { f(); } catch (Exception e) { g(); }")
        self.assertEqual(found(errors.Err002, body), [(6, 18)])

    def test_a_test_file_is_not_judged(self):
        body = method("    try { f(); } catch (Exception e) { g(); }")
        self.assertFalse(run(errors.Err002, body, kind="test").applicable)

    def test_a_pass_to_a_call_of_a_chain_exempts(self):
        body = method("    try { f(); } catch (Exception e) { log.warn(e); }")
        self.assertEqual(found(errors.Err002, body), [])

    def test_a_throw_in_a_local_class_does_not_exempt(self):
        inner = (
            "    try { f(); } catch (Exception e) {\n"
            "      class L { void n() { throw new Error(); } }\n    }"
        )
        self.assertEqual(len(found(errors.Err002, method(inner))), 1)

    def test_main_is_exempt_only_in_an_application(self):
        inner = "    try { f(); } catch (Exception e) { g(); }"
        head = "public static void main(String[] args)"
        self.assertEqual(
            found(errors.Err002, method(inner, head), kind="application"), []
        )
        self.assertEqual(
            len(found(errors.Err002, method(inner, head), kind="library")), 1
        )

    def test_main_with_c_style_array_brackets_is_exempt(self):
        inner = "    try { f(); } catch (Exception e) { g(); }"
        head = "public static void main(String args[])"
        self.assertEqual(
            found(errors.Err002, method(inner, head), kind="application"), []
        )

    def test_main_that_is_not_static_is_judged(self):
        inner = "    try { f(); } catch (Exception e) { g(); }"
        head = "public void main(String[] args)"
        self.assertEqual(
            len(found(errors.Err002, method(inner, head), kind="application")),
            1,
        )

    def test_a_varargs_main_is_exempt(self):
        inner = "    try { f(); } catch (Exception e) { g(); }"
        head = "public static void main(String-dots args)".replace(
            "-dots", chr(46) * 3
        )
        self.assertEqual(
            found(errors.Err002, method(inner, head), kind="application"), []
        )

    def test_main_with_a_package_private_modifier_is_judged(self):
        inner = "    try { f(); } catch (Exception e) { g(); }"
        head = "static void main(String[] args)"
        self.assertEqual(
            len(found(errors.Err002, method(inner, head), kind="application")),
            1,
        )

    def test_main_with_two_parameters_is_judged(self):
        inner = "    try { f(); } catch (Exception e) { g(); }"
        head = "public static void main(String[] a, int b)"
        self.assertEqual(
            len(found(errors.Err002, method(inner, head), kind="application")),
            1,
        )

    def test_main_that_returns_a_value_is_judged(self):
        inner = "    try { f(); } catch (Exception e) { g(); }"
        head = "public static int main(String[] args)"
        self.assertEqual(
            len(found(errors.Err002, method(inner, head), kind="application")),
            1,
        )

    def test_main_of_a_constructor_is_not_a_method(self):
        body = (
            "class A {\n  A() {\n    try { f(); } catch (Exception e) "
            "{ g(); }\n  }\n}"
        )
        self.assertEqual(
            len(found(errors.Err002, body, kind="application")), 1
        )

    def test_main_with_a_two_dimensional_array_is_judged(self):
        inner = "    try { f(); } catch (Exception e) { g(); }"
        head = "public static void main(String[][] args)"
        self.assertEqual(
            len(found(errors.Err002, method(inner, head), kind="application")),
            1,
        )

    def test_main_with_an_int_array_is_judged(self):
        inner = "    try { f(); } catch (Exception e) { g(); }"
        head = "public static void main(int[] args)"
        self.assertEqual(
            len(found(errors.Err002, method(inner, head), kind="application")),
            1,
        )

    def test_a_qualified_name_of_the_wrong_package_passes(self):
        body = method("    try { f(); } catch (x.y.Exception e) { g(); }")
        self.assertEqual(found(errors.Err002, body), [])


class TheErr003Rule(unittest.TestCase):
    def test_a_call_fails_at_the_receiver(self):
        body = method("    e.printStackTrace();")
        self.assertEqual(found(errors.Err003, body), [(6, 5)])

    def test_a_call_in_brackets_fails_at_the_bracket(self):
        body = method("    (e).printStackTrace();")
        self.assertEqual(found(errors.Err003, body), [(6, 5)])

    def test_a_call_in_two_brackets_fails_at_the_first(self):
        body = method("    ((e)).printStackTrace();")
        self.assertEqual(found(errors.Err003, body), [(6, 5)])

    def test_a_call_in_an_argument_is_not_moved_to_the_bracket(self):
        body = method("    g(e.printStackTrace());")
        self.assertEqual(found(errors.Err003, body), [(6, 7)])

    def test_a_call_with_an_argument_passes(self):
        self.assertEqual(
            found(errors.Err003, method("    e.printStackTrace(out);")), []
        )

    def test_a_chain_with_two_calls_is_two_findings(self):
        body = method("    e.printStackTrace().printStackTrace();")
        self.assertEqual(len(found(errors.Err003, body)), 2)


class TheErr004Rule(unittest.TestCase):
    def test_a_method_fails_at_its_name(self):
        body = "class A {\n  void m() throws Exception { }\n}"
        self.assertEqual(found(errors.Err004, body), [(5, 8)])

    def test_a_constructor_fails_even_with_override_nearby(self):
        body = "class A {\n  A() throws Throwable { }\n}"
        self.assertEqual(found(errors.Err004, body), [(5, 3)])

    def test_override_by_its_full_name_exempts(self):
        body = (
            "class A {\n  @java.lang.Override\n  void m() throws "
            "Exception { }\n}"
        )
        self.assertEqual(found(errors.Err004, body), [])

    def test_a_method_with_no_modifier_and_no_throws_passes(self):
        self.assertEqual(
            found(errors.Err004, "class A {\n  void m() { }\n}"), []
        )

    def test_an_application_is_judged_and_a_test_is_not(self):
        body = "class A {\n  void m() throws Exception { }\n}"
        self.assertEqual(
            len(found(errors.Err004, body, kind="application")), 1
        )
        self.assertFalse(run(errors.Err004, body, kind="test").applicable)


class TheErr005Rule(unittest.TestCase):
    def test_a_throw_without_the_cause_fails(self):
        inner = (
            "    try { f(); } catch (Exception e) { throw new "
            'RuntimeException("m"); }'
        )
        self.assertEqual(found(errors_flow.Err005, method(inner)), [(6, 40)])

    def test_the_cause_in_any_position_passes(self):
        inner = (
            "    try { f(); } catch (Exception e) { throw new "
            'RuntimeException(e, "m"); }'
        )
        self.assertEqual(found(errors_flow.Err005, method(inner)), [])

    def test_a_throw_in_a_lambda_is_not_judged(self):
        inner = (
            "    try { f(); } catch (Exception e) {\n"
            "      Runnable r = () -> { throw new RuntimeException(); };\n    "
            "}"
        )
        self.assertEqual(found(errors_flow.Err005, method(inner)), [])

    def test_a_throw_of_a_call_is_not_judged(self):
        inner = "    try { f(); } catch (Exception e) { throw wrap(); }"
        self.assertEqual(found(errors_flow.Err005, method(inner)), [])

    def test_a_throw_outside_a_catch_is_not_judged(self):
        self.assertEqual(
            found(
                errors_flow.Err005, method("    throw new RuntimeException();")
            ),
            [],
        )


class TheErr006Rule(unittest.TestCase):
    OPEN = "import java.io.FileReader;\n"

    def test_a_closed_reader_fails_at_its_name(self):
        inner = (
            "    FileReader r = new FileReader(p);\n"
            "    try { r.read(); } finally { r.close(); }"
        )
        self.assertEqual(
            found(errors_resources.Err006, self.OPEN + method(inner)),
            [(7, 16)],
        )

    def test_a_closed_reader_in_a_loop_variable_scope_is_judged(self):
        inner = (
            "    for (int i = 0; i < 1; i++) {\n"
            "      FileReader r = new FileReader(p);\n"
            "      try { r.read(); } finally { r.close(); }\n    }"
        )
        self.assertEqual(
            len(found(errors_resources.Err006, self.OPEN + method(inner))), 1
        )

    def test_a_variable_of_a_colon_switch_case_is_judged(self):
        inner = (
            "    switch (k) {\n      case 1:\n"
            "        FileReader r = new FileReader(p);\n"
            "        try { r.read(); } finally { r.close(); }\n"
            "        break;\n      default:\n        break;\n    }"
        )
        self.assertEqual(
            len(found(errors_resources.Err006, self.OPEN + method(inner))), 1
        )

    def test_a_local_class_is_a_scope_of_its_own(self):
        inner = (
            "    FileReader r = new FileReader(p);\n"
            "    try { r.read(); } finally { }\n"
            "    class L {\n      void n(FileReader r) throws Exception {\n"
            "        try { r.read(); } finally { r.close(); }\n      }\n    }"
        )
        self.assertEqual(
            found(errors_resources.Err006, self.OPEN + method(inner)), []
        )

    def test_a_catch_variable_of_the_name_is_not_a_local(self):
        inner = (
            "    try { f(); } catch (Exception r) {\n"
            "      r = new FileReader(p);\n"
            "      try { f(); } finally { r.close(); }\n    }"
        )
        self.assertEqual(
            found(errors_resources.Err006, self.OPEN + method(inner)), []
        )

    def test_a_resource_variable_is_not_a_local(self):
        inner = (
            "    try (FileReader r = new FileReader(p)) {\n"
            "      try { f(); } finally { r.close(); }\n    }"
        )
        self.assertEqual(
            found(errors_resources.Err006, self.OPEN + method(inner)), []
        )

    def test_a_loop_variable_is_not_a_local_declaration(self):
        inner = (
            "    for (FileReader r : list) {\n"
            "      try { f(); } finally { r.close(); }\n    }"
        )
        self.assertEqual(
            found(errors_resources.Err006, self.OPEN + method(inner)), []
        )

    def test_a_close_with_an_argument_is_not_a_close(self):
        inner = (
            "    FileReader r = new FileReader(p);\n"
            "    try { f(); } finally { r.close(1); }"
        )
        self.assertEqual(
            found(errors_resources.Err006, self.OPEN + method(inner)), []
        )

    def test_a_close_of_a_field_chain_is_not_judged(self):
        inner = (
            "    FileReader r = new FileReader(p);\n"
            "    try { f(); } finally { this.r.close(); }"
        )
        self.assertEqual(
            found(errors_resources.Err006, self.OPEN + method(inner)), []
        )

    def test_a_variable_that_is_never_opened_passes(self):
        inner = (
            "    FileReader r = null;\n    try { f(); } finally { r.close(); }"
        )
        self.assertEqual(
            found(errors_resources.Err006, self.OPEN + method(inner)), []
        )

    def test_an_assignment_to_a_field_is_not_a_local(self):
        inner = (
            "    r = new FileReader(p);\n    try { f(); } finally { "
            "r.close(); }"
        )
        self.assertEqual(
            found(errors_resources.Err006, self.OPEN + method(inner)), []
        )

    def test_a_method_with_no_body_is_not_judged(self):
        body = "abstract class A {\n  abstract void m();\n}"
        self.assertEqual(found(errors_resources.Err006, body), [])

    def test_a_declared_type_of_the_name_is_not_a_jdk_name(self):
        inner = (
            "    FileReader r = new FileReader(p);\n"
            "    try { f(); } finally { r.close(); }"
        )
        body = method(inner) + "\nclass FileReader { }"
        self.assertEqual(found(errors_resources.Err006, self.OPEN + body), [])


class TheErr007Rule(unittest.TestCase):
    def test_a_return_in_a_finally_fails_at_the_keyword(self):
        inner = "    try { f(); } finally { return; }"
        self.assertEqual(found(errors_flow.Err007, method(inner)), [(6, 28)])

    def test_a_break_of_a_loop_in_the_finally_passes(self):
        inner = "    try { f(); } finally { while (x) { break; } }"
        self.assertEqual(found(errors_flow.Err007, method(inner)), [])

    def test_a_continue_in_a_switch_in_the_finally_leaves_it(self):
        inner = (
            "    while (x) { try { f(); } finally { switch (k) { "
            "default: continue; } } }"
        )
        self.assertEqual(len(found(errors_flow.Err007, method(inner))), 1)

    def test_a_labelled_continue_with_its_label_inside_passes(self):
        inner = "    try { f(); } finally { a: while (x) { continue a; } }"
        self.assertEqual(found(errors_flow.Err007, method(inner)), [])

    def test_a_return_in_a_lambda_in_the_finally_passes(self):
        inner = "    try { f(); } finally { Runnable r = () -> { return; }; }"
        self.assertEqual(found(errors_flow.Err007, method(inner)), [])

    def test_a_return_in_a_method_of_a_local_class_passes(self):
        inner = "    try { f(); } finally { class L { void n() { return; } } }"
        self.assertEqual(found(errors_flow.Err007, method(inner)), [])

    def test_a_throw_in_the_try_block_of_a_try_with_a_catch_passes(self):
        inner = (
            "    try { f(); } finally { try { throw new E(); } catch "
            "(E e) { } }"
        )
        self.assertEqual(found(errors_flow.Err007, method(inner)), [])

    def test_a_throw_in_a_try_with_only_resources_and_catch_passes(self):
        inner = (
            "    try { f(); } finally { try (A a = b()) { throw new "
            "E(); } catch (E e) { } }"
        )
        self.assertEqual(found(errors_flow.Err007, method(inner)), [])

    def test_a_jump_after_the_finally_passes(self):
        inner = "    try { f(); } finally { g(); }\n    return;"
        self.assertEqual(found(errors_flow.Err007, method(inner)), [])

    def test_a_return_in_a_nested_finally_is_one_finding(self):
        inner = "    try { f(); } finally { try { g(); } finally { return; } }"
        self.assertEqual(len(found(errors_flow.Err007, method(inner))), 1)

    def test_a_jump_in_a_constructor_finally_fails(self):
        body = (
            "class A {\n  A() {\n    try { f(); } finally { return; }\n  }\n}"
        )
        self.assertEqual(len(found(errors_flow.Err007, body)), 1)

    def test_a_return_in_an_anonymous_class_in_a_finally_passes(self):
        inner = (
            "    try { f(); } finally {\n"
            "      Object o = new Object() { int n() { return 1; } };\n    }"
        )
        self.assertEqual(found(errors_flow.Err007, method(inner)), [])
