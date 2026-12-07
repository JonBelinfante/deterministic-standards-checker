# python-kind: test
"""The complexity ratchet.

No new function over the limit of 8, no listed function worse, and the
list only shrinks. Run it from the repository root:
python3 -B -m unittest tools.test_complexity

The list is tools/complexity-baseline.json. After a refactor makes a
function simpler, run `python3 tools/complexity.py --tighten` to lower
or drop its entry. The count is checked on small sources first, so the
ratchet rests on a known measure.
"""

from __future__ import annotations

import ast
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools import complexity, refactor_check, refactor_loop

ENCODING = "utf-8"
BASH_RULES = "bash/bashcheck/rules"
LEXER = "bash/bashcheck/outline/lexer.py"
UNKNOWN = "tools/complexity.py"


def one(source: str) -> int:
    """Score the one function in a source.

    Args:
        source: A module with one function.

    Returns:
        Its complexity.
    """
    [(_name, _line, value)] = complexity.functions(source)
    return value


class TheCount(unittest.TestCase):
    def test_a_straight_function_is_one(self):
        self.assertEqual(one("def f(x):\n    y = x + 1\n    return y\n"), 1)

    def test_each_branch_and_loop_adds_one(self):
        source = (
            "def f(x):\n    if x:\n        pass\n    elif x > 1:\n"
            "        pass\n    else:\n        pass\n    for i in x:\n"
            "        pass\n    while x:\n        break\n    try:\n"
            "        pass\n    except ValueError:\n        pass\n"
            "    except KeyError:\n        pass\n"
        )
        self.assertEqual(one(source), 7)

    def test_operands_ternaries_asserts_and_comprehensions_count(self):
        self.assertEqual(one("def f(a, b, c):\n    return a and b or c\n"),
                         3)
        self.assertEqual(one("def f(a):\n    return 1 if a else 2\n"), 2)
        self.assertEqual(one("def f(a):\n    assert a\n"), 2)
        self.assertEqual(
            one("def f(xs):\n    return [x for x in xs if x if x > 1]\n"),
            4)

    def test_a_nested_function_is_counted_on_its_own(self):
        found = complexity.functions(
            "def outer(x):\n    def inner(y):\n        if y:\n"
            "            return 1\n    return inner\n")
        self.assertEqual(found, [("outer", 1, 1), ("outer.inner", 2, 2)])

    def test_methods_are_named_by_their_class(self):
        found = complexity.functions(
            "class A:\n    def check(self):\n        return 1\n")
        self.assertEqual(found, [("A.check", 2, 1)])

    def test_a_name_used_twice_in_one_file_is_kept_apart(self):
        with tempfile.TemporaryDirectory() as folder:
            package = Path(folder) / "pkg"
            package.mkdir()
            (package / "m.py").write_text(
                "def f():\n    return 1\n\ndef f():\n    if 1:\n"
                "        return 2\n", encoding=ENCODING)
            self.assertEqual(
                complexity.measure(Path(folder), ["pkg"]),
                {"pkg/m.py::f": (1, 1), "pkg/m.py::f#2": (2, 4)})

    def test_a_tests_folder_and_a_cache_are_not_measured(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("pkg/a.py", "pkg/tests/b.py",
                         "pkg/__pycache__/c.py"):
                path = Path(folder) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("def f():\n    return 1\n",
                                encoding=ENCODING)
            self.assertEqual(
                list(complexity.measure(Path(folder), ["pkg"])),
                ["pkg/a.py::f"])


SCORES = {"a::new": (9, 1), "a::same": (12, 1), "a::worse": (11, 1),
          "a::better": (9, 1), "a::under": (8, 1)}
BASELINE = {"a::same": 12, "a::worse": 10, "a::better": 15,
            "a::under": 9, "a::gone": 20}


class TheRatchetRules(unittest.TestCase):
    def test_new_worse_lower_and_fixed_are_told_apart(self):
        self.assertEqual(
            complexity.compare(SCORES, BASELINE),
            {"new": ["a::new: 9"], "worse": ["a::worse: 10 -> 11"],
             "lower": ["a::better: 15 -> 9"],
             "fixed": ["a::gone", "a::under"]})

    def test_tightening_lowers_and_drops_but_never_adds_or_raises(self):
        self.assertEqual(
            complexity.tighten(SCORES, BASELINE),
            {"a::same": 12, "a::worse": 10, "a::better": 9})


class TheCommand(unittest.TestCase):
    def run_main(self, *arguments: str) -> tuple[int, str]:
        """Run the command line and keep what it prints.

        Args:
            *arguments: The arguments after the program name.

        Returns:
            The exit code and what it printed.
        """
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = complexity.main(list(arguments))
        return code, out.getvalue()

    def test_the_report_names_the_count_of_functions(self):
        code, text = self.run_main("--limit", "1000")
        self.assertEqual(code, 0)
        self.assertRegex(text, r"^0 of \d+ functions over 1000\n$")

    def test_all_lists_every_function_worst_first(self):
        _, text = self.run_main("--all")
        lines = text.splitlines()
        self.assertRegex(lines[0], r"^\s*\d+  \S+:\d+  \S+")
        self.assertRegex(lines[-1], r"^\d+ of \d+ functions$")

    def test_the_baseline_is_written_and_tightened(self):
        with tempfile.TemporaryDirectory() as folder:
            baseline = Path(folder) / "baseline.json"
            complexity.write_baseline({"b::f": 9, "a::f": 10}, baseline)
            self.assertEqual(complexity.read_baseline(baseline),
                             {"a::f": 10, "b::f": 9})
            with mock.patch.object(complexity, "BASELINE", baseline):
                code, text = self.run_main("--tighten")
            self.assertEqual(code, 0)
            self.assertEqual(text, "baseline: 2 -> 0 functions\n")
            with mock.patch.object(complexity, "BASELINE", baseline):
                code, text = self.run_main("--write-baseline")
            self.assertEqual(text, "baseline: 0 functions over 8\n")


class TheCode(unittest.TestCase):
    """The ratchet itself, over the real packages and tools."""

    @classmethod
    def setUpClass(cls):
        cls.report = complexity.compare(complexity.measure(),
                                        complexity.read_baseline())

    def test_no_new_function_is_over_the_limit(self):
        self.assertEqual(
            self.report["new"], [],
            f"over {complexity.LIMIT}: split the function "
            "(the limit is not raised)")

    def test_no_listed_function_got_worse(self):
        self.assertEqual(self.report["worse"], [],
                         "a listed function got more complex: simplify it")

    def test_the_baseline_only_shrinks(self):
        self.assertEqual(
            self.report["lower"] + self.report["fixed"], [],
            "simpler than listed: run `python3 tools/complexity.py "
            "--tighten`")


class TheRefactorLoop(unittest.TestCase):
    def test_files_are_ranked_by_excess_with_the_parsers_last(self):
        baseline = {f"{LEXER}::scan": 40, f"{BASH_RULES}/a.py::f": 10,
                    f"{BASH_RULES}/a.py::g": 9, f"{BASH_RULES}/b.py::h": 12}
        self.assertEqual(
            refactor_loop.ranked(baseline),
            [(f"{BASH_RULES}/b.py", 4, 1), (f"{BASH_RULES}/a.py", 3, 2),
             (LEXER, 32, 1)])

    def hints_of(self, source: str) -> list[str]:
        """Give the hints for the first function of a source.

        Args:
            source: A module that starts with a function.

        Returns:
            The hints.
        """
        return refactor_loop.hints(ast.parse(source).body[0])

    def test_the_hints_follow_the_shape_of_the_function(self):
        self.assertIn("compound condition", self.hints_of(
            "def f(a, b, c):\n    return a and b and c\n")[0])
        self.assertIn("nested 3 deep", self.hints_of(
            "def f(x):\n    for a in x:\n        for b in a:\n"
            "            for c in b:\n                pass\n")[0])
        self.assertIn("if/elif chain of 3", self.hints_of(
            "def f(x):\n    if x == 1:\n        pass\n    elif x == 2:\n"
            "        pass\n    elif x == 3:\n        pass\n")[0])
        self.assertIn("guard clauses",
                      self.hints_of("def f(x):\n    return x\n")[0])

    def test_a_long_function_is_told_to_split(self):
        body = "".join(f"    x{number} = {number}\n" for number in range(40))
        self.assertIn("lines: split into named steps",
                      self.hints_of(f"def f():\n{body}")[0])

    def test_a_file_outside_the_flavours_is_refused(self):
        self.assertEqual(
            refactor_loop.flavour_of("docker/dockerfilecheck/rules/x.py"),
            "dockerfile")
        with self.assertRaises(refactor_loop.FlavourError):
            refactor_loop.flavour_of(UNKNOWN)

    def test_the_command_line_reports_a_file_outside_the_flavours(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = refactor_loop.main(["show", UNKNOWN])
        self.assertEqual(code, 1)
        self.assertIn("is not in a flavour", err.getvalue())

    def test_a_command_it_does_not_know_is_a_usage_error(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(refactor_loop.main([]), 2)
            self.assertEqual(refactor_loop.main(["begin", "java"]), 2)
        self.assertIn("usage:", err.getvalue())

    def test_next_lists_the_files_with_most_excess(self):
        out = io.StringIO()
        baseline = {f"{BASH_RULES}/b.py::h": 12}
        with (
            mock.patch.object(complexity, "read_baseline",
                              return_value=baseline),
            contextlib.redirect_stdout(out),
        ):
            code = refactor_loop.main(["next", "--count", "1"])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue().split(),
                         ["4", "over", "1", "functions",
                          f"{BASH_RULES}/b.py"])


class TheRefactorCheck(unittest.TestCase):
    def test_the_arguments_are_checked(self):
        for arguments in ([], ["save", "bash"], ["check", "bash", "s"],
                          ["save", "java", "s"], ["other", "bash", "s"]):
            with self.subTest(arguments=arguments):
                self.assertFalse(refactor_check.valid(arguments))
        self.assertTrue(refactor_check.valid(["save", "bash", "s"]))
        self.assertTrue(refactor_check.valid(["check", "bash", "s", "f"]))

    def test_each_flavour_has_sample_files(self):
        for flavour in refactor_check.FLAVOURS:
            with self.subTest(flavour=flavour):
                self.assertTrue(refactor_check.samples(flavour))

    def test_a_function_over_the_limit_is_named(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "m.py"
            branches = "".join(f"    if x == {number}:\n        pass\n"
                               for number in range(10))
            path.write_text(f"def f(x):\n{branches}", encoding=ENCODING)
            found = refactor_check.over_limit([str(path)])
        self.assertEqual(len(found), 1)
        self.assertTrue(found[0].endswith(" f 11"))

    def test_the_first_difference_is_shown(self):
        text = refactor_check.first_difference("a\nb\n", "a\nc\n")
        self.assertIn("-b", text)
        self.assertIn("+c", text)

    def test_a_usage_error_is_exit_two(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(refactor_check.main(["save"]), 2)
