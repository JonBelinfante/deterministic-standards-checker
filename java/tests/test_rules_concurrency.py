# python-kind: test
"""Tests of the rules in rules/concurrency.py."""

import unittest

from javacheck.rules import concurrency
from javacheck.sources import Source
from javacheck.syntax import parse


def outcome(rule, body, kind="library", imports=""):
    data = f"// java-kind: {kind}\n\npackage com.example;\n{imports}\n{body}\n".encode()
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


def found(rule, body, **kwargs):
    return [(f.line, f.column) for f in outcome(rule, body, **kwargs).findings]


def in_method(code, name="m"):
    return f"class A {{\nvoid {name}() {{\n{code}\n}}\n}}"


class TheConc001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(concurrency.Conc001, concurrency.RULES)

    def test_a_creation_is_reported_at_the_thread_after_new(self):
        body = in_method("Object o = new Thread();")
        self.assertEqual(found(concurrency.Conc001, body), [(7, 16)])

    def test_a_file_with_no_thread_is_judged_with_no_finding(self):
        result = outcome(concurrency.Conc001, "class A {}")
        self.assertTrue(result.applicable)
        self.assertEqual(result.findings, ())

    def test_a_test_file_is_not_applicable(self):
        body = in_method("new Thread();")
        self.assertFalse(outcome(concurrency.Conc001, body, kind="test").applicable)

    def test_an_extends_is_reported_at_the_thread(self):
        self.assertEqual(
            found(concurrency.Conc001, "class A extends Thread {}"), [(5, 17)]
        )

    def test_a_class_that_extends_another_class_is_not_judged(self):
        self.assertEqual(found(concurrency.Conc001, "class A extends Object {}"), [])

    def test_a_class_with_no_extends_is_not_judged(self):
        self.assertEqual(found(concurrency.Conc001, "class A {}"), [])

    def test_a_creation_of_another_class_is_not_judged(self):
        self.assertEqual(
            found(concurrency.Conc001, in_method("new Object();")), []
        )

    def test_an_inner_creation_is_not_a_thread(self):
        self.assertEqual(
            found(concurrency.Conc001, in_method("outer.new Thread();")), []
        )

    def test_a_declared_type_parameter_named_thread_is_not_judged(self):
        body = "class A<Thread> { Object m() { return new Thread(); } }"
        self.assertEqual(found(concurrency.Conc001, body), [])

    def test_a_hook_call_with_a_non_creation_argument_is_not_exempt(self):
        code = "Runtime.getRuntime().addShutdownHook(make());\nnew Thread();"
        self.assertEqual(found(concurrency.Conc001, in_method(code)), [(8, 5)])

    def test_a_hook_call_on_a_chain_that_is_not_a_runtime_is_not_exempt(self):
        code = "this.a.getRuntime().addShutdownHook(new Thread());"
        self.assertEqual(found(concurrency.Conc001, in_method(code)), [(7, 41)])

    def test_a_hook_call_with_no_runtime_call_is_not_exempt(self):
        code = "a.addShutdownHook(new Thread());"
        self.assertEqual(found(concurrency.Conc001, in_method(code)), [(7, 23)])

    def test_a_hook_call_of_a_call_with_arguments_is_not_exempt(self):
        code = "Runtime.getRuntime(1).addShutdownHook(new Thread());"
        self.assertEqual(found(concurrency.Conc001, in_method(code)), [(7, 43)])

    def test_a_hook_class_with_a_qualified_name_is_not_recognised(self):
        code = "Runtime.getRuntime().addShutdownHook(new a.Hook());"
        body = in_method(code) + "\nclass Hook extends Thread {}"
        self.assertEqual(len(found(concurrency.Conc001, body)), 1)

    def test_a_constructor_is_a_boundary_for_the_factory_name(self):
        body = "class A {\nA() { new Thread(); }\n}"
        self.assertEqual(found(concurrency.Conc001, body), [(6, 11)])

    def test_the_arguments_of_an_anonymous_class_are_not_its_body(self):
        code = "new Object(new Thread()) { };"
        self.assertEqual(
            found(concurrency.Conc001, in_method(code, name="newThread")), []
        )

    def test_a_field_initialiser_is_not_in_the_factory(self):
        body = "class A {\nThread t = new Thread();\n}"
        self.assertEqual(found(concurrency.Conc001, body), [(6, 16)])


class TheConc002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(concurrency.Conc002, concurrency.RULES)

    def test_a_public_synchronized_method_is_reported_at_its_name(self):
        body = "class A {\npublic synchronized void m() {}\n}"
        self.assertEqual(found(concurrency.Conc002, body), [(6, 26)])

    def test_a_method_with_no_modifiers_is_not_judged(self):
        body = "class A {\nvoid m() {}\n}"
        self.assertEqual(found(concurrency.Conc002, body), [])

    def test_a_synchronized_method_that_is_not_public_is_not_judged(self):
        body = "class A {\nsynchronized void m() {}\n}"
        self.assertEqual(found(concurrency.Conc002, body), [])

    def test_a_public_method_that_is_not_synchronized_is_not_judged(self):
        body = "class A {\npublic void m() {}\n}"
        self.assertEqual(found(concurrency.Conc002, body), [])

    def test_a_test_file_is_not_applicable(self):
        body = "class A {\npublic synchronized void m() {}\n}"
        self.assertFalse(outcome(concurrency.Conc002, body, kind="test").applicable)
