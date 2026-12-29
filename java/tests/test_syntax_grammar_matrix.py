# python-kind: test
"""The grammar matrix: each production has a case in and a case out.

`tests/data/jls-productions.txt` lists the productions by name. Each one
has an accepted and a refused snippet in `tests/syntax_cases.py`; here
each snippet is read through the one entry point. A production in the
file with no case, a case for no listed production, or a test named in
the file that does not exist fails.
"""

import importlib
from pathlib import Path
import unittest

from javacheck.syntax.parse import parse
from tests.syntax_cases import ROWS, WRAPS

PRODUCTIONS = Path(__file__).parent / "data" / "jls-productions.txt"
FLOOR = 200
BY_DESIGN = "ModuleDeclaration"


def listed():
    """The names and test ids of the file, no comments or blanks.

    Returns:
        The result.
    """
    found = []
    for line in PRODUCTIONS.read_text(encoding="utf-8").split("\n"):
        if line and not line.startswith("#"):
            name, *ids = line.split(" ")
            found.append((name, dict(item.split("=", 1) for item in ids)))
    return found


def resolve(test_id):
    """Find the test method an id names, or None.

    Args:
        test_id: The test id.

    Returns:
        The result.
    """
    module, owner, method = test_id.split(".")
    loaded = importlib.import_module(f"tests.test_syntax_{module}")
    return getattr(getattr(loaded, owner, None), method, None)


class Matrix(unittest.TestCase):
    """One accepted and one refused test for each row of the table."""


def make(name, wrap, ok, bad):
    """Make the value.

    Args:
        name: The name.
        wrap: The wrap.
        ok: The ok.
        bad: The bad.
    """

    def accepted(self):
        result = parse(WRAPS[wrap].format(ok).encode("utf-8"))
        self.assertEqual((result.state, result.error), ("parsed", None), ok)

    def refused(self):
        result = parse(WRAPS[wrap].format(bad).encode("utf-8"))
        self.assertEqual(
            (result.state, result.error.kind), ("not-parsed", "syntax"), bad
        )

    setattr(Matrix, f"test_accepted_{name}", accepted)
    setattr(Matrix, f"test_refused_{name}", refused)


for _row in ROWS:
    make(*_row)


class TheFile(unittest.TestCase):
    def test_it_lists_enough_productions(self):
        self.assertGreaterEqual(len(listed()), FLOOR)

    def test_no_name_twice(self):
        names = [name for name, _ in listed()]
        self.assertEqual(len(names), len(set(names)))

    def test_the_file_and_the_table_list_the_same_productions(self):
        by_file = {name for name, ids in listed() if "accepted" in ids}
        self.assertEqual(by_file, {row[0] for row in ROWS})

    def test_every_production_names_a_refused_test_that_exists(self):
        for name, ids in listed():
            with self.subTest(production=name):
                self.assertIsNotNone(resolve(ids["refused"]))

    def test_every_production_but_the_refused_by_design_names_an_accepted_test(
        self,
    ):
        for name, ids in listed():
            with self.subTest(production=name):
                if name == BY_DESIGN:
                    self.assertNotIn("accepted", ids)
                else:
                    self.assertIsNotNone(resolve(ids["accepted"]))

    def test_a_snippet_is_an_accepted_case_or_a_refused_one_never_both(self):
        for name, _, ok, bad in ROWS:
            with self.subTest(production=name):
                self.assertNotEqual(ok, bad)

    def test_the_wraps_used_exist(self):
        self.assertLessEqual({row[1] for row in ROWS}, set(WRAPS))
