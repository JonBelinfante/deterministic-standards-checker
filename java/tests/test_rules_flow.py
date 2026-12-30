# python-kind: test
"""Tests of the rules in rules/flow.py."""

import unittest

from javacheck.rules import flow
from javacheck.sources import Source
from javacheck.syntax import parse, tree_exprs


def outcome(rule, body, kind="library"):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The outcome of the rule.
    """
    data = f"// java-kind: {kind}\n\npackage com.example;\n{body}\n".encode()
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


def in_method(statements, parameters="boolean a, int n, String s"):
    """Wrap code as the body of a method of a class.

    Args:
        statements: The statements to place in the body.
        parameters: The parameters of the method, as text.

    Returns:
        The source of the class.
    """
    return f"class A {{\nboolean m({parameters}) {{\n{statements}\n}}\n}}"


def in_void(statements, parameters="boolean a, int n, String s"):
    """Wrap statements as the body of a void method of a class.

    Args:
        statements: The statements to place in the body.
        parameters: The parameters of the method, as text.

    Returns:
        The source of the class.
    """
    return f"class A {{\nvoid m({parameters}) {{\n{statements}\n}}\n}}"


class TheBracketHelper(unittest.TestCase):
    def test_brackets_are_looked_through(self):
        literal = tree_exprs.Literal(3, 3, "true")
        wrapped = tree_exprs.Parenthesized(
            0, 5, tree_exprs.Parenthesized(1, 4, literal)
        )
        self.assertIs(flow._inner(wrapped), literal)


class TheFlow001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow.Flow001, flow.RULES)

    def test_a_file_with_no_branch_is_not_applicable(self):
        self.assertFalse(outcome(flow.Flow001, "class A { }").applicable)

    def test_braced_bodies_pass(self):
        body = in_void("if (a) { n = 1; } else { n = 2; }\nwhile (a) { n++; }")
        self.assertEqual(found(flow.Flow001, body), [])

    def test_a_body_with_no_braces_is_reported_at_its_first_token(self):
        self.assertEqual(
            found(flow.Flow001, in_void("if (a) n = 1;")), [(6, 8)]
        )

    def test_the_else_of_an_else_if_chain_is_judged(self):
        body = in_void(
            "if (a) { n = 1; } else if (n > 1) { n = 2; } else n = 3;"
        )
        self.assertEqual(found(flow.Flow001, body), [(6, 51)])

    def test_a_body_that_starts_with_a_bracket_is_at_the_bracket(self):
        body = in_void("while (a) (s).length();")
        self.assertEqual(found(flow.Flow001, body), [(6, 11)])

    def test_each_loop_kind_is_judged(self):
        loops = (
            "for (;;) n++;\nfor (String t : s) n++;\nwhile (a) "
            "n++;\ndo n++; while (a);"
        )
        self.assertEqual(
            found(
                flow.Flow001, in_void(loops, "boolean a, int n, String[] s")
            ),
            [(6, 10), (7, 20), (8, 11), (9, 4)],
        )

    def test_the_detail_names_no_value(self):
        detail = (
            outcome(flow.Flow001, in_void("if (a) q9z7();")).findings[0].detail
        )
        self.assertNotIn("q9z7", detail)


class TheFlow002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow.Flow002, flow.RULES)

    def test_a_file_with_no_conditional_is_not_applicable(self):
        self.assertFalse(outcome(flow.Flow002, "class A { }").applicable)

    def test_a_lone_conditional_passes(self):
        body = in_method("return a ? true : false;")
        self.assertEqual(found(flow.Flow002, body), [])

    def test_a_conditional_in_the_false_operand_is_reported(self):
        body = in_method("return a ? true : a ? false : true;")
        self.assertEqual(found(flow.Flow002, body), [(6, 8)])

    def test_a_bracketed_condition_is_reported_at_the_bracket(self):
        body = in_method("return (a ? a : a) ? true : false;")
        self.assertEqual(found(flow.Flow002, body), [(6, 8)])

    def test_bracketed_first_operand_that_is_no_conditional_keeps_its_bracket(
        self,
    ):
        body = in_method("return (a || a) ? (a ? true : false) : false;")
        self.assertEqual(found(flow.Flow002, body), [(6, 8)])

    def test_a_bracket_before_the_expression_in_a_call_is_not_counted_twice(
        self,
    ):
        body = in_method(
            "return java.util.Objects.equals(a, (a) ? (a ? s : s) : s);"
        )
        self.assertEqual(found(flow.Flow002, body), [(6, 36)])


class TheFlow003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow.Flow003, flow.RULES)

    def test_a_file_with_no_block_is_not_applicable(self):
        self.assertFalse(outcome(flow.Flow003, "interface A { }").applicable)

    def test_an_if_then_return_false_is_reported_at_the_if(self):
        body = in_method("if (a) { return true; }\nreturn false;")
        self.assertEqual(found(flow.Flow003, body), [(6, 1)])

    def test_an_if_with_an_else_that_has_two_statements_passes(self):
        body = in_method("if (a) { return true; } else { n++; return false; }")
        self.assertEqual(found(flow.Flow003, body), [])

    def test_an_if_with_an_else_if_is_not_the_pattern(self):
        body = in_method(
            "if (a) { return true; } else if (n > 1) { return "
            "false; }\nreturn false;"
        )
        self.assertEqual(found(flow.Flow003, body), [])

    def test_a_return_of_another_value_passes(self):
        body = in_method("if (a) { return true; }\nreturn a;")
        self.assertEqual(found(flow.Flow003, body), [])

    def test_a_return_with_no_value_passes(self):
        body = in_void("if (a) { return; }\nreturn;")
        self.assertEqual(found(flow.Flow003, body), [])

    def test_an_if_that_ends_the_block_passes(self):
        self.assertEqual(
            found(flow.Flow003, in_method("if (a) { return true; }")), []
        )

    def test_a_block_in_a_block_is_not_a_return(self):
        body = in_method("if (a) { return true; }\n{ return false; }")
        self.assertEqual(found(flow.Flow003, body), [])

    def test_a_colon_case_is_judged(self):
        body = in_method(
            "switch (n) {\ncase 1:\nif (a) return true;\nreturn "
            "false;\ndefault:\nreturn a;\n}\nreturn a;"
        )
        self.assertEqual(found(flow.Flow003, body), [(8, 1)])

    def test_an_arrow_case_is_not_a_sequence(self):
        body = in_void(
            "switch (n) {\ncase 1 -> { if (a) { return; } }\ndefault -> { }\n}"
        )
        self.assertEqual(found(flow.Flow003, body), [])


class TheFlow004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow.Flow004, flow.RULES)

    def test_a_file_with_no_comparison_is_not_applicable(self):
        self.assertFalse(outcome(flow.Flow004, "class A { }").applicable)

    def test_a_comparison_with_true_is_reported_at_its_first_token(self):
        body = in_method("return a == true;")
        self.assertEqual(found(flow.Flow004, body), [(6, 8)])

    def test_a_bracketed_operand_puts_the_finding_at_the_bracket(self):
        body = in_method("return (a) != false;")
        self.assertEqual(found(flow.Flow004, body), [(6, 8)])

    def test_a_bracketed_literal_still_counts(self):
        body = in_method("return a == (true);")
        self.assertEqual(found(flow.Flow004, body), [(6, 8)])

    def test_a_number_comparison_passes(self):
        self.assertEqual(found(flow.Flow004, in_method("return n == 1;")), [])

    def test_two_comparisons_in_one_chain_are_two_findings(self):
        body = in_method("return a == true == false;")
        self.assertEqual(len(found(flow.Flow004, body)), 2)


class TheFlow005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow.Flow005, flow.RULES)

    def test_a_file_with_no_comparison_is_not_applicable(self):
        self.assertFalse(outcome(flow.Flow005, "class A { }").applicable)

    def test_a_string_literal_is_reported_at_the_quote(self):
        body = in_method('return s == "x";')
        self.assertEqual(found(flow.Flow005, body), [(6, 13)])

    def test_a_bracketed_literal_is_reported_at_the_literal(self):
        body = in_method('return s == ("x");')
        self.assertEqual(found(flow.Flow005, body), [(6, 14)])

    def test_a_text_block_is_reported(self):
        body = in_method('return s == """\n  x\n  """;')
        self.assertEqual(found(flow.Flow005, body), [(6, 13)])

    def test_a_chain_of_three_counts_each_literal_once(self):
        body = in_method('return "a" == s == "b";')
        self.assertEqual(found(flow.Flow005, body), [(6, 8), (6, 20)])

    def test_a_char_and_a_number_pass(self):
        body = in_method("return n == 'x' || n == 1 || s == null;")
        self.assertEqual(found(flow.Flow005, body), [])


class TheFlow006Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow.Flow006, flow.RULES)

    def test_a_file_with_no_method_is_not_applicable(self):
        self.assertFalse(
            outcome(flow.Flow006, "class A { int x; }").applicable
        )

    def test_a_final_return_is_reported_at_the_keyword(self):
        self.assertEqual(
            found(flow.Flow006, in_void("n++;\nreturn;")), [(7, 1)]
        )

    def test_an_abstract_method_has_no_body_to_judge(self):
        body = "abstract class A { abstract void m(); }"
        self.assertEqual(found(flow.Flow006, body), [])

    def test_an_interface_method_has_no_body_to_judge(self):
        self.assertEqual(found(flow.Flow006, "interface A { void m(); }"), [])

    def test_an_empty_body_passes(self):
        self.assertEqual(found(flow.Flow006, in_void("")), [])

    def test_a_method_with_a_result_type_is_not_void(self):
        body = in_method("return;")
        self.assertEqual(found(flow.Flow006, body), [])

    def test_a_method_with_a_class_result_type_is_not_void(self):
        body = "class A { String m() { return; } }"
        self.assertEqual(found(flow.Flow006, body), [])

    def test_a_compact_constructor_is_judged(self):
        body = "record R(int x) {\nR {\nreturn;\n}\n}"
        self.assertEqual(found(flow.Flow006, body), [(6, 1)])


def chain(tests):
    """Write a method with one if-else-if chain over the given tests.

    Args:
        tests: The condition of each branch, as text.

    Returns:
        The source of a class with the chain in a method.
    """
    parts = [f"if ({test}) {{ n++; }}" for test in tests]
    return in_void(" else ".join(parts))


class TheFlow007Rule(unittest.TestCase):

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow.Flow007, flow.RULES)

    def test_a_file_with_no_if_is_not_applicable(self):
        self.assertFalse(outcome(flow.Flow007, "class A { }").applicable)

    def test_four_branches_on_a_name_are_reported_at_the_first_if(self):
        body = chain(f"n == {index}" for index in range(4))
        self.assertEqual(found(flow.Flow007, body), [(6, 1)])

    def test_three_branches_pass(self):
        body = chain(f"n == {index}" for index in range(3))
        self.assertEqual(found(flow.Flow007, body), [])

    def test_bracketed_operands_count(self):
        body = chain(f"((n) == ({index}))" for index in range(4))
        self.assertEqual(found(flow.Flow007, body), [(6, 1)])

    def test_a_minus_sign_before_an_integer_counts(self):
        body = chain(["n == -1", "-2 == n", "n == 3", "n == 4"])
        self.assertEqual(found(flow.Flow007, body), [(6, 1)])

    def test_a_plus_sign_or_a_minus_before_a_name_does_not_count(self):
        for test in ("n == +1", "n == -n", "n == -'a'"):
            body = chain([test, "n == 2", "n == 3", "n == 4"])
            self.assertEqual(found(flow.Flow007, body), [], test)

    def test_two_operators_in_one_test_are_not_the_pattern(self):
        body = chain(["n == 1 == a", "n == 2", "n == 3", "n == 4"])
        self.assertEqual(found(flow.Flow007, body), [])


class TheFlow007RuleSecond(unittest.TestCase):

    def test_not_equal_is_not_counted(self):
        body = chain(["n != 1", "n == 2", "n == 3", "n == 4"])
        self.assertEqual(found(flow.Flow007, body), [])

    def test_a_test_that_is_no_comparison_clears_the_chain(self):
        body = chain(["a", "n == 2", "n == 3", "n == 4"])
        self.assertEqual(found(flow.Flow007, body), [])

    def test_equals_with_a_type_argument_or_two_arguments_is_not_counted(self):
        for call in ('s.<String>equals("b")', 's.equals("b", "c")'):
            body = chain(
                ['s.equals("a")', call, 's.equals("c")', 's.equals("d")']
            )
            self.assertEqual(found(flow.Flow007, body), [], call)

    def test_another_method_name_is_not_counted(self):
        body = chain(
            [
                's.equals("a")',
                's.contains("b")',
                's.equals("c")',
                's.equals("d")',
            ]
        )
        self.assertEqual(found(flow.Flow007, body), [])

    def test_equals_with_a_name_and_a_name_is_not_counted(self):
        body = chain(
            ['s.equals("a")', "s.equals(s)", 's.equals("c")', 's.equals("d")']
        )
        self.assertEqual(found(flow.Flow007, body), [])

    def test_equals_chained_twice_is_not_counted(self):
        body = chain(
            [
                's.equals("a")',
                's.trim().equals("b")',
                's.equals("c")',
                's.equals("d")',
            ]
        )
        self.assertEqual(found(flow.Flow007, body), [])

    def test_a_text_block_is_not_a_string_literal_here(self):
        body = chain(
            [
                's.equals("a")',
                's.equals("""\n x\n """)',
                's.equals("c")',
                's.equals("d")',
            ]
        )
        self.assertEqual(found(flow.Flow007, body), [])

    def test_a_string_test_and_a_number_test_of_two_names_are_not_one_pattern(
        self,
    ):
        body = chain(
            ['s.equals("a")', "n == 2", 's.equals("c")', 's.equals("d")']
        )
        self.assertEqual(found(flow.Flow007, body), [])
