# python-kind: test
"""Tests of the rules in rules/idioms_forms.py."""

import unittest

from javacheck.rules import idioms_forms
from javacheck.sources import Source
from javacheck.syntax import parse

KIND = b"// java-kind: library\n"


def places(rule, body, kind=KIND):
    """Run a rule and list where it reports.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The line and column of each finding.
    """
    data = kind + b"class A {\n" + body.encode("utf-8") + "\n}\n".encode()
    outcome = rule().check(Source("A.java", data, parse.parse(data)))
    return [(finding.line, finding.column) for finding in outcome.findings]


def method(statements):
    """Wrap code as a method of a class.

    Args:
        statements: The statements to place in the body.

    Returns:
        The source of the class.
    """
    return (
        "    boolean f(Object x, Object y, boolean flag) {\n"
        + statements
        + "\n    }"
    )


def test004(statements):
    return places(idioms_forms.Idiom004, method(statements))


class TheIdiom004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(idioms_forms.Idiom004, idioms_forms.RULES)

    def test_the_finding_is_at_the_name_tested(self):
        found = test004(
            "if (x instanceof String) { return ((String) "
            "x).isEmpty(); } return false;"
        )
        self.assertEqual(found, [(4, 5)])

    def test_a_pattern_with_a_binding_is_not_judged(self):
        self.assertEqual(
            test004(
                "if (x instanceof String s) { return ((String) "
                "x).isEmpty(); } return false;"
            ),
            [],
        )

    def test_a_record_pattern_is_not_judged(self):
        found = test004(
            "if (x instanceof Pair(var a)) { return ((Pair) "
            "x).ok(); } return false;"
        )
        self.assertEqual(found, [])

    def test_a_generic_type_is_compared_whole(self):
        same = (
            "if (x instanceof List<?>) { return ((List<?>) "
            "x).isEmpty(); } return false;"
        )
        other = (
            "if (x instanceof List<?>) { return ((List<String>) "
            "x).isEmpty(); } return false;"
        )
        self.assertEqual(len(test004(same)), 1)
        self.assertEqual(test004(other), [])

    def test_brackets_round_the_test_or_the_name_do_not_hide_it(self):
        found = test004(
            "if ((x instanceof String)) { return ((String) "
            "(x)).isEmpty(); } return false;"
        )
        self.assertEqual(len(found), 1)

    def test_the_cast_may_follow_in_a_chain_of_and_operands(self):
        found = test004(
            "return x instanceof String && flag && ((String) x).isEmpty();"
        )
        self.assertEqual(found, [(4, 8)])

    def test_a_cast_in_an_operand_before_the_test_is_not_judged(self):
        found = test004(
            "return ((String) x).isEmpty() && x instanceof String && flag;"
        )
        self.assertEqual(found, [])

    def test_two_tests_in_one_chain_each_have_their_own_operands(self):
        text = (
            "return x instanceof String && y instanceof String && "
            "((String) x).isEmpty() && flag;"
        )
        self.assertEqual(test004(text), [(4, 8)])


class TheIdiom004RuleSecond(unittest.TestCase):
    def test_a_test_with_a_cast_in_the_body_and_the_and_operand_is_one_finding(
        self,
    ):
        text = (
            "if (x instanceof String && ((String) x).isEmpty()) { "
            "return ((String) x).isEmpty(); } return false;"
        )
        self.assertEqual(len(test004(text)), 1)

    def test_test_followed_by_another_operand_with_cast_in_body_is_not_judged(
        self,
    ):
        text = (
            "if (x instanceof String && flag) { return ((String) "
            "x).isEmpty(); } return false;"
        )
        self.assertEqual(test004(text), [])

    def test_an_else_if_branch_is_judged_like_an_if(self):
        text = (
            "if (flag) { return true; } else if (x instanceof String) "
            "{ return ((String) x).isEmpty(); } return false;"
        )
        self.assertEqual(len(test004(text)), 1)

    def test_a_lambda_in_the_body_counts_as_the_body(self):
        text = (
            "if (x instanceof String) { Supplier<Object> s = () -> "
            "(String) x; } return false;"
        )
        self.assertEqual(len(test004(text)), 1)

    def test_a_cast_to_an_array_type_is_compared(self):
        text = (
            "if (x instanceof int[]) { return ((int[]) x).length == "
            "0; } return false;"
        )
        self.assertEqual(len(test004(text)), 1)

    def test_the_detail_names_no_value(self):
        data = (
            KIND
            + b"class A { boolean f(Object qzv9) { return qzv9 instanceof "
            b"String && ((String) qzv9).isEmpty(); } }\n"
        )
        found = idioms_forms.Idiom004().check(
            Source("A.java", data, parse.parse(data))
        )
        self.assertNotIn("qzv9", found.findings[0].detail)

    def test_a_file_of_any_kind_is_judged(self):
        text = (
            "if (x instanceof String) { return ((String) "
            "x).isEmpty(); } return false;"
        )
        for kind in (b"// java-kind: test\n", b""):
            self.assertEqual(
                len(places(idioms_forms.Idiom004, method(text), kind)), 1
            )

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        data = KIND + b"class A { boolean f( { }\n"
        outcome = idioms_forms.Idiom004().check(
            Source("A.java", data, parse.parse(data))
        )
        self.assertFalse(outcome.applicable)


