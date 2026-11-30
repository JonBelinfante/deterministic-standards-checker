# python-kind: test
"""The control-flow rules R9-1 to R9-3: FLOW-001 to FLOW-015."""

import unittest

from pythoncheck.rules import flow
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryFlowRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in flow.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in flow.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_every_rule_applies_to_every_profile(self):
        for cls in flow.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"), cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in flow.RULES],
            ["001", "002", "003", "004", "005", "006", "007", "008", "009",
             "010", "011", "012", "013", "014", "015"])


class TheBranchRules(unittest.TestCase):
    def test_an_if_chain_nested_in_another_is_judged_on_its_own(self):
        chain = "".join(
            f"        {'if' if i == 0 else 'elif'} name == {i}:\n"
            "            pass\n" for i in range(4))
        text = LIB + "def func(name, other):\n    if other:\n" + chain
        self.assertEqual(_positions(flow.SwitchBecomesMatch(), text),
                         [(4, 9)])

    def test_an_if_whose_test_is_a_call_is_not_a_switch(self):
        text = LIB + "if f():\n    pass\n" * 4
        self.assertEqual(_positions(flow.SwitchBecomesMatch(), text), [])

    def test_a_compare_of_many_operators_is_not_a_switch(self):
        text = (LIB + "if 1 < a < 2:\n    pass\nelif 1 < a < 3:\n    pass\n"
                "elif 1 < a < 4:\n    pass\nelif 1 < a < 5:\n    pass\n")
        self.assertEqual(_positions(flow.SwitchBecomesMatch(), text), [])

    def test_a_compare_not_with_equality_is_not_a_switch(self):
        text = LIB + "".join(
            f"{'if' if i == 0 else 'elif'} name != {i}:\n    pass\n"
            for i in range(4))
        self.assertEqual(_positions(flow.SwitchBecomesMatch(), text), [])


class TheLoopRules(unittest.TestCase):
    def test_while_true_written_as_a_comparison_is_not_judged(self):
        text = LIB + "while 1 == 1:\n    pass\n"
        self.assertEqual(_positions(flow.ForeverLoopsBreak(), text), [])

    def test_while_zero_and_false_are_not_forever(self):
        text = LIB + "while 0:\n    pass\nwhile False:\n    pass\n"
        self.assertEqual(_positions(flow.ForeverLoopsBreak(), text), [])


class TheReturnRules(unittest.TestCase):
    def test_a_pair_of_returns_in_an_else_block(self):
        text = (LIB + "def func(a, b):\n    if b:\n        pass\n    else:\n"
                "        if a:\n            return True\n"
                "        return False\n")
        self.assertEqual(_positions(flow.ReturnTheCondition(), text),
                         [(6, 9)])

    def test_an_if_else_with_two_statements_is_not_a_pair(self):
        text = (LIB + "def func(a):\n    if a:\n        return True\n"
                "    else:\n        print(a)\n        return False\n")
        self.assertEqual(_positions(flow.ReturnTheCondition(), text), [])

    def test_a_last_if_with_no_following_statement_is_not_a_pair(self):
        text = LIB + "def func(a):\n    if a:\n        return True\n"
        self.assertEqual(_positions(flow.ReturnTheCondition(), text), [])

    def test_a_return_of_a_number_is_not_a_boolean(self):
        text = (LIB + "def func(a):\n    if a:\n        return 1\n"
                "    return 0\n")
        self.assertEqual(_positions(flow.ReturnTheCondition(), text), [])

    def test_a_pointless_return_in_a_generator_is_still_found(self):
        text = LIB + "def func():\n    yield 1\n    return\n"
        self.assertEqual(_positions(flow.NoPointlessReturn(), text),
                         [(4, 5)])


class TheStatementRules(unittest.TestCase):
    def test_the_docstring_of_a_class_and_a_module_is_not_useless(self):
        text = '"""Doc."""\n\n\nclass Holder:\n    """Doc."""\n'
        self.assertEqual(
            _positions(flow.NoUselessStatements(), LIB + text), [])

    def test_a_subscript_statement_is_not_judged(self):
        text = LIB + "values = [1]\nvalues[0]\n"
        self.assertEqual(_positions(flow.NoUselessStatements(), text), [])

    def test_a_loop_that_appends_in_a_function_is_found(self):
        text = (LIB + "def func(items):\n    result = []\n"
                "    for item in items:\n        result.append(item)\n")
        self.assertEqual(_positions(flow.LoopBecomesComprehension(), text),
                         [(4, 5)])
