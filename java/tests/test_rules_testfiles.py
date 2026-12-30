# python-kind: test
"""Tests of the rules in rules/testfiles.py."""

import unittest

from javacheck.rules import testfiles
from javacheck.sources import Source
from javacheck.syntax import parse


def outcome(rule, body, kind="test", imports=""):
    """Run a rule on a file made of a header and a body.

    Args:
        rule: The rule class to check with.
        body: The Java source after the header.
        kind: The `java-kind` of the file.
        imports: The import lines.

    Returns:
        The outcome of the rule.
    """
    data = (
        f"// java-kind: {kind}\n\npackage "
        f"com.example;\n{imports}\n{body}\n"
    ).encode()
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


def annotated(annotation):
    """Wrap an annotation on a test class.

    Args:
        annotation: The annotation, as text.

    Returns:
        The source of the class.
    """
    return f"class A {{\n{annotation}\nvoid m() {{}}\n}}"


def in_method(code):
    """Wrap code as the body of a method of a class.

    Args:
        code: The code to place in the body.

    Returns:
        The source of the class.
    """
    return f"class A {{\nvoid m() {{\n{code}\n}}\n}}"


class TheTest001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(testfiles.Test001, testfiles.RULES)

    def test_a_marker_is_reported_at_its_at_sign(self):
        self.assertEqual(
            found(testfiles.Test001, annotated("  @Disabled")), [(6, 3)]
        )

    def test_a_reason_passes(self):
        self.assertEqual(
            found(testfiles.Test001, annotated('@Disabled("ABC-1: slow")')), []
        )

    def test_a_reason_with_one_character_passes(self):
        self.assertEqual(
            found(testfiles.Test001, annotated('@Ignore(" x ")')), []
        )

    def test_empty_brackets_fail(self):
        self.assertEqual(
            found(testfiles.Test001, annotated("@Ignore()")), [(6, 1)]
        )

    def test_blank_strings_fail(self):
        for text in ('""', '"  "', '"\t"'):
            with self.subTest(text=text):
                body = annotated(f"@Disabled({text})")
                self.assertEqual(found(testfiles.Test001, body), [(6, 1)])

    def test_a_constant_fails(self):
        self.assertEqual(
            found(testfiles.Test001, annotated("@Disabled(SLOW)")), [(6, 1)]
        )

    def test_a_text_block_with_a_reason_passes(self):
        body = annotated('@Disabled("""\n  why\n  """)')
        self.assertEqual(found(testfiles.Test001, body), [])

    def test_a_blank_text_block_fails(self):
        for text in ('"""\n   """', '"""\r\n  \\s\n  """'):
            with self.subTest(text=text):
                body = annotated(f"@Disabled({text})")
                self.assertEqual(found(testfiles.Test001, body), [(6, 1)])

    def test_a_text_block_with_an_escaped_quote_passes(self):
        body = annotated('@Disabled("""\n  \\"\n  """)')
        self.assertEqual(found(testfiles.Test001, body), [])

    def test_escapes_of_white_space_fail(self):
        for text in ('"\\t"', '"\\n"', '"\\r\\f\\s"', '" \\t "'):
            with self.subTest(text=text):
                body = annotated(f"@Disabled({text})")
                self.assertEqual(found(testfiles.Test001, body), [(6, 1)])


class TheTest001RuleSecond(unittest.TestCase):
    def test_other_escapes_pass(self):
        for text in ('"\\\\"', '"\\""', '"\\u0041"', '"\\0"'):
            with self.subTest(text=text):
                body = annotated(f"@Disabled({text})")
                self.assertEqual(found(testfiles.Test001, body), [])

    def test_a_unicode_escape_of_white_space_fails(self):
        body = annotated('@Disabled("\\u0020")')
        self.assertEqual(found(testfiles.Test001, body), [(6, 1)])

    def test_the_named_value_is_the_reason(self):
        self.assertEqual(
            found(testfiles.Test001, annotated('@Disabled(value = "why")')), []
        )
        self.assertEqual(
            found(testfiles.Test001, annotated('@Disabled(value = "")')),
            [(6, 1)],
        )

    def test_another_name_counts_when_its_value_is_a_reason(self):
        body = annotated('@Disabled(reason = "why")')
        self.assertEqual(found(testfiles.Test001, body), [])

    def test_a_concatenation_fails(self):
        body = annotated('@Disabled("a" + "b")')
        self.assertEqual(found(testfiles.Test001, body), [(6, 1)])

    def test_one_argument_that_qualifies_is_enough(self):
        body = annotated('@Disabled(a = "", b = "y")')
        self.assertEqual(found(testfiles.Test001, body), [])

    def test_no_argument_that_qualifies_fails(self):
        body = annotated('@Disabled(a = "", b = X)')
        self.assertEqual(found(testfiles.Test001, body), [(6, 1)])

    def test_the_last_part_of_the_name_decides(self):
        self.assertEqual(
            found(testfiles.Test001, annotated("@org.junit.Ignore")), [(6, 1)]
        )
        self.assertEqual(
            found(testfiles.Test001, annotated("@DisabledOnOs(OS.WINDOWS)")),
            [],
        )

    def test_other_kinds_are_not_applicable(self):
        for kind in ("application", "library"):
            with self.subTest(kind=kind):
                result = outcome(
                    testfiles.Test001, annotated("@Disabled"), kind=kind
                )
                self.assertFalse(result.applicable)

    def test_a_test_file_with_no_annotation_has_no_finding(self):
        result = outcome(testfiles.Test001, "class A {}")
        self.assertEqual(result.findings, ())


class TheTest002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(testfiles.Test002, testfiles.RULES)

    def test_a_call_is_reported_at_thread(self):
        body = in_method("Thread.sleep(101);")
        self.assertEqual(found(testfiles.Test002, body), [(7, 1)])

    def test_a_call_written_in_full_is_reported_at_its_first_token(self):
        body = in_method("java.lang.Thread.sleep(101);")
        self.assertEqual(found(testfiles.Test002, body), [(7, 1)])

    def test_the_jdk_type_imported_by_name_is_judged(self):
        body = in_method("Thread.sleep(101);")
        got = found(
            testfiles.Test002, body, imports="import java.lang.Thread;"
        )
        self.assertEqual(got, [(7, 1)])

    def test_another_package_is_not_judged(self):
        body = in_method("a.b.Thread.sleep(1);")
        self.assertEqual(found(testfiles.Test002, body), [])

    def test_an_imported_thread_of_another_package_is_not_judged(self):
        body = in_method("Thread.sleep(1);")
        got = found(testfiles.Test002, body, imports="import a.Thread;")
        self.assertEqual(got, [])

    def test_other_methods_and_receivers_are_not_judged(self):
        for code in (
            "Thread.yield();",
            "clock.sleep(1);",
            "this.sleep(1);",
            "sleep(1);",
            "a.b.c();",
            "Object o = a.b.c;",
            "a.b[0].sleep(1);",
            "a().sleep(1);",
            "Thread.currentThread().sleep(1);",
        ):
            with self.subTest(code=code):
                self.assertEqual(found(testfiles.Test002, in_method(code)), [])

    def test_a_method_reference_is_not_a_call(self):
        body = in_method("Object o = Thread::sleep;")
        self.assertEqual(found(testfiles.Test002, body), [])

    def test_other_kinds_are_not_applicable(self):
        for kind in ("application", "library"):
            with self.subTest(kind=kind):
                result = outcome(
                    testfiles.Test002, in_method("Thread.sleep(1);"), kind=kind
                )
                self.assertFalse(result.applicable)
