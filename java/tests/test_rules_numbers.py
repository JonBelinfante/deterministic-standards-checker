# python-kind: test
"""Tests of the rules in rules/magic_numbers.py."""

import unittest

from javacheck.rules import magic_numbers
from javacheck.sources import Source
from javacheck.syntax import parse


def outcome(body, kind="library"):
    """Run a rule on a file made of a header and a body.

    Args:
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The outcome of the rule.
    """
    data = f"// java-kind: {kind}\n\npackage com.example;\n{body}\n".encode()
    source = Source("A.java", data, parse.parse(data))
    return magic_numbers.Num001().check(source)


def found(body, **kwargs):
    """Run a rule and list where it reports.

    Args:
        body: The Java source after the header.
        **kwargs: The other options of `run`.

    Returns:
        The line and column of each finding.
    """
    return [
        (finding.line, finding.column)
        for finding in outcome(body, **kwargs).findings
    ]


def in_method(statement, parameters="int n"):
    """Wrap code as the body of a method of a class.

    Args:
        statement: The statement to place in the method.
        parameters: The parameters of the method, as text.

    Returns:
        The source of the class.
    """
    return f"class A {{ void m({parameters}) {{\n{statement}\n}} }}"


class TheNum001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(magic_numbers.Num001, magic_numbers.RULES)

    def test_a_file_with_no_number_is_not_applicable(self):
        text = "class A { String s = \"7\"; char c = 'x'; }"
        self.assertFalse(outcome(text).applicable)

    def test_the_plain_values_pass_and_others_fail(self):
        for value, expected in (
            ("-1", 0),
            ("0", 0),
            ("1", 0),
            ("2", 0),
            ("3", 1),
            ("-2", 1),
            ("2L", 0),
            ("3L", 1),
            ("0.0", 0),
            ("2.0", 0),
            ("1.5", 1),
            ("-1.0", 0),
            ("-2.0", 1),
            ("00", 0),
            ("07", 1),
            ("1e0", 0),
            ("2e0f", 0),
            ("1e30", 1),
            ("0x7", 0),
            ("0b11L", 0),
        ):
            with self.subTest(value):
                text = in_method(f"n = {value};")
                self.assertEqual(len(found(text)), expected)

    def test_a_negative_literal_is_reported_at_the_minus(self):
        self.assertEqual(found(in_method("n = -7;")), [(5, 5)])
        self.assertEqual(found(in_method("n = n - 7;")), [(5, 9)])

    def test_static_fields(self):
        self.assertEqual(found("class A { static final int X = 7; }"), [])
        self.assertEqual(found("class A { final static int X = f(7); }"), [])
        self.assertEqual(len(found("class A { static int X = 7; }")), 1)

    def test_instance_fields_and_interface_fields_pass(self):
        self.assertEqual(found("class A { int x = 7; final int y = 8; }"), [])
        self.assertEqual(found("interface A { int X = 7; }"), [])

    def test_a_field_of_an_anonymous_class_is_judged_as_a_field(self):
        text = in_method("Object o = new Object() { int x = 7; };")
        self.assertEqual(found(text), [])
        text = in_method("Object o = new Object() { static int x = 7; };")
        self.assertEqual(len(found(text)), 1)

    def test_locals(self):
        self.assertEqual(found(in_method("final int x = 7;")), [])
        self.assertEqual(len(found(in_method("int x = 7;"))), 1)


class TheNum001RuleSecond(unittest.TestCase):
    def test_the_innermost_declaration_decides(self):
        text = "class A { static final Runnable R = () -> { int x = 7; }; }"
        self.assertEqual(len(found(text)), 1)
        text = "class A { static final Object O = f(v -> v + 7); }"
        self.assertEqual(found(text), [])
        text = (
            "class A { static final Object O = new Object() "
            "{ int m() { return 7; } }; }"
        )
        self.assertEqual(len(found(text)), 1)

    def test_enum_arguments(self):
        self.assertEqual(found("enum E { A(7), B(-7), C; E(int v) { } }"), [])
        self.assertEqual(len(found("enum E { A(f(7)) }")), 1)
        text = "enum E { A { int m() { return 7; } } }"
        self.assertEqual(len(found(text)), 1)

    def test_annotations(self):
        text = "@A(7) class B { @C({7, 8}) void m(@D(9) int p) { } }"
        self.assertEqual(found(text), [])
        self.assertEqual(found("@A(x = @B(7)) class C { }"), [])
        text = "@interface A { int v() default 10; }"
        self.assertEqual(len(found(text)), 1)

    def test_subscripts_labels_and_dimensions(self):
        self.assertEqual(found(in_method("n = a[7];", "int[] a")), [])
        self.assertEqual(len(found(in_method("n = a[n + 7];", "int[] a"))), 1)
        self.assertEqual(len(found(in_method("byte[] b = new byte[13];"))), 1)
        label = "switch (n) { case 5, 6: break; default: break; }"
        self.assertEqual(found(in_method(label)), [])
        label = "switch (n) { case 5 + 1: break; default: break; }"
        self.assertEqual(len(found(in_method(label))), 1)
        label = "switch (n) { case 4 -> n = 1; default -> n = 9; }"
        self.assertEqual(len(found(in_method(label))), 1)

    def test_bit_operators_and_assignments(self):
        for operator in ("&", "|", "^", "<<", ">>", ">>>"):
            with self.subTest(operator):
                text = in_method(f"n = 7 {operator} n; n = n {operator} 7;")
                self.assertEqual(found(text), [])
        for operator in ("&=", "|=", "^=", "<<=", ">>=", ">>>="):
            with self.subTest(operator):
                self.assertEqual(found(in_method(f"n {operator} 7;")), [])
        for operator in ("+=", "-=", "*=", "="):
            with self.subTest(operator):
                text = in_method(f"n {operator} 7;")
                self.assertEqual(len(found(text)), 1)
        self.assertEqual(len(found(in_method("n = (n + 7) & n;"))), 1)
        self.assertEqual(found(in_method("n = (7) & n;")), [])

    def test_two_literals_give_two_findings(self):
        self.assertEqual(len(found(in_method("n = 7 * 8;"))), 2)

    def test_an_application_is_judged_and_a_test_is_not(self):
        text = in_method("n = 7;")
        self.assertEqual(len(found(text, kind="application")), 1)
        self.assertFalse(outcome(text, kind="test").applicable)

    def test_the_detail_names_no_value(self):
        detail = outcome(in_method("n = 7391;")).findings[0].detail
        self.assertNotIn("7391", detail)
