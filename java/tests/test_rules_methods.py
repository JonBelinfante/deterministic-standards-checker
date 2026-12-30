# python-kind: test
"""Tests of the rules in rules/methods.py."""

import unittest

from javacheck.rules import methods
from javacheck.sources import Source
from javacheck.syntax import parse


def outcome(rule, body, kind="library"):
    """Give the outcome.

    Args:
        rule: The rule.
        body: The body.
        kind: The kind.

    Returns:
        The result.
    """
    data = f"// java-kind: {kind}\n\npackage com.example;\n{body}\n".encode()
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


def found(rule, body, **kwargs):
    """Give the found.

    Args:
        rule: The rule.
        body: The body.
        **kwargs: The kwargs.

    Returns:
        The result.
    """
    return [
        (finding.line, finding.column)
        for finding in outcome(rule, body, **kwargs).findings
    ]


def branches(count):
    """Give the branches.

    Args:
        count: The count.

    Returns:
        The result.
    """
    return "".join("if (a) { a = !a; }\n" for _ in range(count))


def method(count, name="m"):
    """Give the method.

    Args:
        count: The count.
        name: The name.

    Returns:
        The result.
    """
    return f"class A {{ void {name}(boolean a) {{\n{branches(count)}}} }}"


class TheFunc001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(methods.Func001, methods.RULES)

    def test_a_file_with_no_member_is_not_applicable(self):
        self.assertFalse(outcome(methods.Func001, "class A { }").applicable)

    def test_seven_ifs_pass_and_eight_fail_at_the_name(self):
        self.assertEqual(found(methods.Func001, method(7)), [])
        self.assertEqual(found(methods.Func001, method(8)), [(4, 16)])

    def test_an_abstract_method_has_a_complexity_of_one(self):
        body = "abstract class A { abstract void m(); }"
        self.assertEqual(found(methods.Func001, body), [])

    def test_a_static_initialiser_is_reported_at_its_brace(self):
        body = f"class A {{ static {{\n{branches(8)}}} }}"
        self.assertEqual(found(methods.Func001, body), [(4, 18)])

    def test_the_detail_names_no_value(self):
        detail = outcome(methods.Func001, method(8, "q9z7")).findings[0].detail
        self.assertNotIn("q9z7", detail)


class TheFunc002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(methods.Func002, methods.RULES)

    def test_an_initialiser_alone_is_not_applicable(self):
        body = f"class A {{ {{\n{branches(60)}}} }}"
        self.assertFalse(outcome(methods.Func002, body).applicable)

    def test_forty_lines_pass_and_forty_one_fail(self):
        self.assertEqual(found(methods.Func002, method(38)), [])
        self.assertEqual(found(methods.Func002, method(39)), [(4, 16)])

    def test_the_count_starts_at_the_first_modifier(self):
        body = (
            "class A {\n@Deprecated\npublic void m() {\n" + "\n" * 38 + "}\n}"
        )
        self.assertEqual(found(methods.Func002, body), [(6, 13)])
        short = (
            "class A {\n@Deprecated\npublic void m() {\n" + "\n" * 37 + "}\n}"
        )
        self.assertEqual(found(methods.Func002, short), [])

    def test_a_method_without_a_body_is_one_line(self):
        body = "interface A { void m(); }"
        self.assertEqual(found(methods.Func002, body), [])

    def test_the_detail_names_no_value(self):
        detail = (
            outcome(methods.Func002, method(39, "q9z7")).findings[0].detail
        )
        self.assertNotIn("q9z7", detail)


def parameters(count):
    """Give the parameters.

    Args:
        count: The count.

    Returns:
        The result.
    """
    return ", ".join(f"int p{index}" for index in range(count))


