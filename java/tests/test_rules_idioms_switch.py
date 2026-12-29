# python-kind: test
"""Tests of the rules in rules/idioms_switch.py."""

import unittest

from javacheck.rules import idioms_switch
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


def in_method(statements, parameters="int n, String s"):
    """Give the in method.

    Args:
        statements: The statements.
        parameters: The parameters.

    Returns:
        The result.
    """
    return f"class A {{\nint x;\nint m({parameters}) {{\n{statements}\n}}\n}}"


class TheIdiom001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(idioms_switch.Idiom001, idioms_switch.RULES)

    def test_a_file_with_no_switch_is_not_applicable(self):
        self.assertFalse(
            outcome(idioms_switch.Idiom001, "class A { }").applicable
        )

    def test_an_arrow_switch_passes(self):
        body = in_method(
            "switch (n) { case 1 -> n++; default -> n--; }\nreturn n;"
        )
        self.assertEqual(found(idioms_switch.Idiom001, body), [])

    def test_a_colon_label_is_reported_at_the_switch(self):
        body = in_method("switch (n) { case 1: n++; break; }\nreturn n;")
        self.assertEqual(found(idioms_switch.Idiom001, body), [(7, 1)])

    def test_a_lone_default_colon_is_reported(self):
        body = in_method("switch (n) { default: n++; }\nreturn n;")
        self.assertEqual(len(found(idioms_switch.Idiom001, body)), 1)

    def test_a_switch_expression_is_reported(self):
        body = in_method(
            "return switch (n) { case 1: yield 2; default: yield 3; };"
        )
        self.assertEqual(found(idioms_switch.Idiom001, body), [(7, 8)])


