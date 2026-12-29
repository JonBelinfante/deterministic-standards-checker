# python-kind: test
"""Tests of the rules in rules/concurrency.py."""

import unittest

from javacheck.rules import concurrency
from javacheck.sources import Source
from javacheck.syntax import parse


def outcome(rule, body, kind="library", imports=""):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.
        imports: The import lines.

    Returns:
        The outcome of the rule.
    """
    data = (
        f"// java-kind: {kind}\n\npackage "
        f"com.example;\n{imports}\n{body}\n"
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


def in_method(code, name="m"):
    """Wrap code as the body of a method of a class.

    Args:
        code: The code to place in the body.
        name: The name of the method.

    Returns:
        The source of the class.
    """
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
        self.assertFalse(
            outcome(concurrency.Conc001, body, kind="test").applicable
        )

    def test_an_extends_is_reported_at_the_thread(self):
        self.assertEqual(
            found(concurrency.Conc001, "class A extends Thread {}"), [(5, 17)]
        )

    def test_a_class_that_extends_another_class_is_not_judged(self):
        self.assertEqual(
            found(concurrency.Conc001, "class A extends Object {}"), []
        )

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


class TheConc001RuleSecond(unittest.TestCase):
    def test_a_declared_type_parameter_named_thread_is_not_judged(self):
        body = "class A<Thread> { Object m() { return new Thread(); } }"
        self.assertEqual(found(concurrency.Conc001, body), [])

    def test_a_hook_call_with_a_non_creation_argument_is_not_exempt(self):
        code = "Runtime.getRuntime().addShutdownHook(make());\nnew Thread();"
        self.assertEqual(found(concurrency.Conc001, in_method(code)), [(8, 5)])

    def test_a_hook_call_on_a_chain_that_is_not_a_runtime_is_not_exempt(self):
        code = "this.a.getRuntime().addShutdownHook(new Thread());"
        self.assertEqual(
            found(concurrency.Conc001, in_method(code)), [(7, 41)]
        )

    def test_a_hook_call_with_no_runtime_call_is_not_exempt(self):
        code = "a.addShutdownHook(new Thread());"
        self.assertEqual(
            found(concurrency.Conc001, in_method(code)), [(7, 23)]
        )

    def test_a_hook_call_of_a_call_with_arguments_is_not_exempt(self):
        code = "Runtime.getRuntime(1).addShutdownHook(new Thread());"
        self.assertEqual(
            found(concurrency.Conc001, in_method(code)), [(7, 43)]
        )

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
        self.assertFalse(
            outcome(concurrency.Conc002, body, kind="test").applicable
        )


FORMAT = "import java.text.SimpleDateFormat;"


def in_class(code, header="class A"):
    """Wrap code as the body of a class.

    Args:
        code: The code to place in the body.
        header: The package line before the body.

    Returns:
        The source of the class.
    """
    return f"{header} {{\n{code}\n}}"


class TheConc003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(concurrency.Conc003, concurrency.RULES)

    def test_a_static_field_is_reported_at_its_name(self):
        body = in_class("static SimpleDateFormat f;")
        self.assertEqual(
            found(concurrency.Conc003, body, imports=FORMAT), [(6, 25)]
        )

    def test_an_instance_field_is_not_judged(self):
        body = in_class("SimpleDateFormat f = new SimpleDateFormat();")
        self.assertEqual(found(concurrency.Conc003, body, imports=FORMAT), [])

    def test_a_field_with_no_modifiers_in_a_class_is_not_judged(self):
        body = in_class("int f;")
        self.assertEqual(found(concurrency.Conc003, body), [])

    def test_an_annotation_type_field_counts_as_static(self):
        body = in_class("SimpleDateFormat F = null;", "@interface A")
        self.assertEqual(
            found(concurrency.Conc003, body, imports=FORMAT), [(6, 18)]
        )

    def test_the_initialiser_alone_is_a_finding(self):
        body = in_class("static Object f = new SimpleDateFormat();")
        self.assertEqual(
            found(concurrency.Conc003, body, imports=FORMAT), [(6, 15)]
        )

    def test_the_type_and_the_initialiser_are_one_finding_for_a_name(self):
        body = in_class("static SimpleDateFormat f = new SimpleDateFormat();")
        self.assertEqual(
            len(found(concurrency.Conc003, body, imports=FORMAT)), 1
        )

    def test_an_anonymous_subclass_initialiser_is_not_judged(self):
        body = in_class("static Object f = new SimpleDateFormat() {};")
        self.assertEqual(found(concurrency.Conc003, body, imports=FORMAT), [])

    def test_a_parenthesised_cast_or_conditional_initialiser_is_not_judged(
        self,
    ):
        for init in (
            "(new SimpleDateFormat())",
            "(Object) new SimpleDateFormat()",
            "x ? new SimpleDateFormat() : null",
        ):
            with self.subTest(init=init):
                body = in_class(f"static Object f = {init};")
                self.assertEqual(
                    found(concurrency.Conc003, body, imports=FORMAT), []
                )


class TheConc003RuleSecond(unittest.TestCase):
    def test_the_right_type_with_a_call_initialiser_is_one_finding_at_the_name(
        self,
    ):
        body = in_class("static SimpleDateFormat f = make();")
        self.assertEqual(
            found(concurrency.Conc003, body, imports=FORMAT), [(6, 25)]
        )

    def test_an_inner_creation_is_not_judged(self):
        body = in_class("static Object f = outer.new SimpleDateFormat();")
        self.assertEqual(found(concurrency.Conc003, body, imports=FORMAT), [])

    def test_an_array_type_is_not_judged(self):
        body = in_class("static SimpleDateFormat[] f;")
        self.assertEqual(found(concurrency.Conc003, body, imports=FORMAT), [])

    def test_a_type_with_a_type_argument_is_not_judged(self):
        body = in_class("static List<SimpleDateFormat> f;")
        self.assertEqual(found(concurrency.Conc003, body, imports=FORMAT), [])

    def test_a_name_without_an_import_is_not_judged(self):
        body = in_class("static SimpleDateFormat f;")
        self.assertEqual(found(concurrency.Conc003, body), [])

    def test_a_qualified_name_of_another_package_is_not_judged(self):
        body = in_class("static java.util.SimpleDateFormat f;")
        self.assertEqual(found(concurrency.Conc003, body), [])

    def test_a_test_file_is_not_applicable(self):
        body = in_class("static SimpleDateFormat f;")
        result = outcome(
            concurrency.Conc003, body, kind="test", imports=FORMAT
        )
        self.assertFalse(result.applicable)

    def test_an_application_file_is_judged(self):
        body = in_class("static SimpleDateFormat f;")
        result = outcome(
            concurrency.Conc003, body, kind="application", imports=FORMAT
        )
        self.assertEqual(len(result.findings), 1)

    def test_the_detail_names_the_shape_only(self):
        body = in_class("static SimpleDateFormat secret;")
        result = outcome(concurrency.Conc003, body, imports=FORMAT)
        self.assertNotIn("secret", result.findings[0].detail)


class TheConc004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(concurrency.Conc004, concurrency.RULES)

    def test_a_call_with_a_receiver_is_reported_at_the_receiver(self):
        self.assertEqual(
            found(concurrency.Conc004, in_method("lock.wait();")), [(7, 1)]
        )

    def test_a_call_with_no_receiver_is_reported_at_wait(self):
        self.assertEqual(
            found(concurrency.Conc004, in_method("wait();")), [(7, 1)]
        )

    def test_a_call_in_a_while_body_is_not_judged(self):
        code = "while (x) { lock.wait(); }"
        self.assertEqual(found(concurrency.Conc004, in_method(code)), [])

    def test_a_call_in_a_do_body_is_not_judged(self):
        code = "do { lock.wait(1, 2); } while (x);"
        self.assertEqual(found(concurrency.Conc004, in_method(code)), [])

    def test_a_call_in_the_condition_is_judged(self):
        code = "while (lock.wait(1)) { }"
        self.assertEqual(len(found(concurrency.Conc004, in_method(code))), 1)

    def test_a_call_in_a_for_body_is_judged(self):
        code = "for (;;) { lock.wait(); }"
        self.assertEqual(len(found(concurrency.Conc004, in_method(code))), 1)

    def test_a_call_with_three_arguments_is_not_judged(self):
        self.assertEqual(
            found(concurrency.Conc004, in_method("lock.wait(1, 2, 3);")), []
        )

    def test_a_chain_with_two_waits_gives_two_findings(self):
        code = "lock.wait().wait();"
        self.assertEqual(len(found(concurrency.Conc004, in_method(code))), 2)

    def test_a_call_in_a_lambda_is_cut_off_from_the_loop(self):
        code = "while (x) { Runnable r = () -> lock.wait(); }"
        self.assertEqual(len(found(concurrency.Conc004, in_method(code))), 1)


class TheConc004RuleSecond(unittest.TestCase):
    def test_a_call_in_an_anonymous_class_is_cut_off_from_the_loop(self):
        code = "while (x) { new Object() { void n() { lock.wait(); } }; }"
        self.assertEqual(len(found(concurrency.Conc004, in_method(code))), 1)

    def test_a_call_in_an_argument_of_a_creation_in_a_loop_is_not_judged(self):
        code = (
            "while (x) { new Object() { }; use(wait()); new "
            "Object(wait()) { }; }"
        )
        self.assertEqual(found(concurrency.Conc004, in_method(code)), [])

    def test_a_loop_in_an_anonymous_class_counts(self):
        code = "new Object() { void n() { while (x) { lock.wait(); } } };"
        self.assertEqual(found(concurrency.Conc004, in_method(code)), [])

    def test_a_loop_round_a_creation_is_cut_off_at_a_class_body(self):
        code = "while (x) { new Object() { int f = lock.wait(); }; }"
        self.assertEqual(len(found(concurrency.Conc004, in_method(code))), 1)

    def test_a_loop_round_a_method_is_not_counted(self):
        body = (
            "class A {\nvoid m() {\nwhile (x) {\nclass B { void n() { "
            "wait(); } }\n}\n}\n}"
        )
        self.assertEqual(len(found(concurrency.Conc004, body)), 1)

    def test_a_declaration_is_not_a_call(self):
        self.assertEqual(
            found(concurrency.Conc004, "class A { void wait(int a) {} }"), []
        )

    def test_a_method_reference_is_not_a_call(self):
        self.assertEqual(
            found(concurrency.Conc004, in_method("run(lock::wait);")), []
        )

    def test_a_call_of_another_name_is_not_judged(self):
        self.assertEqual(
            found(concurrency.Conc004, in_method("lock.await();")), []
        )

    def test_a_test_file_is_not_applicable(self):
        result = outcome(
            concurrency.Conc004, in_method("wait();"), kind="test"
        )
        self.assertFalse(result.applicable)

    def test_the_detail_names_the_shape_only(self):
        result = outcome(concurrency.Conc004, in_method("secret.wait();"))
        self.assertNotIn("secret", result.findings[0].detail)


class TheConc004BodiesReading(unittest.TestCase):
    def test_a_constructor_wait_outside_a_loop_is_judged(self):
        self.assertEqual(
            len(found(concurrency.Conc004, "class A { A() { wait(); } }")), 1
        )

    def test_a_constructor_wait_in_a_loop_is_not_judged(self):
        body = "class A { A() { while (x) { wait(); } } }"
        self.assertEqual(found(concurrency.Conc004, body), [])

    def test_an_initialiser_block_wait_is_judged(self):
        self.assertEqual(
            len(found(concurrency.Conc004, "class A { { wait(); } }")), 1
        )

    def test_an_initialiser_block_wait_in_a_loop_is_not_judged(self):
        body = "class A { { do { wait(); } while (x); } }"
        self.assertEqual(found(concurrency.Conc004, body), [])

    def test_a_field_initialiser_wait_is_judged(self):
        self.assertEqual(
            len(found(concurrency.Conc004, "class A { int f = wait(1); }")), 1
        )


class TheConc003And004Branches(unittest.TestCase):
    def test_a_static_field_of_a_primitive_type_is_not_judged(self):
        body = in_class("static int f;")
        self.assertEqual(found(concurrency.Conc003, body, imports=FORMAT), [])

    def test_a_field_with_no_modifiers_is_not_judged(self):
        body = in_class("SimpleDateFormat f;")
        self.assertEqual(found(concurrency.Conc003, body, imports=FORMAT), [])

    def test_a_wait_in_a_field_of_an_anonymous_class_in_a_loop_is_judged(self):
        code = "while (x) { Object o = new Object() { int n = wait(5); }; }"
        self.assertEqual(len(found(concurrency.Conc004, in_method(code))), 1)

    def test_a_wait_in_the_arguments_of_a_creation_in_a_loop_is_not_judged(
        self,
    ):
        code = "while (x) { Object o = new Object(wait(5)) { }; }"
        self.assertEqual(found(concurrency.Conc004, in_method(code)), [])

    def test_a_wait_in_the_arguments_of_a_creation_without_body_is_not_judged(
        self,
    ):
        code = "while (x) { Object o = new Object(wait(5)); }"
        self.assertEqual(found(concurrency.Conc004, in_method(code)), [])
