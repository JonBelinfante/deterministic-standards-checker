# python-kind: test
"""Costly patterns in loops that the standard has no rule for yet."""

import unittest

from survey import candidates
from survey.tests.helpers import Folder, lines_of


class TheCandidates(unittest.TestCase):
    def setUp(self):
        self.folder = Folder()
        self.addCleanup(self.folder.close)

    def found(
        self, source: str, reported: frozenset[tuple[str, int]] | None = None
    ) -> list[tuple[str, int]]:
        """Write one file and find its candidates.

        Args:
            source: The text of `pkg/a.py`.
            reported: The places PYT-RE-003 reported, if any.

        Returns:
            The pattern and line of each candidate.
        """
        self.folder.write("pkg/a.py", source)
        modules = self.folder.load(["pkg"])
        return [
            (item.pattern, item.line)
            for item in candidates.find(modules, reported or frozenset())
        ]

    def test_membership_of_a_list_in_a_loop(self):
        source = lines_of(
            "names = [a for a in items]",
            "kept: list[str] = []",
            "for item in items:",
            "    if item in names or item not in kept:",
            "        pass",
        )
        self.assertEqual(self.found(source), [(candidates.MEMBERSHIP, 4)])

    def test_a_name_bound_another_way_is_not_a_list(self):
        source = lines_of(
            "def f(items):",
            "    names = list(items)",
            "    names += other",
            "    seen = sorted(items)",
            "    seen = set(seen)",
            "    for seen in items:",
            "        pass",
            "    while x in names or x in seen:",
            "        pass",
            "    for item in items:",
            "        if item in other:",
            "            pass",
        )
        self.assertEqual(self.found(source), [])

    def test_the_test_of_a_while_loop_is_in_the_loop(self):
        source = lines_of(
            "names = []",
            "while item in names:",
            "    item = next_item()",
        )
        self.assertEqual(self.found(source), [(candidates.MEMBERSHIP, 2)])

    def test_a_regex_built_in_a_loop(self):
        source = lines_of(
            "for line in lines:",
            "    re.match('a+', line)",
            "    re.match(pattern, line)",
            "    re.search(b'b', line)",
            "    other.match('a+', line)",
            "    re.escape('a')",
            "    re.compile()",
        )
        found = self.found(source)
        self.assertEqual(found, [(candidates.REGEX, 2), (candidates.REGEX, 4)])

    def test_a_regex_the_standard_reports_is_left_out(self):
        source = lines_of("for line in lines:", "    re.match('a+', line)")
        reported = frozenset({("pkg/a.py", 2)})
        self.assertEqual(self.found(source, reported), [])

    def test_the_front_of_a_list_in_a_loop(self):
        source = lines_of(
            "while queue:",
            "    queue.pop(0)",
            "    queue.insert(0, item)",
            "    queue.pop()",
            "    queue.pop(1)",
            "    queue.remove(0)",
            "    pop(0)",
        )
        found = self.found(source)
        self.assertEqual(found, [(candidates.FRONT, 2), (candidates.FRONT, 3)])

    def test_code_in_a_nested_function_is_judged_in_its_own_scope(self):
        source = lines_of(
            "names = []",
            "for item in items:",
            "    def inner():",
            "        return item in names",
        )
        self.assertEqual(self.found(source), [])

    def test_code_outside_a_loop_is_not_a_candidate(self):
        source = lines_of("names = []", "x in names", "queue.pop(0)")
        self.assertEqual(self.found(source), [])

    def test_a_file_that_does_not_parse_is_skipped(self):
        self.assertEqual(self.found("for (\n"), [])
