# python-kind: test
"""Tests of the rules in rules/imports.py (IMP-001 to IMP-005)."""

import unittest

from javacheck.rules import imports
from javacheck.sources import Source
from javacheck.syntax import parse

HEAD = "package com.example;\n\n"
TAIL = "\nclass A {\n}\n"


def judge(rule_class, text, kind="application", path="A.java"):
    """Give the line and column of each finding of a rule in a text.

    Args:
        rule_class: The rule class.
        text: The Java text after the kind line.
        kind: The kind line's value, or None for no kind line.
        path: The path the file is judged under.

    Returns:
        The line and column of each finding.
    """
    head = "" if kind is None else f"// java-kind: {kind}\n"
    data = (head + text).encode("utf-8")
    source = Source(path, data, parse.parse(data))
    outcome = rule_class().check(source)
    return [(found.line, found.column) for found in outcome.findings]


def applicable(rule_class, data):
    """Say whether a rule is applicable to a file.

    Args:
        rule_class: The rule class.
        data: The bytes of the file.

    Returns:
        The rule's applicable flag.
    """
    source = Source("A.java", data, parse.parse(data))
    return rule_class().check(source).applicable


def file_with(*lines, body=TAIL):
    """Give the file with.

    Args:
        *lines: The lines.
        body: The body.

    Returns:
        The result.
    """
    return HEAD + "\n".join(lines) + "\n" + body


class TheImp001Rule(unittest.TestCase):
    def judged(self, *lines):
        return judge(imports.Imp001, file_with(*lines))

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(imports.Imp001, imports.RULES)

    def test_a_wildcard_is_found_at_the_import_keyword(self):
        self.assertEqual(self.judged("import java.util.*;"), [(4, 1)])

    def test_a_wildcard_of_a_single_segment_package_is_found(self):
        self.assertEqual(self.judged("import util.*;"), [(4, 1)])

    def test_a_named_import_is_not_a_wildcard(self):
        self.assertEqual(self.judged("import java.util.List;"), [])

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        self.assertFalse(applicable(imports.Imp001, b"class {"))

    def test_a_file_with_no_imports_is_applicable_with_no_finding(self):
        self.assertTrue(
            applicable(imports.Imp001, b"// java-kind: library\nclass A {}\n")
        )


class TheImp002Rule(unittest.TestCase):
    def judged(self, *lines, body=TAIL):
        return judge(imports.Imp002, file_with(*lines, body=body))

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(imports.Imp002, imports.RULES)

    def test_an_unused_import_is_found(self):
        self.assertEqual(self.judged("import java.util.List;"), [(4, 1)])

    def test_a_used_import_is_not_found(self):
        body = "\nclass A {\n    List<String> names;\n}\n"
        self.assertEqual(self.judged("import java.util.List;", body=body), [])

    def test_a_name_in_a_link_is_used(self):
        body = "\n/** See {@link List}. */\nclass A {\n}\n"
        self.assertEqual(self.judged("import java.util.List;", body=body), [])

    def test_a_wildcard_is_not_judged(self):
        self.assertEqual(self.judged("import java.util.*;"), [])

    def test_a_name_in_a_string_is_not_used(self):
        body = '\nclass A {\n    String s = "List";\n}\n'
        self.assertEqual(
            self.judged("import java.util.List;", body=body), [(4, 1)]
        )


class TheImp003Rule(unittest.TestCase):
    def judged(self, *lines):
        return judge(imports.Imp003, file_with(*lines))

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(imports.Imp003, imports.RULES)

    def test_the_copy_after_the_first_is_found(self):
        lines = ("import java.util.List;", "import java.util.List;")
        self.assertEqual(self.judged(*lines), [(5, 1)])

    def test_a_java_lang_type_is_found(self):
        self.assertEqual(self.judged("import java.lang.String;"), [(4, 1)])

    def test_an_own_package_type_is_found(self):
        self.assertEqual(self.judged("import com.example.Other;"), [(4, 1)])

    def test_a_static_member_of_java_lang_is_not_found(self):
        self.assertEqual(self.judged("import static java.lang.Math.max;"), [])

    def test_a_nested_own_package_type_is_not_found(self):
        self.assertEqual(self.judged("import com.example.Other.Inner;"), [])

    def test_a_file_with_no_package_has_no_own_package_import(self):
        text = "import Other;\nclass A {\n}\n"
        self.assertEqual(judge(imports.Imp003, text), [])


class TheImp004Rule(unittest.TestCase):
    def judged(self, *lines):
        return judge(imports.Imp004, file_with(*lines))

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(imports.Imp004, imports.RULES)

    def test_two_blocks_in_order_pass(self):
        lines = ("import a.B;", "", "import static a.B.c;")
        self.assertEqual(self.judged(*lines), [])

    def test_static_first_fails_at_the_ordinary_import(self):
        lines = ("import static a.B.c;", "", "import a.B;")
        self.assertEqual(self.judged(*lines), [(6, 1)])

    def test_no_blank_between_the_blocks_fails_at_the_static_import(self):
        lines = ("import a.B;", "import static a.B.c;")
        self.assertEqual(self.judged(*lines), [(5, 1)])

    def test_two_faults_give_one_finding(self):
        lines = ("import a.C;", "", "import a.B;", "import static a.B.c;")
        self.assertEqual(self.judged(*lines), [(6, 1)])

    def test_a_comment_line_is_allowed_inside_a_block(self):
        lines = ("import a.B;", "// note", "import a.C;")
        self.assertEqual(self.judged(*lines), [])

    def test_upper_case_sorts_before_lower_case(self):
        self.assertEqual(self.judged("import a.B;", "import a.a;"), [])
        self.assertEqual(self.judged("import a.a;", "import a.B;"), [(5, 1)])


class TheImp005Rule(unittest.TestCase):
    def judged(self, *lines):
        return judge(imports.Imp005, file_with(*lines))

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(imports.Imp005, imports.RULES)

    def test_each_internal_prefix_is_found(self):
        lines = (
            "import sun.misc.Unsafe;",
            "import com.sun.net.Thing;",
            "import jdk.internal.misc.Thing;",
        )
        self.assertEqual(self.judged(*lines), [(4, 1), (5, 1), (6, 1)])

    def test_a_static_and_a_wildcard_import_are_found(self):
        lines = ("import static sun.misc.Unsafe.x;", "import sun.misc.*;")
        self.assertEqual(self.judged(*lines), [(4, 1), (5, 1)])

    def test_a_prefix_alone_is_not_a_package_of_it(self):
        lines = (
            "import sun.Thing;",
            "import com.sun.Thing;",
            "import jdk.internal.Thing;",
        )
        self.assertEqual(len(self.judged(*lines)), 3)
        self.assertEqual(
            self.judged("import com.sun;", "import jdk.internal;"), []
        )

    def test_look_alikes_are_not_found(self):
        lines = (
            "import sunrise.Thing;",
            "import a.sun.Thing;",
            "import com.sunny.Thing;",
            "import jdk.internals.Thing;",
            "import jdk.jfr.Thing;",
        )
        self.assertEqual(self.judged(*lines), [])


class TheFamily(unittest.TestCase):
    def test_a_test_file_and_a_file_with_no_kind_are_judged(self):
        text = file_with("import java.util.*;")
        self.assertEqual(judge(imports.Imp001, text, kind="test"), [(4, 1)])
        self.assertEqual(judge(imports.Imp001, text, kind=None), [(3, 1)])
