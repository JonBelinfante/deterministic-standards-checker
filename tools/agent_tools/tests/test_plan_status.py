# python-kind: test
"""Tests of plan.add_status."""

from __future__ import annotations

import unittest

from tools.agent_tools import plan

PLAN = """# A plan

| ID | Task | Depends on | Done when |
|---|---|---|---|
| A-1 | Write it | none | Written. |
| A-2 | Build it | A-1 | Built. |

## Status

| ID | Done |
|---|---|
| A-1 | 17 December 2026 |

After.
"""


class AddingARow(unittest.TestCase):
    """The row goes at the end of the status table."""

    def test_the_row_is_added_after_the_last_row(self):
        text = plan.add_status(PLAN, "A-2", "18 December 2026")
        self.assertIn(
            "| A-1 | 17 December 2026 |\n| A-2 | 18 December 2026 |\n\nAfter.",
            text,
        )

    def test_the_plan_then_reads_the_task_as_done(self):
        text = plan.add_status(PLAN, "A-2", "18 December 2026")
        self.assertEqual(plan.read(text).done, frozenset({"A-1", "A-2"}))

    def test_a_table_that_ends_the_file(self):
        text = plan.add_status(PLAN.split("\nAfter.")[0].rstrip("\n"),
                               "A-2", "x")
        self.assertTrue(text.endswith("| A-2 | x |"))

    def test_nothing_else_changes(self):
        text = plan.add_status(PLAN, "A-2", "x")
        self.assertEqual(text.replace("| A-2 | x |\n", ""), PLAN)

    def test_a_task_that_has_a_row(self):
        with self.assertRaises(ValueError) as caught:
            plan.add_status(PLAN, "A-1", "x")
        self.assertIn("already has a row", str(caught.exception))

    def test_a_plan_with_no_status_table(self):
        with self.assertRaises(ValueError) as caught:
            plan.add_status(PLAN.split("## Status")[0], "A-2", "x")
        self.assertIn("no status table", str(caught.exception))
