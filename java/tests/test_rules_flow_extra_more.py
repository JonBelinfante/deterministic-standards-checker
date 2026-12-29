# python-kind: test
"""The tests of the flow rules FLOW-010 and FLOW-011."""

import unittest

from javacheck.rules import flow_extra
from tests.test_rules_flow_extra import found, in_void, outcome


class TheFlow010Rule(unittest.TestCase):
    rule = flow_extra.Flow010

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow_extra.Flow010, flow_extra.RULES)

    def test_a_file_with_no_condition_is_not_applicable(self):
        self.assertFalse(outcome(self.rule, "class A { }").applicable)

    def test_an_assignment_in_each_kind_of_condition_is_at_its_target(self):
        statements = (
            "if (a = b) { }\n"
            "while (a = b) { }\n"
            "do { } while (a = b);\n"
            "for (; a = b; ) { }\n"
            "n = (a = b) ? 1 : 2;"
        )
        body = in_void(statements, "boolean a, boolean b, int n")
        self.assertEqual(
            found(self.rule, body), [(6, 5), (7, 8), (8, 15), (9, 8), (10, 6)]
        )

    def test_the_condition_of_an_else_if_is_judged(self):
        body = in_void(
            "if (a) { } else if (a = b) { }", "boolean a, boolean b"
        )
        self.assertEqual(found(self.rule, body), [(6, 21)])

    def test_every_compound_assignment_is_one(self):
        statements = (
            "if ((n += 1) > 0) { }\nif ((n >>>= 1) > 0) { }\nif ((n "
            "|= 1) > 0) { }"
        )
        self.assertEqual(
            found(self.rule, in_void(statements)), [(6, 6), (7, 6), (8, 6)]
        )

    def test_an_assignment_under_not_and_the_logical_operators_is_reported(
        self,
    ):
        statements = (
            "if (!(a = b)) { }\nif (a && (a = b)) { }\nif (a || (a = b)) { }"
        )
        body = in_void(statements, "boolean a, boolean b")
        self.assertEqual(found(self.rule, body), [(6, 7), (7, 11), (8, 11)])

    def test_an_assignment_in_an_argument_or_a_conditional_is_reported(self):
        statements = "if (f(a = b)) { }\nif (a ? (a = b) : b) { }"
        body = in_void(statements, "boolean a, boolean b")
        self.assertEqual(found(self.rule, body), [(6, 7), (7, 10)])

    def test_an_assignment_that_a_conditional_repeats_is_reported_once(self):
        body = in_void("if ((a = b) ? a : b) { }", "boolean a, boolean b")
        self.assertEqual(found(self.rule, body), [(6, 6)])

    def test_the_target_forms_start_at_their_first_token(self):
        statements = "if (this.n = 1) { }\nif (v[0] = 1) { }"
        body = in_void(statements, "int[] v")
        self.assertEqual(found(self.rule, body), [(6, 5), (7, 5)])

    def test_two_assignments_are_two_findings(self):
        body = in_void("if ((a = b) && (b = a)) { }", "boolean a, boolean b")
        self.assertEqual(found(self.rule, body), [(6, 6), (6, 17)])

    def test_the_inner_assignment_of_a_nested_one_is_reported_in_an_if(self):
        body = in_void(
            "if ((a = (b = c)) != null) { }", "String a, String b, String c"
        )
        self.assertEqual(found(self.rule, body), [(6, 6), (6, 11)])

    def test_the_inner_assignment_of_a_nested_one_is_reported_in_a_while(self):
        body = in_void(
            "while ((a = (b = c)) != null) { }", "String a, String b, String c"
        )
        self.assertEqual(found(self.rule, body), [(6, 9), (6, 14)])

    def test_increment_and_decrement_are_not_assignments(self):
        statements = (
            "if (n++ < 3) { }\nwhile (--n > 0) { }\ndo { } while (n-- != 0);"
        )
        self.assertEqual(found(self.rule, in_void(statements)), [])

    def test_an_assignment_in_a_lambda_or_a_class_body_is_not_in_the_condition(
        self,
    ):
        statements = (
            "if (any(x -> (n = 1) > 0)) { }\n"
            "if (any(x -> { n = 1; return true; })) { }\n"
            "if (any(new Object() { int f() { return n = 1; } })) { }"
        )
        self.assertEqual(found(self.rule, in_void(statements)), [])


