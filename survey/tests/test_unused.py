# python-kind: test
"""Definitions, parameters and statements nothing uses."""

import unittest

from survey import unused
from survey.tests.helpers import Folder, lines_of


class Survey(unittest.TestCase):
    def setUp(self):
        self.folder = Folder()
        self.addCleanup(self.folder.close)

    def find(
        self,
        sources: dict[str, str],
        context: list[str] | None = None,
        entries: tuple[str, ...] = (),
    ) -> unused.Unused:
        """Write sources under `pkg` and find what is unused.

        Args:
            sources: The text of each path.
            context: Paths read only for references.
            entries: Names that count as used.

        Returns:
            What was found.
        """
        for path, source in sources.items():
            self.folder.write(path, source)
        modules = self.folder.load(["pkg"], context)
        return unused.find(modules, entries)


class TheDefinitions(Survey):
    """Definitions whose name nothing reads."""

    def names(self, source: str, **options: object) -> list[str]:
        """Give the names of the unused definitions of one file.

        Args:
            source: The text of `pkg/a.py`.
            **options: More arguments of `find`.

        Returns:
            The names, in order.
        """
        found = self.find({"pkg/a.py": source}, **options)
        return [item.name for item in found.definitions]

    def test_a_function_nothing_calls_is_unused(self):
        source = lines_of(
            "def used():", "    pass", "def spare():", "    used()"
        )
        self.assertEqual(self.names(source), ["spare"])

    def test_a_function_that_only_calls_itself_is_unused(self):
        source = lines_of("def again(n):", "    return again(n - 1)")
        self.assertEqual(self.names(source), ["again"])

    def test_a_name_in_a_string_is_a_use(self):
        source = lines_of(
            "class A:",
            "    def go(self):",
            "        return getattr(self, '_step')()",
            "    def _step(self):",
            "        return 1",
            "A().go()",
        )
        self.assertEqual(self.names(source), [])

    def test_a_name_in_all_is_not_a_use(self):
        source = lines_of("__all__ = ['spare']", "def spare():", "    pass")
        self.assertEqual(self.names(source), ["spare"])

    def test_hooks_and_entry_points_are_left_out(self):
        source = lines_of(
            "def main():", "    pass",
            "def __getattr__(name):", "    pass",
            "def visit_Name(node):", "    pass",
            "def run():", "    pass",
        )
        self.assertEqual(self.names(source, entries=("run",)), [])

    def test_a_method_of_an_outside_class_is_left_out(self):
        source = lines_of(
            "import logging",
            "class Sink(logging.Handler):",
            "    def emit(self, record):",
            "        pass",
            "class Box(Generic[T]):",
            "    def spare(self):",
            "        pass",
            "class Made(make()):",
            "    def other(self):",
            "        pass",
        )
        self.assertEqual(self.names(source), ["Sink", "Box", "Made", "other"])

    def test_the_kinds_of_definition(self):
        source = lines_of(
            "class Base:",
            "    def method(self):",
            "        def inner():",
            "            pass",
            "class Child(Base):",
            "    pass",
        )
        found = self.find({"pkg/a.py": source}).definitions
        kinds = [(item.kind, item.name) for item in found]
        self.assertEqual(kinds, [
            ("method", "method"), ("nested", "inner"), ("class", "Child"),
        ])

    def test_a_definition_only_tests_read_is_reported_apart(self):
        found = self.find(
            {
                "pkg/a.py": "def helper():\n    pass\n",
                "tests/test_a.py": "from pkg.a import helper\n",
            },
            context=["tests"],
        )
        self.assertEqual(found.definitions, ())
        self.assertEqual([item.name for item in found.test_only], ["helper"])

    def test_definitions_in_a_test_file_are_left_out(self):
        source = "class TheThing:\n    def check(self):\n        pass\n"
        found = self.find({"pkg/test_a.py": source})
        self.assertEqual(found.definitions, ())


class TheParameters(Survey):
    """Parameters their function never reads."""

    def names(self, source: str) -> list[tuple[str, str]]:
        """Give the unused parameters of one file.

        Args:
            source: The text of `pkg/a.py`.

        Returns:
            The function and parameter names, in order.
        """
        found = self.find({"pkg/a.py": source}).parameters
        return [(item.function, item.name) for item in found]

    def test_a_parameter_never_read_is_unused(self):
        source = lines_of(
            "def f(a, b, *rest, c, **more):",
            "    return a",
            "f(1, 2, c=3)",
        )
        self.assertEqual(self.names(source), [
            ("f", "b"), ("f", "c"), ("f", "rest"), ("f", "more"),
        ])

    def test_the_first_parameter_of_a_method_is_left_out(self):
        source = lines_of(
            "class A:",
            "    def f(self, a):",
            "        return 1",
            "    @staticmethod",
            "    def g(a):",
            "        return 1",
        )
        self.assertEqual(self.names(source), [("f", "a"), ("g", "a")])

    def test_what_the_caller_fixes_is_left_out(self):
        source = lines_of(
            "def a(_x):", "    return 1",
            "def b(x):", "    pass",
            "def c(x):", "    return locals()",
            "def d(x):", "    return 1",
            "TABLE = {'d': d}",
            "@abstractmethod",
            "def e(x):", "    return 1",
            "def f(x):", "    '''Doc.'''", "    ...",
            "def g(x):", "    raise NotImplementedError",
        )
        self.assertEqual(self.names(source), [])

    def test_methods_an_interface_shares_are_left_out(self):
        source = lines_of(
            "class A:", "    def run(self, x):", "        return 1",
            "    def __exit__(self, kind, value, trace):", "        pass",
            "class B:", "    def run(self, x):", "        return x",
        )
        self.assertEqual(self.names(source), [])


class TheUnreachable(Survey):
    """Statements after a return, raise, break or continue."""

    def test_a_statement_after_an_ending_is_reported(self):
        source = lines_of(
            "def f(x):",
            "    return x",
            "    print(x)",
            "for item in items:",
            "    continue",
            "    print(item)",
        )
        found = self.find({"pkg/a.py": source}).unreachable
        self.assertEqual([item.line for item in found], [3, 6])

    def test_an_ending_last_in_its_list_is_fine(self):
        source = lines_of("def f(x):", "    print(x)", "    return x")
        self.assertEqual(self.find({"pkg/a.py": source}).unreachable, ())

    def test_a_file_that_does_not_parse_is_skipped(self):
        found = self.find({"pkg/a.py": "def (\n"})
        self.assertEqual(found, unused.Unused((), (), (), ()))
