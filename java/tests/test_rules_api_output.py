# python-kind: test
"""Tests of the rules in rules/api_output.py."""

import unittest

from javacheck.rules import api_output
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


def method(statement):
    """Wrap code as a method of a class.

    Args:
        statement: The statement to place in the method.

    Returns:
        The source of the class.
    """
    return "class A {\n  void m(Exception e) {\n    " + statement + "\n  }\n}"


class TheApi007Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api_output.Api007, api_output.RULES)

    def test_a_print_call_is_a_finding(self):
        self.assertEqual(
            found(api_output.Api007, method("System.out.println(1);")),
            [(6, 5)],
        )

    def test_a_file_that_is_not_a_library_is_not_judged(self):
        for kind in ("application", "test", None):
            body = method("System.out.println(1);")
            self.assertFalse(
                run(api_output.Api007, body, kind=kind).applicable
            )

    def test_the_name_written_in_full_is_judged(self):
        body = method("java.lang.System.err.print(1);")
        self.assertEqual(found(api_output.Api007, body), [(6, 5)])

    def test_a_stream_name_that_is_not_out_or_err_is_not_judged(self):
        self.assertEqual(
            found(api_output.Api007, method("System.in.write(1);")), []
        )

    def test_a_package_and_type_with_no_link_after_them_is_not_judged(self):
        body = "class A {\n  Object o = java.lang.System;\n}"
        self.assertEqual(found(api_output.Api007, body), [])

    def test_a_chain_that_ends_at_the_name_is_not_judged(self):
        self.assertEqual(
            found(api_output.Api007, method("System.getenv();")), []
        )

    def test_a_call_after_the_first_is_not_a_print_of_the_stream(self):
        body = method('System.out.append("a").println("b");')
        self.assertEqual(found(api_output.Api007, body), [(6, 5)])

    def test_a_print_call_not_on_the_stream_is_not_judged(self):
        body = method("System.console().println(1);")
        self.assertEqual(found(api_output.Api007, body), [])


class TheApi007RuleSecond(unittest.TestCase):
    def test_a_print_in_a_package_annotation_is_judged(self):
        data = (
            b"// java-kind: library\n\n"
            b"@A(System.out.println(1))\npackage com.example;\n"
        )
        source = Source("package-info.java", data, parse.parse(data))
        outcome = api_output.Api007().check(source)
        self.assertEqual(len(outcome.findings), 1)

    def test_a_chain_that_is_not_a_link_of_fields_is_not_a_stream(self):
        body = method("e.printStackTrace(System.out.checkError());")
        self.assertEqual(found(api_output.Api007, body), [])

    def test_a_stack_trace_with_a_stream_is_a_finding(self):
        body = method("e.printStackTrace(System.err);")
        self.assertEqual(found(api_output.Api007, body), [(6, 5)])

    def test_a_stack_trace_with_two_arguments_is_not_judged(self):
        body = method("e.printStackTrace(System.err, 1);")
        self.assertEqual(found(api_output.Api007, body), [])

    def test_a_stack_trace_with_no_argument_is_not_judged(self):
        self.assertEqual(
            found(api_output.Api007, method("e.printStackTrace();")), []
        )

    def test_a_stack_trace_with_a_name_is_not_judged(self):
        body = method("e.printStackTrace(out);")
        self.assertEqual(found(api_output.Api007, body), [])

    def test_a_stack_trace_without_a_receiver_is_judged(self):
        body = method("printStackTrace(System.out);")
        self.assertEqual(found(api_output.Api007, body), [(6, 5)])

    def test_a_call_of_another_name_without_a_receiver_is_not_judged(self):
        self.assertEqual(
            found(api_output.Api007, method("println(System.out);")), []
        )

    def test_a_field_link_before_the_call_does_not_count(self):
        body = method("System.out.x.println(1);")
        self.assertEqual(found(api_output.Api007, body), [])

    def test_two_calls_in_a_chain_are_two_findings(self):
        body = method(
            "System.out.append(1); e.getCause().printStackTrace(System.out);"
        )
        self.assertEqual(len(found(api_output.Api007, body)), 2)


class TheApi008Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api_output.Api008, api_output.RULES)

    def test_a_boxing_constructor_is_a_finding(self):
        body = "class A {\n  Object o = new Integer(5);\n}"
        self.assertEqual(found(api_output.Api008, body), [(5, 18)])

    def test_the_name_written_in_full_is_judged_at_its_first_part(self):
        body = "class A {\n  Object o = new java.lang.Long(5);\n}"
        self.assertEqual(found(api_output.Api008, body), [(5, 18)])

    def test_the_name_of_another_package_is_not_judged(self):
        body = "class A {\n  Object o = new com.other.Long(5);\n}"
        self.assertEqual(found(api_output.Api008, body), [])

    def test_a_class_that_is_not_boxed_is_not_judged(self):
        body = "class A {\n  Object o = new Object();\n}"
        self.assertEqual(found(api_output.Api008, body), [])

    def test_an_inner_class_creation_is_not_judged(self):
        body = "class A {\n  Object o = outer.new Long(5);\n}"
        self.assertEqual(found(api_output.Api008, body), [])

    def test_a_file_with_no_creation_is_not_applicable(self):
        self.assertFalse(run(api_output.Api008, "class A {\n}").applicable)
