# python-kind: test
"""Prove that no rule fails inside, whatever follows a statement.

An internal error is not a verdict (PRD F4, section 11). The first
cases are the defect found on 9 December 2026: BSH-ERR-004 read the
assignments of the statement after a `mktemp` and failed when that
statement was compound.
"""
import unittest

from bashcheck.config import Thresholds
from bashcheck.rules.registry import RULE_CLASSES
from tests.helpers import run_rule, source

BY_ID = {rule.rule_id: rule for rule in RULE_CLASSES}

COMPOUND_FOLLOWERS = {
    "for": 'for item in a b; do\n  echo "${item}"\ndone\n',
    "c-style-for": 'for ((i = 0; i < 2; i++)); do\n  echo "${i}"\ndone\n',
    "while": "while false; do\n  :\ndone\n",
    "until": "until true; do\n  :\ndone\n",
    "if": "if true; then\n  :\nfi\n",
    "case": 'case "${1}" in\n  a) : ;;\nesac\n',
    "group": "{\n  :\n}\n",
    "subshell": "(\n  :\n)\n",
    "function": "run() {\n  :\n}\n",
    "double-bracket": "[[ -n x ]]\n",
    "arithmetic": "((1 + 1))\n",
    "pipeline": "true | cat\n",
    "and-or": "true && true\n",
}

OTHER_STATEMENTS = {
    "simple": "echo hi\n",
    "assign": "x=1\n",
    "assign-substitution": 'x="$(date)"\n',
    "mktemp": 'x="$(mktemp)"\n',
    "local": "local y\n",
    "declare": "declare -a arr\n",
    "readonly": "readonly Z=1\n",
    "export": "export Q=1\n",
    "array": "arr=(a b)\n",
    "append": 'CLEANUP_PATHS+=("${x}")\n',
    "trap": "trap cleanup EXIT\n",
    "redirect": "echo hi >f\n",
    "heredoc": "cat <<EOF\nhi\nEOF\n",
    "source": 'source "${D}x.sh"\n',
    "read": "read -r line\n",
    "return": "return 0\n",
    "comment": "# note\n",
    "blank": "\n",
    "negation": "! true\n",
    "background": "sleep 1 &\n",
    "wait": "wait\n",
    "select": "select s in a b; do break; done\n",
    "prefix-assignment": "A=1 B=2 env\n",
    "line-continuation": "echo a \\\n  b\n",
}

STATEMENTS = {**COMPOUND_FOLLOWERS, **OTHER_STATEMENTS}

HEADER = """#!/usr/bin/env bash
# script-kind: executable
# Purpose: Sweep.
# Usage: sweep.sh
# Requires: cat
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

shopt -s inherit_errexit

readonly SCRIPT_NAME="${0##*/}"
readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"

source "${SCRIPT_DIR}runtime.sh"

"""


def indented(text):
    """Indent a block of statements by two spaces.

    Args:
        text: The statements.

    Returns:
        The indented statements.
    """
    return "".join(
        f"  {line}\n" if line else "\n" for line in text.splitlines()
    )


CONTEXTS = {
    "top-level": lambda text: text,
    "function-body": lambda text: f"f() {{\n{indented(text)}}}\n",
    "if-body": lambda text: f"if true; then\n{indented(text)}fi\n",
}


def pair_walk(count):
    """Walk through every ordered pair of `count` items exactly once.

    This is an Eulerian circuit of the complete directed graph with a
    loop on each node (Hierholzer's method), so each statement kind is
    followed by each kind once, in far fewer scripts than one per pair.

    Args:
        count: The number of items.

    Returns:
        The indexes of the items in order; each pair of them is
        adjacent once.
    """
    unused = [0] * count
    stack = [0]
    walk = []
    while stack:
        here = stack[-1]
        if unused[here] < count:
            stack.append(unused[here])
            unused[here] += 1
        else:
            walk.append(stack.pop())
    return walk[::-1]


def bodies():
    """Give the statements of each script of the sweep.

    Each statement kind alone, and chunks of a walk in which each kind
    is followed once by each kind.

    Returns:
        The bodies.
    """
    names = list(STATEMENTS)
    walk = pair_walk(len(names))
    step = len(names)
    sequences = [
        walk[start : start + step + 1]
        for start in range(0, len(walk), step)
    ]
    sequences += [[position] for position, _ in enumerate(names)]
    return ["".join(STATEMENTS[names[i]] for i in seq) for seq in sequences]


def failures(context):
    """Run every rule on every script of the sweep.

    Args:
        context: The name of the place the statements are written in.

    Returns:
        The rule and the error of each rule that failed, with the body.
    """
    found = []
    for body in bodies():
        script = source(HEADER + CONTEXTS[context](body))
        for rule in RULE_CLASSES:
            try:
                rule().check(script, Thresholds())
            except Exception as error:  # the test reports it
                found.append((rule.rule_id, repr(error), body))
    return found


class TheWalkHoldsEveryPair(unittest.TestCase):
    """The walk through the statement kinds misses no pair."""

    def test_the_walk_holds_every_pair_once(self):
        count = len(STATEMENTS)
        walk = pair_walk(count)
        pairs = [
            (walk[index], following)
            for index, following in enumerate(walk[1:])
        ]
        self.assertEqual(len(pairs), count * count)
        self.assertEqual(len(set(pairs)), count * count)


class NoRuleFailsAtTheTopLevel(unittest.TestCase):
    """No rule raises an error on statements at the top of a script."""

    def test_every_pair_of_statements(self):
        self.assertEqual(failures("top-level"), [])


class NoRuleFailsInAFunctionBody(unittest.TestCase):
    """No rule raises an error on statements in a function body."""

    def test_every_pair_of_statements(self):
        self.assertEqual(failures("function-body"), [])


class NoRuleFailsInAnIfBody(unittest.TestCase):
    """No rule raises an error on statements in the body of an if."""

    def test_every_pair_of_statements(self):
        self.assertEqual(failures("if-body"), [])


class TemporaryFileFollowedByCompound(unittest.TestCase):
    """BSH-ERR-004 gives a verdict whatever follows the `mktemp`."""

    def test_an_unmarked_result_followed_by_a_compound_is_reported(self):
        for name, follower in COMPOUND_FOLLOWERS.items():
            with self.subTest(follower=name):
                text = 't="$(mktemp)"\n' + follower
                outcome = run_rule(BY_ID["BSH-ERR-004"], text)
                self.assertTrue(outcome.applicable)
                lines = [found.line for found in outcome.findings]
                self.assertEqual(lines, [1])

    def test_a_marked_result_followed_by_a_compound_is_accepted(self):
        for name, follower in COMPOUND_FOLLOWERS.items():
            with self.subTest(follower=name):
                marked = 't="$(mktemp)"\nCLEANUP_PATHS+=("${t}")\n'
                text = marked + follower
                outcome = run_rule(BY_ID["BSH-ERR-004"], text)
                self.assertEqual(outcome.findings, [])

    def test_a_compound_as_the_next_statement_inside_a_block(self):
        text = 'if x; then\n  t="$(mktemp)"\n  if y; then\n    :\n  fi\nfi\n'
        outcome = run_rule(BY_ID["BSH-ERR-004"], text)
        self.assertEqual([found.line for found in outcome.findings], [2])