class TheFunc003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(methods.Func003, methods.RULES)

    def test_an_initialiser_alone_is_not_applicable(self):
        self.assertFalse(
            outcome(methods.Func003, "class A { { } }").applicable
        )

    def test_five_pass_and_six_fail(self):
        five = f"class A {{ void m({parameters(5)}) {{ }} }}"
        six = f"class A {{ void m({parameters(6)}) {{ }} }}"
        self.assertEqual(found(methods.Func003, five), [])
        self.assertEqual(found(methods.Func003, six), [(4, 16)])

    def test_a_canonical_constructor_is_exempt(self):
        body = f"record R({parameters(6)}) {{ R({parameters(6)}) {{ }} }}"
        self.assertEqual(found(methods.Func003, body), [])

    def test_a_canonical_constructor_with_varargs_is_exempt(self):
        body = "record R(int a, int b, int c, int d, int e, int... f) {\n"
        body += "R(int a, int b, int c, int d, int e, int... f) { } }"
        self.assertEqual(found(methods.Func003, body), [])

    def test_components_in_another_order_are_not_canonical(self):
        body = "record R(int a, int b, int c, int d, int e, int f) {\n"
        body += "R(int b, int a, int c, int d, int e, int f) { } }"
        self.assertEqual(len(found(methods.Func003, body)), 1)

    def test_a_different_bracket_count_is_not_canonical(self):
        body = "record R(int a, int b, int c, int d, int e, int f) {\n"
        body += "R(int a, int b, int c, int d, int e, int f[]) { } }"
        self.assertEqual(len(found(methods.Func003, body)), 1)

    def test_a_class_has_no_canonical_constructor(self):
        body = f"class A {{ A({parameters(6)}) {{ }} }}"
        self.assertEqual(len(found(methods.Func003, body)), 1)

    def test_a_constructor_of_a_class_in_a_record_is_judged(self):
        body = (
            f"record R({parameters(6)}) {{ class C {{ C({parameters(6)}) "
            "{ } } }"
        )
        self.assertEqual(len(found(methods.Func003, body)), 1)

    def test_the_detail_names_no_value(self):
        body = f"class A {{ void q9z7({parameters(6)}) {{ }} }}"
        detail = outcome(methods.Func003, body).findings[0].detail
        self.assertNotIn("q9z7", detail)


def nested_ifs(count, inner="a = !a;"):
    """Give the nested ifs.

    Args:
        count: The count.
        inner: The inner.

    Returns:
        The result.
    """
    text = inner
    for _ in range(count):
        text = f"if (a) {{ {text} }}"
    return text


def in_method(statements, parameters="boolean a", name="m", result="void"):
    """Give the in method.

    Args:
        statements: The statements.
        parameters: The parameters.
        name: The name.
        result: The result.

    Returns:
        The result.
    """
    return f"class A {{ {result} {name}({parameters}) {{\n{statements}\n}} }}"


class TheFunc004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(methods.Func004, methods.RULES)

    def test_three_levels_pass_and_four_fail_at_the_name(self):
        self.assertEqual(found(methods.Func004, in_method(nested_ifs(3))), [])
        self.assertEqual(
            found(methods.Func004, in_method(nested_ifs(4))), [(4, 16)]
        )

    def test_a_constructor_and_an_initialiser_are_not_applicable(self):
        for body in (
            f"class A {{ A(boolean a) {{ {nested_ifs(6)} }} }}",
            f"class A {{ {{ boolean a = true; {nested_ifs(6)} }} }}",
            f"record R(boolean a) {{ R {{ {nested_ifs(6)} }} }}",
        ):
            with self.subTest(body):
                self.assertFalse(outcome(methods.Func004, body).applicable)

    def test_a_switch_expression_is_a_level(self):
        inner = nested_ifs(2)
        body = f"int x = switch (n) {{ default -> {{ {inner} yield 1; }} }};"
        text = in_method(
            f"if (a) {{ if (a) {{ {body} }} }}", "boolean a, int n"
        )
        self.assertEqual(len(found(methods.Func004, text)), 1)

    def test_the_detail_names_no_value(self):
        text = in_method(nested_ifs(4), name="q9z7")
        detail = outcome(methods.Func004, text).findings[0].detail
        self.assertNotIn("q9z7", detail)


def returns(count):
    """Give the returns.

    Args:
        count: The count.

    Returns:
        The result.
    """
    return "return;" * count


