# python-kind: test
"""Tests of the rules in rules/flow_extra.py."""

import unittest

from javacheck.rules import flow_extra
from javacheck.sources import Source
from javacheck.syntax import parse, tree_exprs


def outcome(rule, body, kind="library", header="package com.example;\n"):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.
        header: The package line before the body.

    Returns:
        The outcome of the rule.
    """
    data = f"// java-kind: {kind}\n\n{header}{body}\n".encode()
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


def brackets(node):
    """Count the brackets that wrap a node.

    Args:
        node: The node to look at.

    Returns:
        The number of brackets.
    """
    return tree_exprs.Parenthesized(0, 0, tree_exprs.Parenthesized(0, 0, node))


def in_void(statements, parameters="int n, String s"):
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
        literal = tree_exprs.Literal(0, 0, "true")
        self.assertIs(flow_extra._inner(brackets(literal)), literal)

    def test_a_simple_name_is_read_through_brackets(self):
        name = tree_exprs.NameExpression(0, 0, 0)
        self.assertEqual(flow_extra._simple_name(brackets(name), str), "0")

    def test_a_comparison_is_read_through_brackets(self):
        operand = tree_exprs.NameExpression(0, 0, 0)
        chain = tree_exprs.EqualityChain(0, 0, (operand, operand), (0,))
        assignment = tree_exprs.Assignment(0, 0, operand, 0, operand)
        compared = tree_exprs.EqualityChain(0, 0, (assignment, operand), (0,))
        self.assertEqual(flow_extra._comparisons(brackets(chain)), [chain])
        self.assertEqual(
            flow_extra._read_idiom(brackets(compared)), [assignment]
        )


class TheFlow008Rule(unittest.TestCase):
    rule = flow_extra.Flow008

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow_extra.Flow008, flow_extra.RULES)

    def test_a_file_with_no_stray_semicolon_passes_and_is_judged(self):
        result = outcome(self.rule, "class A { int x; void m() { x = 1; } }")
        self.assertTrue(result.applicable)
        self.assertEqual(result.findings, ())

    def test_an_empty_statement_after_a_statement_is_at_the_second_semicolon(
        self,
    ):
        self.assertEqual(found(self.rule, in_void("n = 1;;")), [(6, 7)])

    def test_each_stray_semicolon_of_a_run_is_one_finding(self):
        self.assertEqual(
            found(self.rule, in_void("n = 1;;;")), [(6, 7), (6, 8)]
        )

    def test_a_semicolon_after_a_label_is_reported(self):
        self.assertEqual(found(self.rule, in_void("done: ;")), [(6, 7)])

    def test_a_semicolon_in_a_colon_case_is_reported(self):
        body = in_void("switch (n) { case 1: ; break; default: break; }")
        self.assertEqual(len(found(self.rule, body)), 1)

    def test_a_semicolon_in_a_lambda_block_is_reported(self):
        body = "class A { Runnable r = () -> { ; }; }"
        self.assertEqual(found(self.rule, body), [(4, 32)])

    def test_a_semicolon_after_a_block_statement_is_reported(self):
        self.assertEqual(found(self.rule, in_void("{ n = 1; };")), [(6, 11)])

    def test_the_body_of_a_loop_or_a_branch_is_not_judged(self):
        statements = (
            "if (n > 0) ; else ;\nwhile (n > 0) ;\nfor (;;) ;\ndo ; "
            "while (n > 0);"
        )
        self.assertEqual(found(self.rule, in_void(statements)), [])

    def test_a_semicolon_between_the_members_of_a_class_is_reported(self):
        body = "class A {\nvoid run() { };\nint x;;\nvoid walk() { }\n}"
        self.assertEqual(found(self.rule, body), [(5, 15), (6, 7)])

    def test_a_semicolon_after_a_comment_between_members_is_reported(self):
        body = "class A {\nint x; /* c */ ;\nint y;\n}"
        self.assertEqual(found(self.rule, body), [(5, 16)])

    def test_a_semicolon_at_the_start_of_a_class_body_is_reported(self):
        self.assertEqual(found(self.rule, "class A { ; int x; }"), [(4, 11)])


class TheFlow008RuleSecond(unittest.TestCase):
    rule = flow_extra.Flow008

    def test_a_semicolon_in_an_interface_and_a_record_is_reported(self):
        body = "interface I { void f();; }\nrecord R(int a) { ; }"
        self.assertEqual(found(self.rule, body), [(4, 24), (5, 19)])

    def test_a_semicolon_in_an_annotation_interface_is_reported(self):
        self.assertEqual(
            found(self.rule, "@interface Z { int a();; }"), [(4, 24)]
        )

    def test_a_semicolon_in_a_nested_and_a_local_class_is_reported(self):
        body = "class A { class B { ; } void m() { class C { ; } } }"
        self.assertEqual(len(found(self.rule, body)), 2)

    def test_a_semicolon_in_an_anonymous_class_is_reported(self):
        body = "class A { Object o = new Object() { ; }; }"
        self.assertEqual(found(self.rule, body), [(4, 37)])

    def test_a_semicolon_in_the_body_of_an_enum_constant_is_reported(self):
        body = "enum E { A { ; }, B }"
        self.assertEqual(found(self.rule, body), [(4, 14)])

    def test_the_semicolon_that_ends_the_constants_of_an_enum_is_not_judged(
        self,
    ):
        body = (
            "enum E { A, B; }\nenum F { ; void m() { } }\nenum G { A, "
            "B; int x; }"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_a_second_semicolon_after_the_constants_of_an_enum_is_reported(
        self,
    ):
        self.assertEqual(found(self.rule, "enum E { A, B;; }"), [(4, 15)])

    def test_a_semicolon_after_a_member_of_an_enum_is_reported(self):
        self.assertEqual(found(self.rule, "enum E { A; int x;; }"), [(4, 19)])

    def test_the_semicolons_of_try_resources_are_not_judged(self):
        statements = "try (Res a = open(); Res b = open();) { n = 1; }"
        self.assertEqual(found(self.rule, in_void(statements)), [])

    def test_a_semicolon_after_an_import_is_reported(self):
        body = "import java.util.List;;\nclass A { }"
        self.assertEqual(found(self.rule, body), [(4, 23)])

    def test_a_semicolon_after_a_static_import_is_reported(self):
        body = "import static java.lang.Math.abs;;\nclass A { }"
        self.assertEqual(found(self.rule, body), [(4, 34)])

    def test_a_semicolon_between_two_imports_is_not_judged(self):
        body = "import java.util.List;;\nimport java.util.Set;\nclass A { }"
        self.assertEqual(found(self.rule, body), [])


class TheFlow008RuleThird(unittest.TestCase):
    rule = flow_extra.Flow008

    def test_a_semicolon_after_the_last_of_two_imports_is_reported(self):
        body = "import java.util.List;\nimport java.util.Set;;\nclass A { }"
        self.assertEqual(found(self.rule, body), [(5, 22)])

    def test_a_semicolon_after_a_top_level_type_is_reported(self):
        self.assertEqual(
            found(self.rule, "class A { };\nclass B { };"), [(4, 12), (5, 12)]
        )

    def test_a_semicolon_after_the_package_declaration_is_not_judged(self):
        self.assertEqual(
            found(self.rule, "class A { }", header="package com.example;;\n"),
            [],
        )

    def test_a_semicolon_before_the_package_is_not_judged(self):
        self.assertEqual(
            found(
                self.rule, "class A { }", header=";\npackage com.example;\n"
            ),
            [],
        )

    def test_a_semicolon_after_the_package_before_an_import_is_not_judged(
        self,
    ):
        body = "import java.util.List;\nclass A { }"
        self.assertEqual(
            found(self.rule, body, header="package com.example;;\n"), []
        )

    def test_the_details_name_the_place_and_no_value(self):
        details = {
            finding.detail
            for finding in outcome(
                self.rule, "import a.B;;\nclass A { ; void m() { ;; } };"
            ).findings
        }
        self.assertEqual(
            details,
            {
                "this semicolon follows an import",
                "this semicolon stands between the members of a type",
                "this semicolon is a statement by itself",
                "this semicolon follows a top-level type",
            },
        )

    def test_a_semicolon_in_a_string_a_character_or_a_comment_is_not_one(self):
        body = "class A { String s = \";\"; char c = ';'; /* ; */ // ;\n}"
        self.assertEqual(found(self.rule, body), [])

    def test_the_semicolons_the_syntax_needs_are_not_judged(self):
        body = (
            "abstract class A {\n"
            "int[] a = { 1, 2 };\n"
            "Runnable r = () -> { };\n"
            "Object o = new Object() { };\n"
            "abstract void f();\n"
            "int g(int k) { do { k++; } while (k < 3); return switch (k) { def"
            "ault -> 1; }; }\n"
            "}"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_every_kind_of_file_is_judged(self):
        for kind in ("application", "test", "library"):
            with self.subTest(kind=kind):
                self.assertEqual(
                    found(self.rule, in_void("n = 1;;"), kind=kind), [(6, 7)]
                )

    def test_a_file_that_does_not_parse_is_not_judged(self):
        result = outcome(self.rule, "class A { int x = ;; ")
        self.assertFalse(result.applicable)


class TheFlow009Rule(unittest.TestCase):
    rule = flow_extra.Flow009

    enum = "enum Color { RED, GREEN, BLUE }\n"

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(flow_extra.Flow009, flow_extra.RULES)

    def test_a_file_with_no_switch_statement_is_not_applicable(self):
        self.assertFalse(outcome(self.rule, "class A { }").applicable)

    def test_a_switch_expression_alone_is_not_applicable(self):
        body = in_void('int x = switch (s) { case "a" -> 1; default -> 2; };')
        self.assertFalse(outcome(self.rule, body).applicable)

    def test_a_string_switch_with_no_default_is_at_the_keyword(self):
        body = in_void('switch (s) { case "a" -> n++; case "b" -> n--; }')
        self.assertEqual(found(self.rule, body), [(6, 1)])

    def test_a_text_block_label_is_a_string(self):
        body = in_void('switch (s) { case """\n  a\n  """ -> n++; }')
        self.assertEqual(found(self.rule, body), [(6, 1)])

    def test_a_string_switch_with_a_default_passes(self):
        body = in_void('switch (s) { case "a" -> n++; default -> n--; }')
        self.assertEqual(found(self.rule, body), [])

    def test_a_colon_default_in_the_middle_counts(self):
        body = in_void(
            'switch (s) { case "a": break; default: break; case "b": break; }'
        )
        self.assertEqual(found(self.rule, body), [])

    def test_case_null_default_counts(self):
        body = in_void(
            'switch (s) { case "a" -> n++; case null, default -> n--; }'
        )
        self.assertEqual(found(self.rule, body), [])

    def test_an_enum_switch_that_leaves_a_constant_out_is_reported(self):
        body = self.enum + in_void(
            "switch (c) { case RED -> n++; case GREEN -> n--; }",
            "int n, Color c",
        )
        self.assertEqual(found(self.rule, body), [(7, 1)])

    def test_a_qualified_and_a_grouped_label_name_constants(self):
        body = self.enum + in_void(
            "switch (c) { case Color.RED, GREEN -> n++; }", "int n, Color c"
        )
        self.assertEqual(found(self.rule, body), [(7, 1)])

    def test_an_enum_switch_that_names_every_constant_passes(self):
        body = self.enum + in_void(
            "switch (c) { case RED -> n++; case GREEN, BLUE -> n--; }",
            "int n, Color c",
        )
        self.assertEqual(found(self.rule, body), [])


class TheFlow009RuleSecond(unittest.TestCase):
    rule = flow_extra.Flow009

    enum = "enum Color { RED, GREEN, BLUE }\n"

    def test_an_enum_nested_in_the_class_counts(self):
        body = (
            "class A {\nenum Color { RED, GREEN }\n"
            "void m(Color c) {\nswitch (c) { case RED -> { } }\n}\n}"
        )
        self.assertEqual(found(self.rule, body), [(7, 1)])

    def test_the_default_of_an_inner_switch_is_not_the_outer_ones(self):
        statements = (
            'switch (s) { case "a" -> { switch (s) { case "b" -> n++; '
            "default -> n--; } } }"
        )
        self.assertEqual(found(self.rule, in_void(statements)), [(6, 1)])

    def test_two_switches_are_two_findings(self):
        statements = (
            'switch (s) { case "a" -> n++; }\nswitch (s) { case "b" -> n++; }'
        )
        self.assertEqual(
            found(self.rule, in_void(statements)), [(6, 1), (7, 1)]
        )

    def test_case_null_is_ignored_when_reading_the_labels(self):
        body = self.enum + in_void(
            'switch (s) { case null -> n++; case "a" -> n++; }\n'
            "switch (c) { case null -> n++; case RED -> n++; }\n"
            "switch (s) { case null -> n++; }",
            "int n, String s, Color c",
        )
        self.assertEqual(found(self.rule, body), [(7, 1), (8, 1)])

    def test_labels_that_are_not_strings_or_constants_are_not_judged(self):
        statements = (
            "switch (n) { case 1 -> n++; }\n"
            "switch (n) { case LIMIT -> n++; }\n"
            'switch (s) { case "a" -> n++; case LIMIT -> n--; }\n'
            "switch (s) { case String t -> n++; }\n"
            "switch (s) { case null -> n++; }\n"
            "switch (s) { }"
        )
        self.assertEqual(found(self.rule, in_void(statements)), [])

    def test_constants_of_an_enum_that_is_not_in_the_file_are_not_judged(self):
        statements = "switch (n) { case SECONDS -> n++; case MINUTES -> n--; }"
        self.assertEqual(found(self.rule, in_void(statements)), [])

    def test_a_label_qualified_by_another_type_is_not_judged(self):
        body = self.enum + in_void(
            "switch (c) { case Other.RED -> n++; }", "int n, Color c"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_two_enums_with_the_same_constants_pass_when_one_is_covered(self):
        body = "enum P { A, B }\nenum Q { A, B, C }\n" + in_void(
            "switch (p) { case A -> n++; case B -> n--; }", "int n, P p"
        )
        self.assertEqual(found(self.rule, body), [])

    def test_two_enums_with_the_same_constants_fail_when_none_is_covered(self):
        body = "enum P { A, B, C }\nenum Q { A, B, D }\n" + in_void(
            "switch (p) { case A -> n++; case B -> n--; }", "int n, P p"
        )
        self.assertEqual(found(self.rule, body), [(8, 1)])

    def test_every_kind_of_file_is_judged(self):
        body = in_void('switch (s) { case "a" -> n++; }')
        for kind in ("application", "test", "library"):
            with self.subTest(kind=kind):
                self.assertEqual(found(self.rule, body, kind=kind), [(6, 1)])

    def test_a_file_that_does_not_parse_is_not_judged(self):
        body = in_void('switch (s) { case "a" -> n++; }') + " int ="
        self.assertFalse(outcome(self.rule, body).applicable)
