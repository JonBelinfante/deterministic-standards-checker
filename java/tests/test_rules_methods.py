# python-kind: test
"""Tests of the rules in rules/methods.py."""

import unittest

from javacheck.rules import methods
from javacheck.sources import Source
from javacheck.syntax import parse


def outcome(rule, body, kind="library"):
    data = f"// java-kind: {kind}\n\npackage com.example;\n{body}\n".encode()
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


def found(rule, body, **kwargs):
    return [(f.line, f.column) for f in outcome(rule, body, **kwargs).findings]


def branches(count):
    return "".join("if (a) { a = !a; }\n" for _ in range(count))


def method(count, name="m"):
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
        body = "class A {\n@Deprecated\npublic void m() {\n" + "\n" * 38 + "}\n}"
        self.assertEqual(found(methods.Func002, body), [(6, 13)])
        short = "class A {\n@Deprecated\npublic void m() {\n" + "\n" * 37 + "}\n}"
        self.assertEqual(found(methods.Func002, short), [])

    def test_a_method_without_a_body_is_one_line(self):
        body = "interface A { void m(); }"
        self.assertEqual(found(methods.Func002, body), [])

    def test_the_detail_names_no_value(self):
        detail = outcome(methods.Func002, method(39, "q9z7")).findings[0].detail
        self.assertNotIn("q9z7", detail)


def parameters(count):
    return ", ".join(f"int p{n}" for n in range(count))


class TheFunc003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(methods.Func003, methods.RULES)

    def test_an_initialiser_alone_is_not_applicable(self):
        self.assertFalse(outcome(methods.Func003, "class A { { } }").applicable)

    def test_five_pass_and_six_fail(self):
        five = f"class A {{ void m({parameters(5)}) {{ }} }}"
        six = f"class A {{ void m({parameters(6)}) {{ }} }}"
        self.assertEqual(found(methods.Func003, five), [])
        self.assertEqual(found(methods.Func003, six), [(4, 16)])

    def test_a_canonical_constructor_is_exempt(self):
        body = (
            f"record R({parameters(6)}) {{ R({parameters(6)}) {{ }} }}"
        )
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