class TheIdiom002Rule(unittest.TestCase):
    rule = idioms_switch.Idiom002

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(self.rule, idioms_switch.RULES)

    def test_an_arrow_switch_of_returns_in_braces_is_reported(self):
        body = in_method(
            "switch (n) { case 1 -> { return 1; } default -> { return 2; } }"
        )
        self.assertEqual(found(self.rule, body), [(7, 1)])

    def test_a_method_with_no_body_is_not_applicable(self):
        body = "interface A { int m(int n); }"
        self.assertFalse(outcome(self.rule, body).findings)

    def test_an_empty_body_passes(self):
        self.assertEqual(found(self.rule, "class A { void m() { } }"), [])

    def test_a_switch_expression_arm_that_yields_passes(self):
        body = in_method("switch (n) { case 1 -> n++; default -> n--; }")
        self.assertEqual(found(self.rule, body), [])

    def test_colon_arms_with_a_trailing_empty_label_pass(self):
        body = in_method("switch (n) { case 1: return 1; case 2: }")
        self.assertEqual(found(self.rule, body), [])

    def test_an_arrow_arm_with_a_value_expression_passes(self):
        body = in_method(
            "switch (n) { case 1 -> n; default -> { return 2; } }"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_a_throw_in_braces_counts_with_the_returns(self):
        body = in_method(
            "switch (n) { case 1 -> { return 1; } default -> { "
            "throw new X(); } }"
        )
        self.assertEqual(len(found(self.rule, body)), 1)


class TheIdiom003Rule(unittest.TestCase):
    rule = idioms_switch.Idiom003

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(self.rule, idioms_switch.RULES)

    def test_arrow_assignments_with_a_default_are_reported(self):
        body = in_method(
            "switch (n) { case 1 -> x = 1; default -> x = 2; }\nreturn x;"
        )
        self.assertEqual(found(self.rule, body), [(7, 1)])

    def test_assignments_in_braces_are_reported(self):
        body = in_method(
            "switch (n) { case 1 -> { x = 1; } default -> { x = "
            "2; } }\nreturn x;"
        )
        self.assertEqual(len(found(self.rule, body)), 1)

    def test_a_longer_field_path_is_a_target_of_its_own(self):
        body = in_method(
            "switch (n) { case 1 -> a.b = 1; default -> a.c = 2; }\nreturn x;"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_an_array_element_is_not_a_target(self):
        body = in_method(
            "switch (n) { case 1 -> v[0] = 1; default -> v[0] = "
            "2; }\nreturn x;"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_an_arm_that_is_a_value_is_not_an_assignment(self):
        body = in_method(
            "switch (n) { case 1 -> 1; default -> x = 2; }\nreturn x;"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_a_switch_expression_is_not_judged(self):
        body = in_method("return switch (n) { case 1 -> 1; default -> 2; };")
        self.assertFalse(outcome(self.rule, body).applicable)


class TheIdiom006Rule(unittest.TestCase):
    rule = idioms_switch.Idiom006
    enum = "enum Color { RED, GREEN }\n"

    def wrap(self, switch, declarations=None):
        text = self.enum if declarations is None else declarations
        return f"{text}class A {{\nint m(Color c) {{\n{switch}\n}}\n}}"

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(self.rule, idioms_switch.RULES)

    def test_a_file_with_no_switch_is_applicable_and_has_no_finding(self):
        self.assertEqual(found(self.rule, "class A { }"), [])

    def test_all_constants_and_a_default_are_reported(self):
        body = self.wrap(
            "return switch (c) { case RED -> 1; case GREEN -> 2; "
            "default -> 3; };"
        )
        self.assertEqual(found(self.rule, body), [(7, 8)])

    def test_a_label_qualified_by_another_type_is_not_a_constant(self):
        body = self.wrap(
            "return switch (c) { case Other.RED -> 1; case "
            "Other.GREEN -> 2; default -> 3; };"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_an_enum_with_no_constant_is_not_covered(self):
        body = self.wrap(
            "return switch (c) { default -> 3; };", "enum Color { }\n"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_a_guarded_label_does_not_name_the_constant(self):
        body = self.wrap(
            "return switch (c) { case RED when n -> 1; case GREEN "
            "-> 2; default -> 3; };"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_a_sealed_type_with_permits_is_judged(self):
        types = (
            "sealed interface S permits P, Q { }\n"
            "record P() implements S { }\nrecord Q() implements S { }\n"
        )
        switch = (
            "return switch (c) { case P p -> 1; case Q q -> 2; "
            "default -> 3; };"
        )
        self.assertEqual(len(found(self.rule, self.wrap(switch, types))), 1)

    def test_a_record_pattern_names_its_type(self):
        types = (
            "sealed interface S permits P { }\nrecord P() implements S { }\n"
        )
        switch = "return switch (c) { case P() -> 1; default -> 3; };"
        self.assertEqual(len(found(self.rule, self.wrap(switch, types))), 1)

    def test_a_sealed_class_with_no_subtype_is_not_covered(self):
        types = "sealed class S { }\n"
        switch = "return switch (c) { default -> 3; };"
        self.assertEqual(found(self.rule, self.wrap(switch, types)), [])

    def test_a_class_with_a_sealed_name_but_no_modifier_is_not_sealed(self):
        types = "class S { }\nclass P extends S { }\n"
        switch = "return switch (c) { case P p -> 1; default -> 3; };"
        self.assertEqual(found(self.rule, self.wrap(switch, types)), [])

    def test_the_subtypes_of_a_sealed_class_are_found_by_extends(self):
        types = "sealed class S { }\nfinal class P extends S { }\n"
        switch = "return switch (c) { case P p -> 1; default -> 3; };"
        self.assertEqual(len(found(self.rule, self.wrap(switch, types))), 1)

    def test_an_interface_extending_the_sealed_type_is_a_subtype(self):
        types = "sealed interface S { }\ninterface P extends S { }\n"
        switch = "return switch (c) { case P p -> 1; default -> 3; };"
        self.assertEqual(len(found(self.rule, self.wrap(switch, types))), 1)

    def test_a_switch_that_names_nothing_is_not_covered(self):
        body = self.wrap("return switch (c) { case 1 -> 1; default -> 3; };")
        self.assertEqual(found(self.rule, body), [])


class TheIdiom007Rule(unittest.TestCase):
    rule = idioms_switch.Idiom007

    def chain(self, tests):
        parts = [f"if ({test}) {{ n = 1; }}" for test in tests]
        return in_method(
            " else ".join(parts) + "\nreturn n;", "Object v, int n, boolean f"
        )

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(self.rule, idioms_switch.RULES)

    def test_three_branches_are_reported_at_the_first_if(self):
        body = self.chain(
            ["v instanceof A", "v instanceof B", "v instanceof C"]
        )
        self.assertEqual(found(self.rule, body), [(7, 1)])

    def test_a_lone_if_is_not_a_chain(self):
        self.assertEqual(found(self.rule, self.chain(["v instanceof A"])), [])

    def test_a_condition_in_brackets_is_looked_through(self):
        body = self.chain(
            ["(v instanceof A)", "(v instanceof B)", "(v instanceof C)"]
        )
        self.assertEqual(len(found(self.rule, body)), 1)

    def test_a_condition_that_is_a_name_does_not_test(self):
        body = self.chain(["f", "f", "f"])
        self.assertEqual(found(self.rule, body), [])

    def test_an_operand_that_is_a_call_is_not_a_simple_name(self):
        body = self.chain(
            ["g() instanceof A", "g() instanceof B", "g() instanceof C"]
        )
        self.assertEqual(found(self.rule, body), [])

    def test_a_file_of_kind_test_is_judged(self):
        body = self.chain(["v instanceof A"])
        self.assertTrue(outcome(self.rule, body, kind="test").applicable)
