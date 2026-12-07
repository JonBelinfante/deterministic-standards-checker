# python-kind: test
"""Size and shape of a function (F-5)."""

import ast
import pathlib
import unittest

from pythoncheck import complexity
from tools import complexity as prototype

PACKAGE = pathlib.Path(__file__).resolve().parent.parent / "pythoncheck"


def function(source: str) -> ast.AST:
    """Find the first function of the source, at any depth.

    Args:
        source: The file being judged.

    Returns:
        The first function node.
    """
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return node
    raise AssertionError("no function")


def _body(*lines: str, head: str = "def f():") -> str:
    return head + "\n" + "".join("    " + line + "\n" for line in lines)


class TheScore(unittest.TestCase):
    def score(self, *lines: str) -> int:
        return complexity.score(function(_body(*lines)))

    def test_a_plain_function_scores_1(self):
        self.assertEqual(self.score("pass"), 1)

    def test_each_decision_adds_1(self):
        cases = {
            "if": ("if a:", "    pass"),
            "elif": ("if a:", "    pass", "elif b:", "    pass"),
            "for": ("for i in a:", "    pass"),
            "async for": ("async for i in a:", "    pass"),
            "while": ("while a:", "    pass"),
            "except": ("try:", "    pass", "except E:", "    pass"),
            "conditional": ("x = 1 if a else 2",),
            "assert": ("assert a",),
            "case": ("match a:", "    case 1:", "        pass"),
        }
        expected = {"elif": 3}
        for name, lines in cases.items():
            with self.subTest(name=name):
                self.assertEqual(self.score(*lines), expected.get(name, 2))

    def test_each_extra_operand_of_and_or_adds_1(self):
        self.assertEqual(self.score("x = a and b"), 2)
        self.assertEqual(self.score("x = a and b or c"), 3)
        self.assertEqual(self.score("x = a and b and c and d"), 4)

    def test_a_comprehension_adds_1_and_1_for_each_if(self):
        self.assertEqual(self.score("x = [i for i in a]"), 2)
        self.assertEqual(self.score("x = [i for i in a if i if j]"), 4)
        self.assertEqual(self.score("x = {i for i in a for j in b}"), 3)

    def test_a_lambda_counts_for_the_function_around_it(self):
        self.assertEqual(self.score("g = lambda: 1 if a else 2"), 2)

    def test_a_nested_function_or_class_is_counted_on_its_own(self):
        self.assertEqual(
            self.score("def g():", "    if a:", "        pass"), 1
        )
        self.assertEqual(
            self.score("class K:", "    def m(self):", "        if a:",
                       "            pass"), 1
        )

    def test_8_is_reachable_and_9_is_one_above(self):
        for ifs in (7, 8):
            lines = tuple("if a:\n        pass" for _ in range(ifs))
            with self.subTest(ifs=ifs):
                self.assertEqual(self.score(*lines), ifs + 1)


class TheLines(unittest.TestCase):
    def lines(self, count: int, decorated: bool = False) -> int:
        text = "def f():\n" + "    pass\n" * (count - 1)
        if count == 1:
            text = "def f(): pass\n"
        if decorated:
            text = "@d\n" + text
        return complexity.lines(function(text))

    def test_one_line_and_the_limits(self):
        for count in (1, 2, 39, 40, 41, 100):
            with self.subTest(count=count):
                self.assertEqual(self.lines(count), count)

    def test_a_decorator_is_not_counted(self):
        self.assertEqual(self.lines(40, decorated=True), 40)

    def test_a_signature_over_several_lines_is_counted(self):
        text = "def f(\n    a,\n    b,\n):\n    pass\n"
        self.assertEqual(complexity.lines(function(text)), 5)


class TheParameters(unittest.TestCase):
    def count(self, signature: str) -> int:
        return complexity.parameters(function(f"def f({signature}): pass\n"))

    def test_each_kind_of_parameter_counts(self):
        cases = {
            "": 0,
            "a": 1,
            "a, b, c, d, e": 5,
            "a, b, c, d, e, f": 6,
            "a, /, b": 2,
            "a, *, b": 1,
            "*args": 1,
            "**kwargs": 1,
            "a, b=1, *args, c, d=2, **kwargs": 4,
            "*, a, b, c, d, e": 0,
        }
        for signature, expected in cases.items():
            with self.subTest(signature=signature):
                self.assertEqual(self.count(signature), expected)

    def test_a_first_self_or_cls_is_not_counted(self):
        for signature, expected in {
            "self": 0,
            "self, a": 1,
            "cls, a, b": 2,
            "self, /, a": 1,
            "self, *args, **kwargs": 2,
        }.items():
            with self.subTest(signature=signature):
                self.assertEqual(self.count(signature), expected)

    def test_self_is_not_special_in_any_other_place(self):
        self.assertEqual(self.count("a, self"), 2)
        self.assertEqual(self.count("*, self"), 0)


