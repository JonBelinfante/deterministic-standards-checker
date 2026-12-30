# python-kind: test
"""The grammar matrix: each production has a case in and a case out.

`tests/data/jls-productions.txt` lists the productions by name. Each
one has an accepted and a refused snippet in
`tests/test_syntax_cases.py`; here each snippet is read through the one
entry point. A production in the file with no case, a case for no listed
production, or a test named in the file that does not exist fails.
"""

import inspect
from pathlib import Path
import unittest

from javacheck.syntax.parse import parse
from tests import test_syntax_grammar_declarations
from tests.test_syntax_cases import ROWS, WRAPS

PRODUCTIONS = Path(__file__).parent / "data" / "jls-productions.txt"
FLOOR = 200
BY_DESIGN = "ModuleDeclaration"


def listed():
    """The names and test ids of the file, no comments or blanks.

    Returns:
        A list of pairs: a production name and a dict of its test ids.
    """
    found = []
    for line in PRODUCTIONS.read_text(encoding="utf-8").split("\n"):
        if line and not line.startswith("#"):
            name, *ids = line.split(" ")
            found.append((name, dict(item.split("=", 1) for item in ids)))
    return found


def resolve(test_id, owners):
    """Find the test method an id names, or None.

    Args:
        test_id: The id, as `module.Owner.method`; the module name has
            no `test_syntax_` in front.
        owners: The test classes an id may name, by `module.Owner`.

    Returns:
        The method, or None when no listed class has it.
    """
    module, owner, method = test_id.split(".")
    named = owners.get(f"{module}.{owner}")
    return inspect.getattr_static(named, method, None)


def accepted_test(wrap, ok):
    """Make the test that reads a snippet the grammar accepts.

    Args:
        wrap: The name of the wrap the snippet goes into.
        ok: The snippet.

    Returns:
        A test method.
    """

    def accepted(self):
        result = parse(WRAPS[wrap].format(ok).encode("utf-8"))
        self.assertEqual((result.state, result.error), ("parsed", None), ok)

    return accepted


def refused_test(wrap, bad):
    """Make the test that reads a snippet the grammar refuses.

    Args:
        wrap: The name of the wrap the snippet goes into.
        bad: The snippet.

    Returns:
        A test method.
    """

    def refused(self):
        result = parse(WRAPS[wrap].format(bad).encode("utf-8"))
        self.assertEqual(
            (result.state, result.error.kind), ("not-parsed", "syntax"), bad
        )

    return refused


def matrix_methods():
    """The two tests of each row of the table, by test name.

    Returns:
        A dict from `test_accepted_NAME` and `test_refused_NAME` to the
        test method.
    """
    methods = {}
    for name, wrap, ok, bad in ROWS:
        methods[f"test_accepted_{name}"] = accepted_test(wrap, ok)
        methods[f"test_refused_{name}"] = refused_test(wrap, bad)
    return methods


def matrix_base():
    """The test case that holds the two tests of each row.

    Returns:
        A test case class with `test_accepted_NAME` and
        `test_refused_NAME` for each row of the table.
    """
    return type("MatrixRows", (unittest.TestCase,), matrix_methods())


class Matrix(matrix_base()):
    """An accepted and a refused test for each row of the table."""


TEST_OWNERS = {
    "grammar_matrix.Matrix": Matrix,
    "grammar_declarations.Modules": test_syntax_grammar_declarations.Modules,
}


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
                self.assertIsNotNone(resolve(ids["refused"], TEST_OWNERS))

    def test_every_production_but_the_refused_by_design_names_an_accepted_test(
        self,
    ):
        for name, ids in listed():
            with self.subTest(production=name):
                if name == BY_DESIGN:
                    self.assertNotIn("accepted", ids)
                else:
                    self.assertIsNotNone(
                        resolve(ids["accepted"], TEST_OWNERS)
                    )

    def test_a_snippet_is_an_accepted_case_or_a_refused_one_never_both(self):
        for name, _, ok, bad in ROWS:
            with self.subTest(production=name):
                self.assertNotEqual(ok, bad)

    def test_the_wraps_used_exist(self):
        self.assertLessEqual({row[1] for row in ROWS}, set(WRAPS))
