# python-kind: test
"""Test that every rule judges the smallest inputs without error.

Every rule judges the smallest inputs without an error: an empty file
and a file with only a comment.

Several rules return early on a file with no statements. Nothing else in
the suite reaches those returns, so this test runs each rule on the two
smallest inputs and requires an outcome, never an exception (decision
027, coverage).
"""
import unittest

from bashcheck.rules.base import Outcome
from bashcheck.rules.registry import RULE_CLASSES
from tests.helpers import run_rule


class EveryRuleJudgesTheSmallestScripts(unittest.TestCase):
    def test_an_empty_file_and_a_comment_only_file_give_an_outcome(self):
        for rule in RULE_CLASSES:
            for text in ("", "#!/bin/bash\n"):
                with self.subTest(rule=rule.rule_id, text=text):
                    self.assertIsInstance(run_rule(rule, text), Outcome)
