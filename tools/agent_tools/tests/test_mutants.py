# python-kind: test
"""Tests of mutants: which breaks are listed for a rule."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import mutants

RULE = "PYT-X-001"
HEAD = 'class One:\n    rule_id = "PYT-X-001"\n\n    def check(self, x):\n'


def _call(source: str) -> tuple[int, dict[str, list[object]], str]:
    out, err = io.StringIO(), io.StringIO()
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "module.py"
        path.write_text(source, encoding="utf-8")
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = mutants.main([str(path), RULE])
    text = out.getvalue()
    return code, json.loads(text) if text else {}, err.getvalue()


def _breaks(body: str) -> list[tuple[str, str]]:
    report = _call(HEAD + body)[1]
    return [(one["before"], one["after"]) for one in report["mutants"]]


class TheBreaks(unittest.TestCase):
    def test_each_comparison_is_swapped(self):
        for before, after in [("<", "<="), ("<=", "<"), (">", ">="),
                              (">=", ">"), ("==", "!="), ("!=", "=="),
                              ("in", "not in"), ("not in", "in"),
                              ("is", "is not"), ("is not", "is")]:
            found = _breaks(f"        return x {before} y\n")
            self.assertEqual(found, [(f"x {before} y", f"(x {after} y)")])

    def test_each_link_of_a_chain_is_swapped_alone(self):
        self.assertEqual(_breaks("        return a < b < c\n"), [
            ("a < b < c", "(a < b <= c)"), ("a < b < c", "(a <= b < c)"),
        ])

    def test_a_whole_number_is_raised(self):
        self.assertEqual(_breaks("        return 79\n"), [("79", "80")])

    def test_other_constants_are_left(self):
        self.assertEqual(_breaks("        return 'a', True, 1.5, None\n"), [])

    def test_and_becomes_or(self):
        self.assertEqual(_breaks("        return a and b\n"),
                         [("a and b", "(a or b)")])

    def test_or_becomes_and(self):
        self.assertEqual(_breaks("        return a or b\n"),
                         [("a or b", "(a and b)")])

    def test_a_condition_is_negated(self):
        self.assertEqual(_breaks("        if x:\n            y()\n"),
                         [("x", "(not (x))")])

    def test_a_conditional_expression_is_negated(self):
        self.assertEqual(_breaks("        return a if x else b\n"),
                         [("x", "(not (x))")])

    def test_an_early_jump_is_removed_from_either_side(self):
        body = ("        for y in x:\n            if y:\n"
                "                break\n            else:\n"
                "                continue\n        return\n")
        self.assertEqual(
            _breaks(body),
            [("y", "(not (y))"), ("break", "pass"), ("continue", "pass")],
        )

    def test_an_f_string_is_left_alone(self):
        self.assertEqual(_breaks("        return f'{x < 3}'\n"), [])

    def test_a_break_that_would_not_parse_is_dropped(self):
        with mock.patch.object(mutants, "_expression", return_value="("):
            self.assertEqual(_breaks("        return x < y\n"), [])

    def test_positions_are_bytes(self):
        found = _call(HEAD + "        return 'é', 7\n")[1]["mutants"]
        span = (HEAD + "        return 'é', ").encode()
        self.assertEqual(found[0]["start"], len(span))


class WhatBelongsToTheRule(unittest.TestCase):
    def test_a_helper_and_a_constant_it_uses_are_included(self):
        source = (
            "LIMIT = 79\nWIDE: int = 7\nUNUSED = 3\n\n"
            "def helper(x):\n    return x > WIDE\n\n"
            + HEAD + "        return helper(x) or LIMIT\n"
        )
        report = _call(source)[1]
        self.assertEqual(
            sorted(
                one["before"] for one in report["mutants"]
            ),
            ["7", "79", "helper(x) or LIMIT", "x > WIDE"],
        )

    def test_another_rules_class_is_not(self):
        source = (
            'class Two:\n    rule_id = "PYT-X-002"\n    limit = 5\n\n'
            + HEAD + "        return Two\n"
        )
        self.assertEqual(_call(source)[1]["mutants"], [])

    def test_the_line_ranges_of_what_was_included(self):
        source = (
            "def helper(x):\n    return Plain, os\n\n"
            "class Plain:\n    def other(self):\n        return\n\n"
            "import os\n"
            + HEAD + "        return helper(x), helper(x)\n"
        )
        self.assertEqual(
            _call(source)[1]["definitions"], [[1, 2], [4, 6], [9, 13]]
        )

    def test_a_module_without_the_rule(self):
        code, _, err = _call("x = 1\n")
        self.assertEqual(code, 2)
        self.assertIn(f"no class for {RULE}", err)


class AsAProgram(unittest.TestCase):
    def test_it_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["mutants", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(mutants.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
