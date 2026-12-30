# python-kind: test
"""Tests of the rules in rules/filename.py."""

import unittest

from javacheck import config
from javacheck.rules import filename
from javacheck.sources import Source
from javacheck.syntax import parse

HEAD = "// java-kind: library\n"


def judge(rule, path, body, limits=None):
    """Judge the value.

    Args:
        rule: The rule.
        path: The path.
        body: The body.
        limits: The limits.

    Returns:
        The result.
    """
    data = (HEAD + body).encode("utf-8")
    return rule(limits).check(Source(path, data, parse.parse(data)))


def found(outcome):
    """Give the found.

    Args:
        outcome: The outcome.

    Returns:
        The result.
    """
    return [(item.line, item.column) for item in outcome.findings]


class TheStruct008Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(filename.Struct008, filename.RULES)

    def test_the_folders_of_the_path_do_not_matter(self):
        outcome = judge(filename.Struct008, "a/b/A.java", "class A { }\n")
        self.assertTrue(outcome.applicable)
        self.assertEqual(found(outcome), [])

    def test_a_different_name_fails_at_the_first_place(self):
        outcome = judge(filename.Struct008, "a/B.java", "class A { }\n")
        self.assertEqual(found(outcome), [(1, 1)])

    def test_the_suffix_is_part_of_the_comparison(self):
        outcome = judge(filename.Struct008, "A.javax", "class A { }\n")
        self.assertEqual(found(outcome), [(1, 1)])

    def test_a_file_name_ending_with_the_type_name_fails(self):
        outcome = judge(filename.Struct008, "MyA.java", "class A { }\n")
        self.assertEqual(found(outcome), [(1, 1)])

    def test_package_info_by_its_name_is_not_applicable(self):
        outcome = judge(
            filename.Struct008, "x/package-info.java", "class A { }\n"
        )
        self.assertFalse(outcome.applicable)

    def test_a_file_with_no_type_is_not_applicable(self):
        outcome = judge(filename.Struct008, "A.java", "package a;\n")
        self.assertFalse(outcome.applicable)

    def test_only_the_first_type_is_compared(self):
        body = "class A { }\nclass B { }\n"
        self.assertEqual(found(judge(filename.Struct008, "A.java", body)), [])
        self.assertEqual(
            found(judge(filename.Struct008, "B.java", body)), [(1, 1)]
        )

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        outcome = judge(filename.Struct008, "B.java", "class A {\n")
        self.assertFalse(outcome.applicable)


class TheStruct009Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(filename.Struct009, filename.RULES)

    def test_any_source_root_above_the_package_passes(self):
        body = "package a.b;\nclass A { }\n"
        for path in ("a/b/A.java", "src/main/java/a/b/A.java"):
            self.assertEqual(found(judge(filename.Struct009, path, body)), [])

    def test_a_file_at_the_root_fails(self):
        outcome = judge(
            filename.Struct009, "A.java", "package a;\nclass A { }\n"
        )
        self.assertEqual(found(outcome), [(1, 1)])

    def test_a_missing_leading_directory_fails(self):
        outcome = judge(
            filename.Struct009, "b/A.java", "package a.b;\nclass A { }\n"
        )
        self.assertEqual(found(outcome), [(1, 1)])

    def test_a_directory_must_equal_the_part_not_end_with_it(self):
        outcome = judge(
            filename.Struct009, "xa/A.java", "package a;\nclass A { }\n"
        )
        self.assertEqual(found(outcome), [(1, 1)])

    def test_the_file_name_is_not_a_directory(self):
        outcome = judge(
            filename.Struct009, "a.java", "package a;\nclass A { }\n"
        )
        self.assertEqual(found(outcome), [(1, 1)])

    def test_the_case_of_a_directory_matters(self):
        outcome = judge(
            filename.Struct009, "A/A.java", "package a;\nclass A { }\n"
        )
        self.assertEqual(found(outcome), [(1, 1)])

    def test_no_package_declaration_is_not_applicable(self):
        outcome = judge(filename.Struct009, "x/A.java", "class A { }\n")
        self.assertFalse(outcome.applicable)

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        outcome = judge(
            filename.Struct009, "x/A.java", "package a;\nclass A {\n"
        )
        self.assertFalse(outcome.applicable)


class TheStruct010Rule(unittest.TestCase):
    def lines(self, count, end="\n"):
        return "\n".join("// c" for _ in range(count - 1)) + "\n// c" + end

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(filename.Struct010, filename.RULES)

    def test_the_default_limit_is_500_lines_counting_the_head(self):
        at_limit = self.lines(499)
        self.assertEqual(
            found(judge(filename.Struct010, "A.java", at_limit)), []
        )
        beyond = self.lines(500)
        self.assertEqual(
            found(judge(filename.Struct010, "A.java", beyond)), [(1, 1)]
        )

    def test_a_last_line_with_no_line_end_counts(self):
        body = self.lines(500, end="")
        self.assertEqual(
            found(judge(filename.Struct010, "A.java", body)), [(1, 1)]
        )

    def test_a_final_line_end_does_not_start_a_line(self):
        body = self.lines(499, end="\n")
        self.assertEqual(found(judge(filename.Struct010, "A.java", body)), [])

    def test_cr_and_cr_lf_end_lines(self):
        body = "\r".join("// c" for _ in range(500))
        self.assertEqual(
            found(judge(filename.Struct010, "A.java", body)), [(1, 1)]
        )

    def test_the_limit_comes_from_the_thresholds(self):
        limits = config.Thresholds(max_file_lines=2)
        body = "// a\n// b\n"
        self.assertEqual(
            found(judge(filename.Struct010, "A.java", body, limits)), [(1, 1)]
        )
        self.assertEqual(
            found(judge(filename.Struct010, "A.java", "// a\n", limits)), []
        )

    def test_a_file_far_beyond_the_limit_gives_one_finding(self):
        body = self.lines(2000)
        self.assertEqual(
            len(judge(filename.Struct010, "A.java", body).findings), 1
        )

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        outcome = judge(filename.Struct010, "A.java", "class A {\n")
        self.assertFalse(outcome.applicable)
