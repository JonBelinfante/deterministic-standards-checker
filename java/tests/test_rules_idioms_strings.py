# python-kind: test
"""Tests of the rules in rules/idioms_strings.py."""

import unittest

from javacheck.rules import idioms_strings
from javacheck.sources import Source
from javacheck.syntax import parse

LIBRARY = b"// java-kind: library\n"


def places(body, kind=LIBRARY):
    """Run a rule and list where it reports.

    Args:
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The line and column of each finding.
    """
    data = kind + b"class A {\n" + body.encode("utf-8") + "\n}\n".encode()
    source = Source("A.java", data, parse.parse(data))
    outcome = idioms_strings.Idiom011().check(source)
    return [(finding.line, finding.column) for finding in outcome.findings]


def looping(statements, header='String text = "";', loop="for (;;)"):
    """Wrap statements in a loop of a method.

    Args:
        statements: The statements to place in the body.
        header: The package line before the body.
        loop: The loop header, as text.

    Returns:
        The source of the class.
    """
    return (
        "    void m(String part) {\n        "
        + header
        + "\n        "
        + loop
        + " {\n"
        + statements
        + "\n        }\n    }"
    )


class TheIdiom011Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(idioms_strings.Idiom011, idioms_strings.RULES)

    def test_a_string_extended_in_a_loop_is_found_at_the_statement(self):
        self.assertEqual(places(looping("text += part;")), [(6, 1)])

    def test_the_file_with_no_loop_is_judged_with_no_finding(self):
        self.assertEqual(places("    void m() { }"), [])

    def test_a_test_file_is_not_judged(self):
        found = places(looping("text += part;"), b"// java-kind: test\n")
        self.assertEqual(found, [])

    def test_another_operator_is_not_judged(self):
        self.assertEqual(places(looping("text -= part;")), [])

    def test_an_array_element_target_is_not_judged(self):
        self.assertEqual(places(looping("texts[0] += part;")), [])

    def test_a_longer_name_is_not_a_simple_name(self):
        found = places(looping("this.holder.text += part;"))
        self.assertEqual(found, [])

    def test_a_statement_that_is_not_an_assignment_is_not_judged(self):
        self.assertEqual(places(looping("part.length();")), [])

    def test_a_variable_declared_after_the_statement_does_not_count(self):
        body = looping('text += part;\n            String text = "";')
        self.assertEqual(places(body), [(6, 1)])

    def test_a_variable_of_a_block_before_the_statement_is_declared_inside(
        self,
    ):
        body = looping('{ String text = ""; text += part; }')
        self.assertEqual(places(body), [])

    def test_a_variable_of_a_sibling_block_is_not_in_scope(self):
        body = looping('{ String text = ""; }\n text += part;')
        self.assertEqual(places(body), [(7, 2)])

    def test_a_variable_declared_in_the_start_of_a_for_is_inside(self):
        body = looping("text += part;", loop='for (String text = "";;)')
        self.assertEqual(places(body), [])

    def test_a_variable_of_an_enhanced_for_is_inside(self):
        body = looping(
            "text += part;", loop="for (String text : new String[0])"
        )
        self.assertEqual(places(body), [])


class TheIdiom011RuleSecond(unittest.TestCase):
    def test_a_variable_declared_in_a_colon_case_is_inside(self):
        body = looping(
            'switch (part) { case "a": String text = ""; text += part; '
            "break; default: break; }"
        )
        self.assertEqual(places(body), [])

    def test_a_catch_parameter_of_the_name_is_inside(self):
        body = looping(
            "try { part.length(); } catch (IllegalStateException text) "
            "{ text += part; }"
        )
        self.assertEqual(places(body), [])

    def test_a_resource_of_the_name_is_inside_the_body_only(self):
        body = looping(
            "try (String text = part) { text += part; }\n"
            "try (part) { part.length(); } finally { text += part; }"
        )
        self.assertEqual(places(body), [(7, 41)])

    def test_a_pattern_variable_of_the_loop_is_inside(self):
        body = looping("if (part instanceof String text) { text += part; }")
        self.assertEqual(places(body), [])

    def test_a_pattern_variable_after_the_statement_does_not_count(self):
        body = looping("text += part;\n if (part instanceof String text) { }")
        self.assertEqual(places(body), [(6, 1)])

    def test_a_statement_in_an_initialiser_in_a_loop_is_a_boundary(self):
        body = looping("new Object() { { text += part; } };")
        self.assertEqual(places(body), [])

    def test_a_loop_in_an_initialiser_is_judged(self):
        body = (
            '    String text = "";\n    {\n        for (;;) { text += "x"; }\n'
            "    }"
        )
        self.assertEqual(places(body), [(5, 20)])

    def test_a_string_written_in_full_is_a_string(self):
        body = looping("text += part;", header='java.lang.String text = "";')
        self.assertEqual(places(body), [(6, 1)])

    def test_a_qualified_name_of_another_package_is_not_a_string(self):
        body = looping("text += part;", header="other.String text = null;")
        self.assertEqual(places(body), [])

    def test_a_string_class_of_the_file_is_not_the_string(self):
        body = looping("text += part;") + "\n    static class String { }"
        self.assertEqual(places(body), [])

    def test_a_string_and_a_full_name_together_are_both_strings(self):
        body = looping("text += part;") + "\n    java.lang.String text;"
        self.assertEqual(places(body), [(6, 1)])

    def test_an_arrow_case_in_a_loop_is_a_finding(self):
        body = looping(
            'switch (part) { case "a" -> text += part; default -> { } }'
        )
        self.assertEqual(places(body), [(6, 29)])
