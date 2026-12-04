# python-kind: test
"""Runs of statements that repeat, and how they are grouped."""

import unittest

from survey import duplicates
from survey.duplicates import Thresholds
from survey.tests.helpers import Folder, lines_of

SMALL = Thresholds(min_lines=3, min_nodes=10)
BODY = lines_of(
    "def {name}(items):",
    "    total = 0",
    "    for item in items:",
    "        total = total + item * {value}",
    "    {call}(total)",
    "    return total",
)


def function(name: str, value: int = 2, call: str = "print") -> str:
    """Write a function of the shape every test repeats.

    Args:
        name: The name of the function.
        value: The number each item is multiplied by.
        call: The function the total is passed to.

    Returns:
        The source of the function.
    """
    return BODY.format(name=name, value=value, call=call)


class TheGroups(unittest.TestCase):
    def setUp(self):
        self.folder = Folder()
        self.addCleanup(self.folder.close)

    def groups(
        self, sources: dict[str, str], limits: Thresholds = SMALL
    ) -> list[duplicates.Group]:
        """Write sources and find their repeated runs.

        Args:
            sources: The text of each path.
            limits: The smallest run that counts.

        Returns:
            The groups.
        """
        for path, source in sources.items():
            self.folder.write(path, source)
        names = sorted({path.split("/")[0] for path in sources})
        return duplicates.find(self.folder.load(names), limits)

    def test_a_function_in_two_packages_is_one_group(self):
        found = self.groups({
            "one/a.py": function("first"),
            "two/b.py": function("second"),
        })
        self.assertEqual(len(found), 1)
        group = found[0]
        self.assertEqual((group.kind, group.scope), ("names differ", "across"))
        places = [(item.path, item.first, item.last) for item in group.spans]
        self.assertEqual(places, [("one/a.py", 1, 6), ("two/b.py", 1, 6)])

    def test_the_kind_says_how_the_places_differ(self):
        cases = {
            "identical": function("first"),
            "values differ": function("first", value=3),
            "calls differ": function("first", call="log"),
        }
        for kind, other in cases.items():
            with self.subTest(kind=kind):
                found = self.groups(
                    {"one/a.py": function("first"), "one/b.py": other}
                )
                self.assertEqual(found[0].kind, kind)
                self.assertEqual(found[0].scope, "package")

    def test_two_places_in_one_file_have_the_file_scope(self):
        source = function("first") + "\n\n" + function("second")
        found = self.groups({"one/a.py": source})
        self.assertEqual(found[0].scope, "file")

    def test_a_run_below_the_thresholds_is_not_reported(self):
        sources = {"one/a.py": function("first"), "two/b.py": function("x")}
        self.assertEqual(self.groups(sources, Thresholds()), [])

    def test_a_file_that_does_not_parse_is_skipped(self):
        found = self.groups({
            "one/a.py": function("first"),
            "one/b.py": function("second"),
            "one/c.py": "def (\n",
        })
        self.assertEqual(len(found), 1)

    def test_too_few_nodes_is_not_reported(self):
        sources = {"one/a.py": function("first"), "two/b.py": function("x")}
        limits = Thresholds(min_lines=3, min_nodes=500)
        self.assertEqual(self.groups(sources, limits), [])

    def test_the_parts_of_a_repeated_run_are_not_reported_again(self):
        found = self.groups({
            "one/a.py": function("first") + "x = 1\n",
            "two/b.py": function("second") + "x = 1\n",
        })
        self.assertEqual(len(found), 1)

    def test_a_large_single_statement_is_found(self):
        loop = lines_of(
            "for item in items:",
            "    total = total + item",
            "    count = count + 1",
            "    print(total, count)",
        )
        found = self.groups({
            "one/a.py": "a = 1\n" + loop,
            "two/b.py": "b = []\n" + loop,
        })
        self.assertEqual([item.first for item in found[0].spans], [2, 2])

    def test_a_run_repeated_in_one_list_does_not_overlap(self):
        step = lines_of(
            "total = total + compute(item, 1, 2)",
            "count = count + compute(item, 3, 4)",
        )
        found = self.groups({"one/a.py": step * 4})
        for group in found:
            spans = sorted((item.first, item.last) for item in group.spans)
            for before, after in zip(spans, spans[1:], strict=False):
                self.assertLess(before[1], after[0])

    def test_a_group_partly_inside_a_larger_one_is_kept(self):
        inner = lines_of(
            "    total = total + item * 2",
            "    count = count + item * 3",
            "    print(total, count, item)",
        )
        outer = "def first(items):\n" + inner + "    return total\n"
        found = self.groups({
            "one/a.py": outer,
            "two/b.py": outer.replace("first", "second"),
            "three/c.py": "def third(items):\n" + inner + "    x = 1\n",
        })
        self.assertEqual(len(found), 2)


class TheShapes(unittest.TestCase):
    def test_a_shape_whose_places_all_overlap_is_no_group(self):
        run = duplicates.Run(None, [], ("a", "a", "a"), (1, 1, 1))
        members = [duplicates.Place(0, 0, 2), duplicates.Place(0, 1, 2)]
        found = duplicates.make_groups([run], {"shape": members})
        self.assertEqual(found, [])


class TheGrowth(unittest.TestCase):
    def test_a_start_after_alike_statements_is_not_grown(self):
        run = duplicates.Run(None, [], ("a", "b", "c"), (1, 1, 1))
        other = duplicates.Run(None, [], ("a", "b", "c"), (1, 1, 1))
        self.assertEqual(duplicates.grow([run, other], (0, 1), (1, 1)), 0)
        self.assertEqual(duplicates.grow([run, other], (0, 0), (1, 0)), 3)

    def test_a_run_in_one_list_stops_before_its_copy(self):
        run = duplicates.Run(None, [], ("a", "a", "a", "a"), (1, 1, 1, 1))
        self.assertEqual(duplicates.grow([run], (0, 0), (0, 1)), 1)