class TheFunc005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(methods.Func005, methods.RULES)

    def test_four_pass_and_five_fail_at_the_name(self):
        self.assertEqual(found(methods.Func005, in_method(returns(4))), [])
        self.assertEqual(
            found(methods.Func005, in_method(returns(5))), [(4, 16)]
        )

    def test_equals_and_compare_to_are_exempt_by_name_only(self):
        for name, expected in (
            ("equals", 0),
            ("compareTo", 0),
            ("equalsAll", 1),
            ("compare", 1),
        ):
            with self.subTest(name):
                text = in_method(returns(5), name=name)
                self.assertEqual(len(found(methods.Func005, text)), expected)

    def test_a_constructor_is_not_applicable(self):
        body = f"class A {{ A() {{ {returns(9)} }} }}"
        self.assertFalse(outcome(methods.Func005, body).applicable)

    def test_the_returns_of_a_lambda_are_not_counted(self):
        text = in_method(f"Runnable r = () -> {{ {returns(9)} }};")
        self.assertEqual(found(methods.Func005, text), [])

    def test_the_detail_names_no_value(self):
        text = in_method(returns(5), name="q9z7")
        detail = outcome(methods.Func005, text).findings[0].detail
        self.assertNotIn("q9z7", detail)


class TheFunc006Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(methods.Func006, methods.RULES)

    def test_a_flag_as_a_condition_fails_at_its_name(self):
        text = in_method("if (a) { }")
        self.assertEqual(found(methods.Func006, text), [(4, 26)])

    def test_each_kind_of_condition_counts(self):
        for statement in (
            "if (!a) { }",
            "int x = a ? 1 : 2;",
            "while (a) { }",
            "do { } while (!a);",
            "for (;a;) { }",
            "if (!(a)) { }",
            "if (((a))) { }",
            "if (!!a) { }",
        ):
            with self.subTest(statement):
                text = in_method(statement)
                self.assertEqual(len(found(methods.Func006, text)), 1)

    def test_other_uses_pass(self):
        for statement in (
            "if (a && a) { }",
            "if (a == true) { }",
            "boolean b = a;",
            "int y = b(a);",
            "for (;;) { if (b(a)) { } }",
        ):
            with self.subTest(statement):
                text = in_method(statement)
                self.assertEqual(found(methods.Func006, text), [])

    def test_only_a_single_primitive_boolean_is_judged(self):
        for parameters in (
            "Boolean a",
            "boolean... a",
            "boolean a[]",
            "int a",
        ):
            with self.subTest(parameters):
                text = in_method("if (a) { }", parameters)
                self.assertEqual(found(methods.Func006, text), [])

    def test_a_modifier_does_not_hide_the_flag(self):
        text = in_method("if (a) { }", "final boolean a")
        self.assertEqual(len(found(methods.Func006, text)), 1)

    def test_override_exempts_by_either_spelling(self):
        for mark in ("@Override", "@java.lang.Override"):
            with self.subTest(mark):
                text = (
                    f"class A {{ {mark} public void m(boolean a) "
                    "{ if (a) { } } }"
                )
                self.assertEqual(found(methods.Func006, text), [])

    def test_a_constructor_is_judged_and_a_compact_constructor_is_not(self):
        text = "class A { A(boolean a) { if (a) { } } }"
        self.assertEqual(len(found(methods.Func006, text)), 1)
        text = "record R(boolean a) { R { if (a) { } } }"
        self.assertEqual(found(methods.Func006, text), [])

    def test_a_method_with_no_body_is_judged_and_passes(self):
        text = "interface A { void m(boolean a); }"
        self.assertEqual(found(methods.Func006, text), [])

    def test_a_use_in_a_lambda_counts(self):
        text = in_method("Runnable r = () -> { if (a) { } };")
        self.assertEqual(len(found(methods.Func006, text)), 1)

    def test_a_test_file_is_not_judged(self):
        text = in_method("if (a) { }")
        self.assertFalse(outcome(methods.Func006, text, "test").applicable)

    def test_the_detail_names_no_value(self):
        text = in_method("if (q9z7) { }", "boolean q9z7")
        detail = outcome(methods.Func006, text).findings[0].detail
        self.assertNotIn("q9z7", detail)
