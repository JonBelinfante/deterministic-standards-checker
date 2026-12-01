# python-kind: test
"""The comment rules R5-4: CMT-001 to CMT-004."""

import unittest

from pythoncheck.rules import comments
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"
SECRET = "q9z7-VALUE-4411"


def _source_of(data: bytes | str) -> Source:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, data: bytes | str) -> list[object]:
    return [(item.line, item.column)
            for item in rule.check(_source_of(data)).findings]


class EveryCommentRule(unittest.TestCase):
    def test_a_file_with_no_tokens_is_not_judged(self):
        for rule in (comments.NoCommentedOutCode(), comments.TodoForm(),
                     comments.NoCodingLine(), comments.CommentSpacing()):
            for data in (b"\xff", (LIB + 't = t"a"  # x = 1\n').encode()):
                with self.subTest(rule=rule.rule_id):
                    self.assertFalse(rule.check(_source_of(data)).applicable)

    def test_a_file_with_no_comment_has_no_finding(self):
        for rule in (comments.NoCommentedOutCode(), comments.TodoForm(),
                     comments.NoCodingLine(), comments.CommentSpacing()):
            outcome = rule.check(_source_of(LIB.replace("# ", "") + "x = 1\n"))
            self.assertEqual((outcome.applicable, outcome.findings),
                             (True, ()))


class TheCommentedOutCodeRule(unittest.TestCase):
    rule = comments.NoCommentedOutCode()

    def test_a_header_that_is_not_one_of_the_five_is_not_code(self):
        for text in ("# with x:", "# try:", "# else:", "# x:", "# match x:",
                     "# async def f():"):
            with self.subTest(text=text):
                self.assertEqual(_positions(self.rule, LIB + text + "\n"), [])

    def test_a_comment_in_a_file_that_does_not_parse_is_still_judged(self):
        text = LIB + "x = = 1\n# y = 2\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_the_words_do_not_quote_the_comment(self):
        text = LIB + f'# x = "{SECRET}"\n'
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)

    def test_a_comment_that_is_very_deep_is_not_an_error(self):
        text = LIB + "# " + "(" * 5000 + "\n# x = " + "[" * 300 + "\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_comment_with_a_warning_in_it_is_not_noisy(self):
        text = LIB + '# x = "\\d" is 1\n'
        self.assertEqual(_positions(self.rule, text), [(2, 1)])

    def test_the_position_counts_characters(self):
        text = LIB + 's = "é"  # x = 1\n'
        self.assertEqual(_positions(self.rule, text), [(2, 10)])


class TheTodoRule(unittest.TestCase):
    rule = comments.TodoForm()

    def test_the_words_say_which_fault(self):
        text = LIB + "# TODO: a\n# todo(ABC-1): a\n# TODO(ABC-1) a\n"
        details = [item.detail for item in self.rule.check(_source_of(text))
                   .findings]
        self.assertEqual(details, ["the note does not name a ticket",
                                   "the marker is not in capitals",
                                   "the note has no `: ` and text after the "
                                   "ticket"])

    def test_a_comment_with_only_a_marker_is_a_note_with_no_ticket(self):
        for marker in ("TODO", "FIXME", "XXX"):
            text = LIB + f"# {marker}\n"
            with self.subTest(marker=marker):
                self.assertEqual(_positions(self.rule, text), [(2, 1)])

    def test_the_ticket_form(self):
        for ticket in ("ABC-123", "A-1", "AB2-7", "X9Y-100"):
            self.assertTrue(comments.ticket_form(ticket), ticket)
        for ticket in ("", "abc-123", "ABC", "ABC-", "-1", "1-1", "ABC-1a",
                       "A_B-1", "ABC-١", "É-1", "AB-1-2"):
            self.assertFalse(comments.ticket_form(ticket), ticket)

    def test_the_words_do_not_quote_the_comment(self):
        text = LIB + f"# TODO {SECRET}\n"
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)


class TheCodingRule(unittest.TestCase):
    rule = comments.NoCodingLine()

    def test_line_1_is_read_too(self):
        self.assertEqual(_positions(self.rule, "# coding: utf-8\n"), [(1, 1)])

    def test_line_3_with_the_plain_form_is_not_read_by_python(self):
        text = "#!/usr/bin/env python3\n# python-kind: script\n# coding: x\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_marker_in_a_string_is_not_a_comment(self):
        self.assertEqual(
            _positions(self.rule, LIB + 'x = "# coding: x"\n'), []
        )

    def test_the_emacs_form_needs_the_word(self):
        text = LIB + "# -*- mode: python -*-\n"
        self.assertEqual(_positions(self.rule, text), [])


class TheSpacingRule(unittest.TestCase):
    rule = comments.CommentSpacing()

    def test_the_words_say_which_fault(self):
        text = LIB + "#a\nx = 1 # b\n"
        details = [item.detail for item in self.rule.check(_source_of(text))
                   .findings]
        self.assertEqual(
            details,
            ["a comment does not start with `# `",
             "an inline comment has fewer than two spaces before it"])

    def test_the_position_counts_characters(self):
        text = LIB + 's = "é" # b\n'
        self.assertEqual(_positions(self.rule, text), [(2, 9)])

    def test_a_comment_after_a_continuation_is_inline(self):
        text = LIB + "x = (1,  # a\n     2) # b\n"
        self.assertEqual(_positions(self.rule, text), [(3, 9)])


class TheFamily(unittest.TestCase):
    def test_every_rule_applies_to_every_profile(self):
        for cls in comments.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"))
        self.assertEqual([cls.rule_id[-3:] for cls in comments.RULES],
                         ["001", "002", "003", "004"])