def test005(expression):
    return places(
        idioms_forms.Idiom005,
        "    String f(String name) { return " + expression + "; }",
    )


class TheIdiom005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(idioms_forms.Idiom005, idioms_forms.RULES)

    def test_three_literals_with_two_lines_fail_at_the_first(self):
        self.assertEqual(test005('"a\\n" + "b\\n" + "c"'), [(3, 36)])

    def test_the_two_lines_may_be_any_two(self):
        self.assertEqual(len(test005('"a" + "b\\n" + "c\\n"')), 1)
        self.assertEqual(len(test005('"a\\n" + "b" + "c\\n"')), 1)

    def test_one_line_only_passes(self):
        self.assertEqual(test005('"a" + "b" + "c\\n"'), [])

    def test_two_literals_pass(self):
        self.assertEqual(test005('"a\\n" + "b\\n"'), [])

    def test_a_name_among_the_literals_passes(self):
        self.assertEqual(test005('"a\\n" + name + "b\\n" + "c\\n"'), [])

    def test_a_text_block_among_the_literals_passes(self):
        self.assertEqual(test005('"a\\n" + "b\\n" + """\n  c\n  """'), [])

    def test_an_escaped_backslash_is_not_a_newline(self):
        self.assertEqual(test005('"a\\\\n" + "b\\\\n" + "c\\n"'), [])
        self.assertEqual(len(test005('"a\\\\\\n" + "b\\\\\\n" + "c"')), 1)

    def test_a_literal_ending_in_n_without_a_backslash_is_not_a_line(self):
        self.assertEqual(test005('"an" + "bn" + "cn"'), [])

    def test_an_empty_literal_is_not_a_line(self):
        self.assertEqual(test005('"" + "" + "a\\n"'), [])

    def test_a_character_is_not_a_literal_of_the_concatenation(self):
        self.assertEqual(test005("\"a\\n\" + '\\n' + \"b\\n\""), [])

    def test_a_subtraction_is_not_a_concatenation(self):
        self.assertEqual(test005('"a\\n" + "b\\n" + "c\\n" - 1'), [])

    def test_a_concatenation_in_brackets_is_one_finding(self):
        self.assertEqual(len(test005('("a\\n" + "b\\n" + "c\\n")')), 1)

    def test_a_longer_chain_is_one_finding(self):
        self.assertEqual(
            len(test005('"a\\n" + "b\\n" + "c\\n" + "d\\n" + "e\\n"')), 1
        )

    def test_a_test_file_is_judged(self):
        data = (
            b'// java-kind: test\nclass A { String f() { return "a\\n" + "b\\n'
            b'" + "c"; } }\n'
        )
        outcome = idioms_forms.Idiom005().check(
            Source("A.java", data, parse.parse(data))
        )
        self.assertEqual(len(outcome.findings), 1)


def test010(header, body, parameters="int[] values"):
    text = (
        "    int f("
        + parameters
        + ") { int t = 0; "
        + header
        + " { "
        + body
        + " } return t; }"
    )
    return places(idioms_forms.Idiom010, text)


ARRAY = "for (int i = 0; i < values.length; i++)"
LIST = "for (int i = 0; i < values.size(); i++)"