class TheFlow010RuleSecond(unittest.TestCase):
    rule = flow_extra.Flow010

    def test_an_assignment_in_the_argument_of_an_anonymous_class_is_reported(
        self,
    ):
        body = in_void("if (any(new Object(n = 1) { })) { }")
        self.assertEqual(found(self.rule, body), [(6, 20)])

    def test_the_if_inside_a_lambda_in_a_condition_is_judged_on_its_own(self):
        body = in_void(
            "if (any(x -> { if (a = b) { } return true; })) { }",
            "boolean a, boolean b",
        )
        self.assertEqual(found(self.rule, body), [(6, 20)])

    def test_assignments_that_are_not_in_a_condition_pass(self):
        statements = (
            "for (n = 0; n < 3; n = n + 1) { n = 2; }\n"
            "n = a ? (n = 1) : 2;\n"
            "if (a) { n = 2; }"
        )
        body = in_void(statements, "int n, boolean a")
        self.assertEqual(found(self.rule, body), [])

    def test_the_read_idiom_of_a_while_passes_with_every_comparison(self):
        statements = "\n".join(
            f"while ((n = size()) {op} 3) {{ }}"
            for op in ("==", "!=", "<", "<=", ">", ">=")
        )
        self.assertEqual(found(self.rule, in_void(statements)), [])

    def test_the_read_idiom_on_the_right_or_in_more_brackets_passes(self):
        statements = (
            "while (null != (s = next())) { }\n"
            "while (((n = size())) > 0) { }\n"
            "while ((((s = next()))) != null) { }\n"
            "while (((n = size()) > 0)) { }"
        )
        self.assertEqual(found(self.rule, in_void(statements)), [])

    def test_the_read_idiom_of_a_do_while_passes(self):
        body = in_void("do { } while ((s = next()) != null);")
        self.assertEqual(found(self.rule, body), [])

    def test_a_minus_literal_beside_the_idiom_passes(self):
        statements = (
            "while ((n = size()) != -1) { }\nwhile (-1 != (n = size())) { }"
        )
        self.assertEqual(found(self.rule, in_void(statements)), [])

    def test_comparisons_joined_by_and_pass(self):
        statements = (
            "while ((s = next()) != null && (n = size()) > 0 && n < 5) { }"
        )
        self.assertEqual(found(self.rule, in_void(statements)), [])

    def test_the_read_idiom_in_an_if_a_conditional_or_a_for_is_reported(self):
        statements = (
            "if ((n = size()) > 0) { }\n"
            "n = ((n = size()) > 0) ? 1 : 2;\n"
            "for (; (s = next()) != null; ) { }"
        )
        self.assertEqual(
            found(self.rule, in_void(statements)), [(6, 6), (7, 7), (8, 9)]
        )

    def test_an_assignment_in_its_own_brackets_that_is_no_operand_is_reported(
        self,
    ):
        body = in_void("while ((a = b)) { }", "boolean a, boolean b")
        self.assertEqual(found(self.rule, body), [(6, 9)])

    def test_or_and_a_plain_operand_are_not_the_idiom(self):
        statements = (
            "while ((s = next()) != null || n > 0) { }\n"
            "while ((s = next()) != null && n > 0 && a) { }\n"
            "while (!((s = next()) != null)) { }"
        )
        body = in_void(statements, "int n, String s, boolean a")
        self.assertEqual(found(self.rule, body), [(6, 9), (7, 9), (8, 11)])

    def test_every_kind_of_file_is_judged(self):
        body = in_void("if (a = b) { }", "boolean a, boolean b")
        for kind in ("application", "test", "library"):
            with self.subTest(kind=kind):
                self.assertEqual(found(self.rule, body, kind=kind), [(6, 5)])

    def test_a_file_that_does_not_parse_is_not_judged(self):
        body = in_void("if (a = b) { }", "boolean a, boolean b") + " int ="
        self.assertFalse(outcome(self.rule, body).applicable)


class _TheFlow011RuleSetup(unittest.TestCase):
    """The helpers shared by the tests of TheFlow011Rule."""

    rule = flow_extra.Flow011

    def comparison(
        self, expression, parameters="Integer a, Integer b", header=""
    ):
        body = (
            "class A "
            f"{{\nboolean m({parameters}) {{\nreturn {expression};\n}}\n}}"
        )
        return found(self.rule, body, header=header + "package com.example;\n")


