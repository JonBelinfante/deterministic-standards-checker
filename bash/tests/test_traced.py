"""What the Bash checker keeps for the shared coverage tool (Repository decision 004): the table that balances the workers and the
hook that raises the time limit while the suite is traced. The tool's own tests are in its repository and the vendored copy is
checked by tools/test_vendored.py."""
import json
import os
import unittest

from bashcheck.deadline import Deadline
from tools import covhook

TABLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "class_seconds.json")


def test_classes() -> set:
    found = set()

    def visit(item) -> None:
        for test in item:
            if isinstance(test, unittest.TestSuite):
                visit(test)
            else:
                found.add(f"{type(test).__module__}.{type(test).__qualname__}")

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    visit(unittest.defaultTestLoader.discover(os.path.join(root, "tests"), top_level_dir=root))
    return found


class TheTimingsTable(unittest.TestCase):
    def test_it_names_only_classes_that_exist(self):
        with open(TABLE, encoding="utf-8") as f:
            recorded = set(json.load(f))
        self.assertEqual(sorted(recorded - test_classes()), [])

    def test_every_class_has_a_recorded_time(self):
        with open(TABLE, encoding="utf-8") as f:
            recorded = set(json.load(f))
        self.assertEqual(sorted(test_classes() - recorded), [], "refresh the table: make py-branch RECORD=--record")


class TheTimeLimitHook(unittest.TestCase):
    def test_the_limit_is_raised_inside_the_hook_and_put_back_after(self):
        before = Deadline.__init__.__defaults__
        with covhook.raised_limit():
            self.assertEqual(Deadline.__init__.__defaults__, (covhook.TRACED_LIMIT_SECONDS, None))
        self.assertEqual(Deadline.__init__.__defaults__, before)

    def test_it_is_put_back_when_the_suite_raises(self):
        before = Deadline.__init__.__defaults__
        with self.assertRaises(RuntimeError):
            with covhook.raised_limit():
                raise RuntimeError("a failing suite")
        self.assertEqual(Deadline.__init__.__defaults__, before)


if __name__ == "__main__":
    unittest.main()