class TheIdiom010Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(idioms_forms.Idiom010, idioms_forms.RULES)

    def test_an_array_loop_fails_at_the_for_keyword(self):
        self.assertEqual(test010(ARRAY, "t += values[i];"), [(3, 38)])

    def test_a_list_loop_fails(self):
        self.assertEqual(
            len(test010(LIST, "t += values.get(i);", "List<Integer> values")),
            1,
        )

    def test_a_body_with_no_braces_is_judged(self):
        text = (
            "    int f(int[] values) { int t = 0; "
            + ARRAY
            + " t += values[i]; return t; }"
        )
        self.assertEqual(len(places(idioms_forms.Idiom010, text)), 1)

    def test_the_element_may_be_used_further(self):
        self.assertEqual(
            len(test010(ARRAY, "t += values[i].length() + values[i].size();")),
            1,
        )

    def test_a_loop_that_starts_at_a_name_passes(self):
        self.assertEqual(
            test010(
                "for (int i = start; i < values.length; i++)",
                "t += values[i];",
            ),
            [],
        )

    def test_a_long_index_passes(self):
        self.assertEqual(
            test010(
                "for (long i = 0; i < values.length; i++)", "t += values[i];"
            ),
            [],
        )

    def test_a_declaration_of_two_indexes_passes(self):
        self.assertEqual(
            test010(
                "for (int i = 0, j = 0; i < values.length; i++)",
                "t += values[i];",
            ),
            [],
        )

    def test_a_bound_other_than_a_length_or_a_size_passes(self):
        self.assertEqual(
            test010(
                "for (int i = 0; i < values.count(); i++)", "t += values[i];"
            ),
            [],
        )
        self.assertEqual(
            test010("for (int i = 0; i < n; i++)", "t += values[i];"), []
        )
        self.assertEqual(
            test010(
                "for (int i = 0; i < values.size(1); i++)",
                "t += values.get(i);",
            ),
            [],
        )
        self.assertEqual(
            test010(
                "for (int i = 0; i < values.a.length; i++)", "t += values[i];"
            ),
            [],
        )

    def test_a_bound_that_is_not_the_index_passes(self):
        self.assertEqual(
            test010(
                "for (int i = 0; n < values.length; i++)", "t += values[i];"
            ),
            [],
        )

    def test_a_loop_with_no_condition_passes(self):
        self.assertEqual(
            test010("for (int i = 0; ; i++)", "t += values[i];"), []
        )

    def test_a_loop_with_two_updates_or_a_prefix_step_passes(self):
        self.assertEqual(
            test010(
                "for (int i = 0; i < values.length; i++, t++)",
                "t += values[i];",
            ),
            [],
        )
        self.assertEqual(
            test010(
                "for (int i = 0; i < values.length; ++i)", "t += values[i];"
            ),
            [],
        )


class TheIdiom010RuleSecond(unittest.TestCase):
    def test_a_step_of_another_name_passes(self):
        self.assertEqual(
            test010(
                "for (int i = 0; i < values.length; t++)", "t += values[i];"
            ),
            [],
        )

    def test_a_loop_with_no_init_passes(self):
        self.assertEqual(
            test010("for (; i < values.length; i++)", "t += values[i];"), []
        )

    def test_an_init_that_is_not_a_declaration_passes(self):
        self.assertEqual(
            test010("for (i = 0; i < values.length; i++)", "t += values[i];"),
            [],
        )

    def test_the_index_changed_in_the_body_passes(self):
        self.assertEqual(test010(ARRAY, "t += values[i]; i++;"), [])

    def test_a_step_of_the_element_passes(self):
        self.assertEqual(test010(ARRAY, "values[i]++;"), [])
        self.assertEqual(test010(ARRAY, "--values[i];"), [])
        self.assertEqual(test010(ARRAY, "values[i] += 1;"), [])

    def test_a_negated_element_is_a_read(self):
        self.assertEqual(len(test010(ARRAY, "t += -values[i];")), 1)

    def test_a_get_with_another_argument_passes(self):
        self.assertEqual(
            test010(LIST, "t += values.get(i + 1);", "List<Integer> values"),
            [],
        )
        self.assertEqual(
            test010(LIST, "t += values.get(i, 1);", "List<Integer> values"), []
        )

    def test_a_read_of_an_array_by_the_name_of_a_list_form_passes(self):
        self.assertEqual(test010(ARRAY, "t += values.get(i);"), [])

    def test_a_list_form_read_by_index_passes(self):
        self.assertEqual(
            test010(LIST, "t += values[i];", "List<Integer> values"), []
        )

    def test_an_index_in_a_nested_loop_is_a_use(self):
        text = "for (int j = 0; j < i; j++) { t += values[i]; }"
        self.assertEqual(test010(ARRAY, text), [])

    def test_an_empty_body_passes(self):
        self.assertEqual(test010(ARRAY, ""), [])

    def test_a_test_file_is_judged(self):
        data = (
            b"// java-kind: test\nclass A { int f(int[] v) { int t = 0; for (i"
            b"nt i = 0; i < v.length; i++) { t += v[i]; } return t; } }\n"
        )
        outcome = idioms_forms.Idiom010().check(
            Source("A.java", data, parse.parse(data))
        )
        self.assertEqual(len(outcome.findings), 1)
