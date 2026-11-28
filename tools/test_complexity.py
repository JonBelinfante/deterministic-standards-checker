"""The complexity ratchet: no new function over the limit of 8, no listed function worse, and the list only shrinks.

    python3 -B -m unittest tools.test_complexity      (repository root)

The list is tools/complexity-baseline.json. After a refactor makes a function simpler, run `python3 tools/complexity.py
--tighten` to lower or drop its entry. The count is checked on small sources first, so the ratchet rests on a known measure.
"""
import os
import tempfile
import unittest

import ast

from tools import complexity, refactor_loop


def one(source: str) -> int:
    [(_, _, value)] = complexity.functions(source)
    return value


class TheCount(unittest.TestCase):
    def test_a_straight_function_is_one(self):
        self.assertEqual(one("def f(x):\n    y = x + 1\n    return y\n"), 1)

    def test_each_branch_and_loop_adds_one(self):
        source = ("def f(x):\n    if x:\n        pass\n    elif x > 1:\n        pass\n    else:\n        pass\n"
                  "    for i in x:\n        pass\n    while x:\n        break\n    try:\n        pass\n"
                  "    except ValueError:\n        pass\n    except KeyError:\n        pass\n")
        self.assertEqual(one(source), 7)

    def test_boolean_operands_ternaries_asserts_and_comprehensions_count(self):
        self.assertEqual(one("def f(a, b, c):\n    return a and b or c\n"), 3)
        self.assertEqual(one("def f(a):\n    return 1 if a else 2\n"), 2)
        self.assertEqual(one("def f(a):\n    assert a\n"), 2)
        self.assertEqual(one("def f(xs):\n    return [x for x in xs if x if x > 1]\n"), 4)

    def test_a_nested_function_is_counted_on_its_own(self):
        found = complexity.functions("def outer(x):\n    def inner(y):\n        if y:\n            return 1\n    return inner\n")
        self.assertEqual(found, [("outer", 1, 1), ("outer.inner", 2, 2)])

    def test_methods_are_named_by_their_class(self):
        found = complexity.functions("class A:\n    def check(self):\n        return 1\n")
        self.assertEqual(found, [("A.check", 2, 1)])

    def test_a_name_used_twice_in_one_file_is_kept_apart(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "pkg"))
            with open(os.path.join(root, "pkg", "m.py"), "w", encoding="utf-8") as f:
                f.write("def f():\n    return 1\n\ndef f():\n    if 1:\n        return 2\n")
            self.assertEqual(complexity.measure(root, ["pkg"]), {"pkg/m.py::f": (1, 1), "pkg/m.py::f#2": (2, 4)})


class TheRatchetRules(unittest.TestCase):
    SCORES = {"a::new": (9, 1), "a::same": (12, 1), "a::worse": (11, 1), "a::better": (9, 1), "a::under": (8, 1)}
    BASELINE = {"a::same": 12, "a::worse": 10, "a::better": 15, "a::under": 9, "a::gone": 20}

    def test_new_worse_lower_and_fixed_are_told_apart(self):
        self.assertEqual(complexity.compare(self.SCORES, self.BASELINE), {
            "new": ["a::new: 9"], "worse": ["a::worse: 10 -> 11"], "lower": ["a::better: 15 -> 9"],
            "fixed": ["a::gone", "a::under"]})

    def test_tightening_lowers_and_drops_but_never_adds_or_raises(self):
        self.assertEqual(complexity.tighten(self.SCORES, self.BASELINE), {"a::same": 12, "a::worse": 10, "a::better": 9})


class TheCode(unittest.TestCase):
    """The ratchet itself, over the real packages and tools."""

    @classmethod
    def setUpClass(cls):
        cls.report = complexity.compare(complexity.measure(), complexity.read_baseline())

    def test_no_new_function_is_over_the_limit(self):
        self.assertEqual(self.report["new"], [], f"over {complexity.LIMIT}: split the function (the limit is not raised)")

    def test_no_listed_function_got_worse(self):
        self.assertEqual(self.report["worse"], [], "a listed function got more complex: simplify it")

    def test_the_baseline_only_shrinks(self):
        self.assertEqual(self.report["lower"] + self.report["fixed"], [],
                         "simpler than listed: run `python3 tools/complexity.py --tighten`")


class TheRefactorLoop(unittest.TestCase):
    def test_files_are_ranked_by_excess_with_the_parsers_last(self):
        baseline = {"bash/bashcheck/outline/lexer.py::scan": 40, "bash/bashcheck/rules/a.py::f": 10,
                    "bash/bashcheck/rules/a.py::g": 9, "bash/bashcheck/rules/b.py::h": 12}
        self.assertEqual(refactor_loop.ranked(baseline), [("bash/bashcheck/rules/b.py", 4, 1), ("bash/bashcheck/rules/a.py", 3, 2),
                                                          ("bash/bashcheck/outline/lexer.py", 32, 1)])

    def hints_of(self, source):
        return refactor_loop.hints(ast.parse(source).body[0])

    def test_the_hints_follow_the_shape_of_the_function(self):
        self.assertIn("compound condition", self.hints_of("def f(a, b, c):\n    return a and b and c\n")[0])
        self.assertIn("nested 3 deep", self.hints_of(
            "def f(x):\n    for a in x:\n        for b in a:\n            for c in b:\n                pass\n")[0])
        self.assertIn("if/elif chain of 3", self.hints_of(
            "def f(x):\n    if x == 1:\n        pass\n    elif x == 2:\n        pass\n    elif x == 3:\n        pass\n")[0])
        self.assertIn("guard clauses", self.hints_of("def f(x):\n    return x\n")[0])

    def test_a_file_outside_the_flavours_is_refused(self):
        self.assertEqual(refactor_loop.flavour_of("docker/dockerfilecheck/rules/x.py"), "dockerfile")
        with self.assertRaises(SystemExit):
            refactor_loop.flavour_of("tools/complexity.py")


if __name__ == "__main__":
    unittest.main()
