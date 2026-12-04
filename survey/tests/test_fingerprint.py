# python-kind: test
"""Fingerprints at each level, and the lists of statements of a tree."""

import ast
import unittest

from survey import fingerprint
from survey.fingerprint import ALL, EXACT, NAMES, VALUES


def digest(source: str, level: str) -> str:
    """Give the digest of the statements of a source at one level.

    Args:
        source: The text of a file.
        level: One of the levels.

    Returns:
        The digest.
    """
    tree = ast.parse(source)
    return fingerprint.fingerprint(tree.body, level).digest


class TheLevels(unittest.TestCase):
    def equal_from(self, first: str, second: str) -> str:
        """Give the finest level at which two sources are alike.

        Args:
            first: One source.
            second: The other.

        Returns:
            The level, or `none`.
        """
        for level in fingerprint.LEVELS:
            if digest(first, level) == digest(second, level):
                return level
        return "none"

    def test_the_same_code_is_alike_exactly(self):
        source = "total = add(a, 1)\n"
        self.assertEqual(self.equal_from(source, source), EXACT)

    def test_other_values_are_alike_from_values(self):
        first, second = "x = f(1, 'a')\n", "x = f(2, 'b')\n"
        self.assertEqual(self.equal_from(first, second), VALUES)

    def test_other_names_are_alike_from_names(self):
        first, second = "x = f(y)\n", "z = f(w)\n"
        self.assertEqual(self.equal_from(first, second), NAMES)

    def test_another_called_function_is_alike_only_at_all(self):
        first, second = "x = f(y)\n", "x = g(y)\n"
        self.assertEqual(self.equal_from(first, second), ALL)

    def test_another_called_method_is_alike_only_at_all(self):
        first, second = "x.append(y)\n", "x.extend(y)\n"
        self.assertEqual(self.equal_from(first, second), ALL)

    def test_renaming_keeps_which_names_are_the_same(self):
        first, second = "x = y + y\n", "x = y + z\n"
        self.assertEqual(self.equal_from(first, second), "none")

    def test_another_shape_is_never_alike(self):
        first, second = "x = 1\n", "x += 1\n"
        self.assertEqual(self.equal_from(first, second), "none")

    def test_docstrings_are_left_out(self):
        first = 'def f():\n    """One."""\n    return 1\n'
        second = 'def f():\n    """Two."""\n    return 1\n'
        self.assertEqual(self.equal_from(first, second), EXACT)


class TheOtherFields(unittest.TestCase):
    def test_global_names_are_renamed(self):
        first = "def f():\n    global a\n    a = 1\n"
        second = "def f():\n    global b\n    b = 1\n"
        self.assertEqual(digest(first, NAMES), digest(second, NAMES))
        self.assertNotEqual(digest(first, EXACT), digest(second, EXACT))

    def test_a_missing_dict_key_is_kept(self):
        first, second = "x = {**a}\n", "x = {'k': a}\n"
        self.assertNotEqual(digest(first, ALL), digest(second, ALL))

    def test_an_import_level_is_kept(self):
        first, second = "from . import a\n", "from .. import a\n"
        self.assertNotEqual(digest(first, ALL), digest(second, ALL))

    def test_the_nodes_are_counted(self):
        tree = ast.parse("x = 1\n")
        found = fingerprint.fingerprint(tree.body, ALL)
        self.assertEqual(found.nodes, 3)


class TheStatementLists(unittest.TestCase):
    def test_every_body_else_and_finally_list_is_given(self):
        source = (
            "try:\n    a = 1\nexcept E:\n    b = 2\n"
            "else:\n    c = 3\nfinally:\n    d = 4\n"
        )
        found = list(fingerprint.statement_lists(ast.parse(source)))
        heads = sorted(statements[0].lineno for statements in found)
        self.assertEqual(heads, [1, 2, 4, 6, 8])

    def test_a_list_of_only_a_docstring_is_left_out(self):
        tree = ast.parse('"""Doc."""\n')
        self.assertEqual(list(fingerprint.statement_lists(tree)), [])

    def test_an_expression_body_is_not_a_list(self):
        tree = ast.parse("f = lambda: 1\n")
        self.assertEqual(len(list(fingerprint.statement_lists(tree))), 1)