class TheFlow011Rule(_TheFlow011RuleSetup):
    """The first part of the tests of TheFlow011Rule."""

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow_extra.Flow011, flow_extra.RULES)

    def test_a_file_with_no_equality_is_not_applicable(self):
        self.assertFalse(outcome(self.rule, "class A { }").applicable)

    def test_two_boxed_names_are_at_the_first_token(self):
        self.assertEqual(self.comparison("a == b"), [(6, 8)])
        self.assertEqual(self.comparison("a != b"), [(6, 8)])

    def test_each_boxed_type_counts(self):
        for kind in (
            "Integer",
            "Long",
            "Short",
            "Byte",
            "Character",
            "Boolean",
            "Float",
            "Double",
        ):
            with self.subTest(kind=kind):
                self.assertEqual(
                    self.comparison("a == b", f"{kind} a, {kind} b"), [(6, 8)]
                )

    def test_the_qualified_jdk_name_counts(self):
        self.assertEqual(
            self.comparison(
                "a == b", "java.lang.Integer a, java.lang.Integer b"
            ),
            [(6, 8)],
        )

    def test_a_qualified_name_of_another_package_does_not_count(self):
        self.assertEqual(
            self.comparison(
                "a == b", "com.other.Integer a, com.other.Integer b"
            ),
            [],
        )

    def test_this_name_is_a_simple_name(self):
        body = (
            "class A {\nInteger p;\nboolean m(Integer q) {\nreturn "
            "this.p == q;\n}\n}"
        )
        self.assertEqual(found(self.rule, body), [(7, 8)])

    def test_another_qualified_operand_is_not_judged(self):
        body = (
            "class A {\nInteger p;\nboolean m(A o) {\nreturn o.p == p "
            "|| this.p.x == p;\n}\n}"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_the_position_follows_other_operands_and_brackets(self):
        self.assertEqual(
            self.comparison(
                "ready && a == b", "boolean ready, Integer a, Integer b"
            ),
            [(6, 17)],
        )
        self.assertEqual(self.comparison("!(a == b)"), [(6, 10)])
        self.assertEqual(self.comparison("(a) == (b)"), [])
        self.assertEqual(self.comparison("(a) == b"), [])
        self.assertEqual(self.comparison("a == (b)"), [])

    def test_two_comparisons_are_two_findings(self):
        self.assertEqual(
            self.comparison("a == b || b != a"), [(6, 8), (6, 18)]
        )

    def test_a_chain_of_three_gives_one_finding_at_the_first_name(self):
        self.assertEqual(
            self.comparison("a == b == c", "Boolean a, Boolean b, Boolean c"),
            [(6, 8)],
        )


class TheFlow011RuleSecond(_TheFlow011RuleSetup):
    """The second part of the tests of TheFlow011Rule."""

    def test_a_name_with_any_other_declaration_is_not_judged(self):
        body = (
            "class A {\nboolean m(Integer a, Integer b) { return a == b; }\n"
            "int n(int a, int b) { return a + b; }\n}"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_a_name_declared_twice_with_boxed_types_is_judged(self):
        body = (
            "class A {\nboolean m(Integer a, Integer b) { return a == b; }\n"
            "boolean n(Long a, Long b) { return a != b; }\n}"
        )
        self.assertEqual(found(self.rule, body), [(5, 42), (6, 36)])

    def test_a_name_that_is_not_declared_is_not_judged(self):
        self.assertEqual(self.comparison("a == b", ""), [])

    def test_a_name_with_no_written_type_is_not_judged(self):
        body = "class A {\nObject f = (a, b) -> a == b;\n}"
        self.assertEqual(found(self.rule, body), [])

    def test_arrays_calls_literals_null_and_primitives_are_not_judged(self):
        self.assertEqual(
            self.comparison("a == b", "Integer[] a, Integer[] b"), []
        )
        self.assertEqual(
            self.comparison("a == b", "Integer... a, Integer b"), []
        )
        self.assertEqual(self.comparison("a == b()"), [])
        self.assertEqual(self.comparison("a == 1000"), [])
        self.assertEqual(self.comparison("a == null"), [])
        self.assertEqual(self.comparison("a == b", "int a, Integer b"), [])

    def test_other_types_and_other_operators_are_not_judged(self):
        self.assertEqual(self.comparison("a == b", "String a, String b"), [])
        self.assertEqual(
            self.comparison(
                "a == b",
                "java.util.List<Integer> a, java.util.List<Integer> b",
            ),
            [],
        )
        self.assertEqual(self.comparison("a < b"), [])
        self.assertEqual(self.comparison("a >= b"), [])

    def test_a_type_variable_named_integer_is_not_the_jdk_type(self):
        body = (
            "class A<Integer> {\nboolean m(Integer a, Integer b) { "
            "return a == b; }\n}"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_a_declared_or_imported_integer_is_not_the_jdk_type(self):
        declared = (
            "class A {\nstatic class Integer { }\nboolean m(Integer "
            "a, Integer b) { return a == b; }\n}"
        )
        self.assertEqual(found(self.rule, declared), [])
        imported = (
            "import com.other.Integer;\nclass A {\nboolean m(Integer "
            "a, Integer b) { return a == b; }\n}"
        )
        self.assertEqual(found(self.rule, imported), [])

    def test_a_catch_parameter_with_a_union_type_is_not_boxed(self):
        body = (
            "class A {\nboolean m(Integer a) { try { } catch (E | F "
            "a) { } return a == a; }\n}"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_every_kind_of_file_is_judged(self):
        for kind in ("application", "test", "library"):
            with self.subTest(kind=kind):
                body = (
                    "class A {\nboolean m(Integer a, Integer b) { "
                    "return a == b; }\n}"
                )
                self.assertEqual(found(self.rule, body, kind=kind), [(5, 42)])

    def test_a_file_that_does_not_parse_is_not_judged(self):
        body = (
            "class A {\nboolean m(Integer a, Integer b) { return a == "
            "b; }\n} int ="
        )
        self.assertFalse(outcome(self.rule, body).applicable)
