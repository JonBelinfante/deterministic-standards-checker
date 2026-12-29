# python-kind: test
"""Tests of the rules in rules/api_text.py."""

import unittest

from javacheck.rules import api_text
from javacheck.sources import Source
from javacheck.syntax import parse

IO = "import java.io.{};\n"


def run(rule, body, kind="library"):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.

    Returns:
        The outcome of the rule.
    """
    head = "" if kind is None else f"// java-kind: {kind}\n\n"
    data = f"{head}package com.example;\n{body}\n".encode("utf-8")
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
        for finding in run(rule, body, **kwargs).findings
    ]


def cls(members, imports=""):
    """Wrap members in a class.

    Args:
        members: The member declarations, as text.
        imports: The import lines.

    Returns:
        The source of the class.
    """
    return imports + "class A {\n" + members + "\n}"


def expr(text, imports="", fields=""):
    """Wrap an expression as the return value of a method.

    Args:
        text: The snippet to wrap.
        imports: The import lines.
        fields: The field declarations, as text.

    Returns:
        The source of the class.
    """
    return cls(
        fields
        + "  Object m(String s, byte[] b) {\n    return "
        + text
        + ";\n  }",
        imports,
    )


class TheApi009Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api_text.Api009, api_text.RULES)

    def test_a_call_with_no_argument_is_a_finding(self):
        self.assertEqual(
            found(api_text.Api009, expr("s.toLowerCase()")), [(6, 12)]
        )

    def test_a_call_with_an_argument_is_not(self):
        self.assertEqual(found(api_text.Api009, expr("s.toUpperCase(l)")), [])

    def test_a_call_with_no_receiver_is_a_finding_at_its_name(self):
        self.assertEqual(
            found(api_text.Api009, expr("toUpperCase()")), [(6, 12)]
        )

    def test_a_call_with_no_receiver_and_an_argument_is_not(self):
        self.assertEqual(found(api_text.Api009, expr("toUpperCase(l)")), [])

    def test_another_name_is_not(self):
        self.assertEqual(found(api_text.Api009, expr("s.trim()")), [])
        self.assertEqual(found(api_text.Api009, expr("trim()")), [])

    def test_a_field_link_is_not_a_call(self):
        self.assertEqual(found(api_text.Api009, expr("s.toLowerCase")), [])

    def test_two_calls_in_a_chain_are_two_findings(self):
        body = expr("s.toLowerCase().toUpperCase()")
        self.assertEqual(found(api_text.Api009, body), [(6, 12), (6, 12)])


class TheApi010Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api_text.Api010, api_text.RULES)

    def test_a_literal_receiver_is_a_finding(self):
        self.assertEqual(
            found(api_text.Api010, expr('"a".getBytes()')), [(6, 12)]
        )

    def test_a_text_block_receiver_is_a_finding(self):
        body = expr('"""\n      a\n      """.getBytes()')
        self.assertEqual(len(found(api_text.Api010, body)), 1)

    def test_a_number_receiver_is_not(self):
        self.assertEqual(found(api_text.Api010, expr("(1).getBytes()")), [])

    def test_a_string_parameter_is_a_finding(self):
        self.assertEqual(
            found(api_text.Api010, expr("s.getBytes()")), [(6, 12)]
        )

    def test_a_byte_array_name_is_not_a_string(self):
        self.assertEqual(found(api_text.Api010, expr("b.getBytes()")), [])

    def test_this_and_a_string_field_is_a_finding(self):
        body = expr("this.t.getBytes()", fields="  String t;\n")
        self.assertEqual(len(found(api_text.Api010, body)), 1)

    def test_this_and_a_field_of_another_type_is_not(self):
        body = expr("this.t.getBytes()", fields="  Chunk t;\n")
        self.assertEqual(found(api_text.Api010, body), [])

    def test_this_with_no_field_before_the_call_is_not_judged(self):
        self.assertEqual(found(api_text.Api010, expr("this.getBytes()")), [])

    def test_a_call_with_an_argument_is_not(self):
        self.assertEqual(found(api_text.Api010, expr("s.getBytes(c)")), [])

    def test_this_and_a_field_with_no_call_is_not_judged(self):
        self.assertEqual(found(api_text.Api010, expr("this.t")), [])

    def test_a_field_link_is_not_a_call(self):
        self.assertEqual(found(api_text.Api010, expr("s.getBytes")), [])

    def test_a_chain_on_a_call_is_not_judged(self):
        self.assertEqual(
            found(api_text.Api010, expr("s.trim().getBytes()")), []
        )


class TheApi010RuleSecond(unittest.TestCase):
    def test_a_receiver_that_is_a_call_is_not_judged(self):
        self.assertEqual(found(api_text.Api010, expr("f().getBytes()")), [])

    def test_a_file_reader_with_one_argument_is_a_finding(self):
        body = expr("new FileReader(s)", imports=IO.format("FileReader"))
        self.assertEqual(found(api_text.Api010, body), [(7, 16)])

    def test_a_file_writer_with_a_flag_is_a_finding(self):
        body = expr("new FileWriter(s, true)", imports=IO.format("FileWriter"))
        self.assertEqual(len(found(api_text.Api010, body)), 1)

    def test_a_file_writer_with_a_variable_flag_is_not(self):
        body = expr("new FileWriter(s, f)", imports=IO.format("FileWriter"))
        self.assertEqual(found(api_text.Api010, body), [])

    def test_a_file_reader_with_three_arguments_is_not(self):
        body = expr("new FileReader(s, c, d)", imports=IO.format("FileReader"))
        self.assertEqual(found(api_text.Api010, body), [])

    def test_a_file_reader_that_is_not_imported_is_not_judged(self):
        self.assertEqual(found(api_text.Api010, expr("new FileReader(s)")), [])

    def test_a_string_of_a_byte_array_is_a_finding(self):
        self.assertEqual(
            found(api_text.Api010, expr("new String(b)")), [(6, 16)]
        )

    def test_a_string_of_two_arguments_is_not(self):
        self.assertEqual(found(api_text.Api010, expr("new String(b, c)")), [])

    def test_a_string_of_a_call_is_not(self):
        self.assertEqual(found(api_text.Api010, expr("new String(f())")), [])

    def test_a_string_of_a_string_name_is_not(self):
        self.assertEqual(found(api_text.Api010, expr("new String(s)")), [])

    def test_a_string_of_no_argument_is_not(self):
        self.assertEqual(found(api_text.Api010, expr("new String()")), [])

    def test_another_class_is_not(self):
        self.assertEqual(found(api_text.Api010, expr("new Object()")), [])

    def test_one_rule_judges_two_files_in_turn(self):
        rule = api_text.Api010()
        results = []
        for body in (expr("s.getBytes()"), expr("b.getBytes()")):
            data = f"package a;\n{body}\n".encode()
            source = Source("A.java", data, parse.parse(data))
            results.append(len(rule.check(source).findings))
        self.assertEqual(results, [1, 0])


class TheApi011Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(api_text.Api011, api_text.RULES)

    def test_a_concatenated_format_is_a_finding(self):
        body = expr('String.format("a" + s)')
        self.assertEqual(found(api_text.Api011, body), [(6, 26)])

    def test_a_constant_format_is_not(self):
        self.assertEqual(
            found(api_text.Api011, expr('String.format("a" + B)')), []
        )

    def test_a_format_that_is_not_a_concatenation_is_not(self):
        self.assertEqual(found(api_text.Api011, expr("String.format(s)")), [])

    def test_a_call_with_no_argument_is_not_judged(self):
        self.assertEqual(found(api_text.Api011, expr("String.format()")), [])

    def test_a_locale_constant_is_skipped(self):
        body = expr('String.format(Locale.ROOT, "a" + s)')
        self.assertEqual(len(found(api_text.Api011, body)), 1)

    def test_a_locale_call_is_skipped(self):
        for form in (
            "Locale.of(s)",
            "Locale.forLanguageTag(s)",
            "new Locale(s)",
        ):
            body = expr(f'String.format({form}, "a" + s)')
            self.assertEqual(len(found(api_text.Api011, body)), 1, form)

    def test_a_locale_alone_has_no_format(self):
        self.assertEqual(
            found(api_text.Api011, expr("String.format(Locale.ROOT)")), []
        )

    def test_a_lower_case_field_of_locale_is_a_format(self):
        body = expr('String.format(Locale.root, "a" + s)')
        self.assertEqual(found(api_text.Api011, body), [])

    def test_another_call_of_locale_is_a_format(self):
        body = expr('String.format(Locale.getDefault(), "a" + s)')
        self.assertEqual(found(api_text.Api011, body), [])

    def test_a_longer_chain_on_locale_is_a_format(self):
        body = expr('String.format(Locale.ROOT.x, "a" + s)')
        self.assertEqual(found(api_text.Api011, body), [])

    def test_a_chain_on_another_name_is_a_format(self):
        body = expr('String.format(Other.ROOT, "a" + s)')
        self.assertEqual(found(api_text.Api011, body), [])

    def test_a_chain_on_a_call_is_a_format(self):
        body = expr('String.format(f().ROOT, "a" + s)')
        self.assertEqual(found(api_text.Api011, body), [])


class TheApi011RuleSecond(unittest.TestCase):
    def test_a_new_of_another_class_is_a_format(self):
        body = expr('String.format(new Other(s), "a" + s)')
        self.assertEqual(found(api_text.Api011, body), [])

    def test_the_name_written_in_full_is_judged(self):
        body = expr('java.lang.String.format("a" + s)')
        self.assertEqual(len(found(api_text.Api011, body)), 1)

    def test_a_declared_string_is_not_judged(self):
        body = cls(
            "  static class String {\n    static Object format(Object p) {"
            " return p; }\n  }\n  Object m(Object s) {\n"
            '    return String.format("a" + s);\n  }'
        )
        self.assertEqual(found(api_text.Api011, body), [])

    def test_another_method_of_string_is_not_judged(self):
        self.assertEqual(
            found(api_text.Api011, expr('String.join("a" + s)')), []
        )

    def test_a_field_link_is_not_a_call(self):
        self.assertEqual(found(api_text.Api011, expr("String.format")), [])

    def test_a_package_prefix_that_is_too_short_is_not_the_type(self):
        self.assertEqual(found(api_text.Api011, expr("java.x")), [])

    def test_a_package_prefix_with_a_call_is_not_the_type(self):
        self.assertEqual(found(api_text.Api011, expr("java.a().b")), [])

    def test_another_package_is_not_the_type(self):
        body = expr('java.util.String.format("a" + s)')
        self.assertEqual(found(api_text.Api011, body), [])

    def test_a_longer_qualified_locale_name_is_the_format(self):
        body = expr('String.format(Locale.FOO.BAR, "a" + s)')
        self.assertEqual(found(api_text.Api011, body), [])

    def test_a_concatenated_receiver_of_formatted_is_a_finding(self):
        body = expr('("a" + s).formatted(1)')
        self.assertEqual(found(api_text.Api011, body), [(6, 13)])

    def test_brackets_inside_brackets_are_removed(self):
        body = expr('(("a" + s)).formatted(1)')
        self.assertEqual(len(found(api_text.Api011, body)), 1)

    def test_a_literal_receiver_of_formatted_is_not(self):
        self.assertEqual(found(api_text.Api011, expr('"a".formatted(s)')), [])

    def test_a_receiver_that_is_a_chain_is_not_followed(self):
        body = expr('("a" + s).trim().formatted(1)')
        self.assertEqual(found(api_text.Api011, body), [])