class TheReturns(unittest.TestCase):
    def count(self, *lines: str) -> int:
        return complexity.returns(function(_body(*lines)))

    def test_the_count_at_the_limit_and_above(self):
        for count in (0, 1, 3, 4, 5):
            lines = ("pass",) + tuple(
                f"if a{i}:\n        return {i}" for i in range(count)
            )
            with self.subTest(count=count):
                self.assertEqual(self.count(*lines), count)

    def test_a_bare_return_counts(self):
        self.assertEqual(self.count("return"), 1)

    def test_a_nested_function_is_not_counted(self):
        self.assertEqual(
            self.count("def g():", "    return 1", "return 2"), 1
        )
        self.assertEqual(
            self.count("class K:", "    def m(self):", "        return 1"), 0
        )

    def test_a_lambda_has_no_return_statement(self):
        self.assertEqual(self.count("g = lambda: 1"), 0)


class TheNesting(unittest.TestCase):
    def depth(self, *lines: str, head: str = "def f():") -> int:
        return complexity.nesting(function(_body(*lines, head=head)))

    def test_no_block_is_0(self):
        self.assertEqual(self.depth("x = 1", "return x"), 0)

    def test_each_kind_of_block_is_1(self):
        cases = {
            "if": ("if a:", "    pass"),
            "for": ("for i in a:", "    pass"),
            "async for": ("async for i in a:", "    pass"),
            "while": ("while a:", "    pass"),
            "with": ("with a:", "    pass"),
            "async with": ("async with a:", "    pass"),
            "try": ("try:", "    pass", "except E:", "    pass"),
            "match": ("match a:", "    case 1:", "        pass"),
        }
        for name, lines in cases.items():
            with self.subTest(name=name):
                head = "async def f():" if name.startswith("async") else None
                self.assertEqual(
                    self.depth(*lines, head=head or "def f():"), 1
                )

    def test_an_elif_is_on_the_level_of_its_if(self):
        lines = ("if a:", "    pass", "elif b:", "    pass", "elif c:",
                 "    pass", "else:", "    pass")
        self.assertEqual(self.depth(*lines), 1)

    def test_an_if_inside_an_else_is_one_level_deeper(self):
        lines = ("if a:", "    pass", "else:", "    if b:", "        pass")
        self.assertEqual(self.depth(*lines), 2)

    def test_a_block_inside_an_elif_is_one_level_deeper(self):
        lines = ("if a:", "    pass", "elif b:", "    for i in c:",
                 "        pass")
        self.assertEqual(self.depth(*lines), 2)

    def test_3_is_allowed_and_4_is_one_above(self):
        three = ("if a:", "    for i in b:", "        while c:",
                 "            pass")
        four = ("if a:", "    for i in b:", "        while c:",
                "            with d:", "                pass")
        self.assertEqual(self.depth(*three), 3)
        self.assertEqual(self.depth(*four), 4)

    def test_every_part_of_a_try_is_one_level_deeper(self):
        parts = {
            "body": ("try:", "    if a:", "        pass", "except E:",
                     "    pass"),
            "handler": ("try:", "    pass", "except E:", "    if a:",
                        "        pass"),
            "else": ("try:", "    pass", "except E:", "    pass", "else:",
                     "    if a:", "        pass"),
            "finally": ("try:", "    pass", "finally:", "    if a:",
                        "        pass"),
        }
        for name, lines in parts.items():
            with self.subTest(name=name):
                self.assertEqual(self.depth(*lines), 2)

    def test_the_else_of_a_loop_is_one_level_deeper(self):
        lines = ("for i in a:", "    pass", "else:", "    if b:",
                 "        pass")
        self.assertEqual(self.depth(*lines), 2)

    def test_the_body_of_a_case_is_one_level_below_the_match(self):
        lines = ("match a:", "    case 1:", "        if b:",
                 "            pass")
        self.assertEqual(self.depth(*lines), 2)

    def test_a_nested_function_or_class_is_not_counted(self):
        lines = ("def g():", "    if a:", "        if b:", "            pass",
                 "class K:", "    if a:", "        pass", "if c:", "    pass")
        self.assertEqual(self.depth(*lines), 1)

    def test_try_star_is_a_block(self):
        lines = ("try:", "    pass", "except* E:", "    pass")
        self.assertEqual(self.depth(*lines), 1)


class TheSameAsThePrototype(unittest.TestCase):
    def test_the_score_is_the_one_of_the_complexity_tool(self):
        compared = 0
        for path in sorted(PACKAGE.rglob("*.py")):
            source = path.read_text(encoding="utf-8")
            tool = [value for _, _, value in prototype.functions(source)]
            ours = [
                complexity.score(node)
                for node in ast.walk(ast.parse(source))
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            ]
            with self.subTest(path=path.name):
                self.assertEqual(sorted(ours), sorted(tool))
            compared += len(ours)
        self.assertGreater(compared, 50)
