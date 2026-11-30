# python-kind: test
"""The complexity ratchet (T0-6): no function of the checker or its tools is over 8, and the count is checked on small sources first."""
import os
import tempfile
import unittest

from tools import complexity


def one(source: str) -> int:
    [(_, _, value)] = complexity.functions(source)
    return value


class TheCount(unittest.TestCase):
    def test_a_straight_function_is_one(self):
        self.assertEqual(one("def f(x):\n    y = x + 1\n    return y\n"), 1)

    def test_each_branch_and_loop_adds_one(self):
        source = (
            "def f(x):\n    if x:\n        pass\n    elif x > 1:\n        pass\n    else:\n        pass\n"
            "    for i in x:\n        pass\n    while x:\n        break\n    try:\n        pass\n"
            "    except ValueError:\n        pass\n    except KeyError:\n        pass\n"
        )
        self.assertEqual(one(source), 7)

    def test_boolean_operands_ternaries_asserts_and_comprehensions_count(self):
        self.assertEqual(one("def f(a, b, c):\n    return a and b or c\n"), 3)
        self.assertEqual(one("def f(a):\n    return 1 if a else 2\n"), 2)
        self.assertEqual(one("def f(a):\n    assert a\n"), 2)
        self.assertEqual(one("def f(xs):\n    return [x for x in xs if x if x > 1]\n"), 4)

    def test_each_case_of_a_match_counts(self):
        source = "def f(x):\n    match x:\n        case 1:\n            pass\n        case 2:\n            pass\n        case _:\n            pass\n"
        self.assertEqual(one(source), 4)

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

    def test_a_function_over_the_limit_is_found(self):
        scores = {"a.py::f": (9, 1), "a.py::g": (8, 5)}
        self.assertEqual(complexity.over(scores), {"a.py::f": 9})


class TheRatchet(unittest.TestCase):
    def test_no_function_of_the_checker_or_its_tools_is_over_the_limit(self):
        scores = complexity.measure()
        self.assertGreater(len(scores), 0)
        self.assertEqual(complexity.over(scores), {})
