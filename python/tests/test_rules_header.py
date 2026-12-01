# python-kind: test
"""The header rules R4-4: HDR-001 to HDR-005."""

import unittest

from pythoncheck import literals, standard
from pythoncheck.rules import base, header
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

SHEBANG = "#!/usr/bin/env python3\n"
SCRIPT = SHEBANG + "# python-kind: script\n"
LIB = "# python-kind: library\n"
TEST = "# python-kind: test\n"
SECRET = "q9z7-VALUE-4411"


def _source_of(data: bytes | str) -> Source:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, data: bytes | str) -> list[object]:
    return [(item.line, item.column)
            for item in rule.check(_source_of(data)).findings]


class TheShebangRule(unittest.TestCase):
    rule = header.Shebang()

    def test_each_profile_has_its_own_words(self):
        details = {
            "script": self.rule.check(_source_of("# python-kind: script\n")),
            "library": self.rule.check(_source_of(SHEBANG + LIB)),
            "none": self.rule.check(_source_of("#!/bin/sh\nx = 1\n")),
        }
        self.assertEqual(
            {k: value.findings[0].detail for k, value in details.items()},
            {"script": "the first line of a script is not exactly "
                       "`#!/usr/bin/env python3`",
             "library": "a library or test has a shebang line",
             "none": "the shebang is not exactly `#!/usr/bin/env python3`"},
        )

    def test_an_empty_file_is_judged_by_its_profile(self):
        outcome = self.rule.check(_source_of(b""))
        self.assertEqual(outcome, base.Outcome(True, ()))

    def test_a_file_with_a_byte_order_mark_is_judged_after_it(self):
        data = b"\xef\xbb\xbf" + (SCRIPT + "x = 1\n").encode("utf-8")
        self.assertEqual(_positions(self.rule, data), [])

    def test_a_file_with_carriage_returns_is_judged_without_them(self):
        text = (SCRIPT + "x = 1\n").replace("\n", "\r\n")
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_file_that_does_not_parse_is_still_judged(self):
        self.assertEqual(_positions(self.rule, LIB + "def (:\n"), [])
        self.assertEqual(_positions(self.rule, SHEBANG + LIB + "def (:\n"),
                         [(1, 1)])

    def test_a_file_that_is_not_text_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff")).applicable)


class TheFirstStatementRule(unittest.TestCase):
    rule = header.DocstringFirst()

    def test_a_test_and_a_file_with_no_profile_are_not_judged(self):
        for head in (TEST, ""):
            outcome = self.rule.check(_source_of(head + "x = 1\n"))
            self.assertFalse(outcome.applicable)

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(LIB + "def (:\n"))
                         .applicable)

    def test_the_position_is_the_first_statement(self):
        text = LIB + "# note\n\n  \nx = 1\n"
        self.assertEqual(_positions(self.rule, text), [(5, 1)])

    def test_a_multi_line_docstring_is_a_docstring(self):
        text = LIB + '"""Do a thing.\n\nMore.\n"""\n'
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_single_quoted_docstring_is_a_docstring(self):
        self.assertEqual(_positions(self.rule, LIB + "'Do a thing.'\n"), [])


class TheSummaryRule(unittest.TestCase):
    rule = header.SummarySentence()

    def test_no_docstring_is_not_applicable(self):
        self.assertFalse(self.rule.check(_source_of(LIB + "x = 1\n"))
                         .applicable)

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(LIB + "def (:\n"))
                         .applicable)

    def test_the_words_do_not_quote_the_docstring(self):
        text = LIB + f'"""{SECRET}"""\n'
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)

    def test_a_docstring_with_leading_space_is_judged_by_its_text(self):
        self.assertEqual(_positions(self.rule, LIB + '"""  Do a thing."""\n'),
                         [])


class TheSectionsRule(unittest.TestCase):
    rule = header.DocstringSections()
    sections = "\n\nUsage:\n    a FILE\n\nExit codes:\n    0  done.\n"

    def test_sections_that_are_indented_are_cleaned_first(self):
        text = SCRIPT + '"""Do a thing.' + self.sections.replace(
            "\n", "\n    ") + '\n    """\n'
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_details_say_which_section_is_missing(self):
        text = SCRIPT + '"""Do a thing."""\n'
        details = [item.detail for item in self.rule.check(_source_of(text))
                   .findings]
        self.assertEqual(details, ["the docstring has no `Usage:` section",
                                   "the docstring has no `Exit codes:` "
                                   "section"])

    def test_the_order_is_judged_only_when_both_are_there(self):
        text = SCRIPT + ('"""Do a thing.\n\nExit codes:\n    0  done.\n\n'
                         'Usage:\n    a\n"""\n')
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertEqual(found.detail,
                         "`Usage:` must come before `Exit codes:`")

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(SCRIPT + "def (:\n"))
                         .applicable)


class TheSuppressionRule(unittest.TestCase):
    rule = header.NoSuppressions()

    def test_a_file_with_no_tokens_is_not_judged(self):
        for data in (b"\xff", (LIB + 'x = t"a"  # noqa\n').encode("utf-8")):
            self.assertFalse(self.rule.check(_source_of(data)).applicable)

    def test_a_file_that_does_not_parse_is_still_judged(self):
        text = LIB + "x = = 1  # noqa\n"
        self.assertEqual(_positions(self.rule, text), [(2, 10)])

    def test_the_column_is_a_character_column(self):
        text = LIB + 's = "éé"  # noqa\n'
        self.assertEqual(_positions(self.rule, text), [(2, 11)])

    def test_every_marker_of_the_standard_is_found(self):
        for marker in standard.SUPPRESSIONS:
            comment = "# " + marker.replace(":", ": ")
            with self.subTest(marker=marker):
                self.assertEqual(
                    _positions(self.rule, LIB + f"x = 1  {comment}\n"),
                    [(2, 8)])

    def test_the_words_do_not_quote_the_comment(self):
        text = LIB + f"x = 1  # noqa {SECRET}\n"
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)

    def test_a_docstring_is_not_a_comment(self):
        text = LIB + '"""Do a thing # noqa."""\n'
        self.assertEqual(_positions(self.rule, text), [])


class TheSummaryFact(unittest.TestCase):
    def test_a_summary_is_one_sentence_with_a_full_stop(self):
        for line in ("Do a thing.", "  Do a thing.  ", "Read 1.2 files.",
                     "Wrap os.path.", "Do a thing...", "A."):
            with self.subTest(line=line):
                self.assertTrue(literals.is_summary(line))

    def test_anything_else_is_not(self):
        for line in ("", "   ", "Do a thing", "Do a thing?", "A. B.",
                     "Do a. thing.", "Do a thing!", "Do a thing.\tMore."):
            with self.subTest(line=line):
                self.assertFalse(literals.is_summary(line))


class TheFamily(unittest.TestCase):
    def test_the_rules_apply_to_the_profiles_of_the_standard(self):
        profiles = {cls.rule_id[-3:]: cls.profiles for cls in header.RULES}
        self.assertEqual(
            profiles,
            {"001": ("S", "L", "T"), "002": ("S", "L"),
             "003": ("S", "L", "T"), "004": ("S",),
             "005": ("S", "L", "T")},
        )
