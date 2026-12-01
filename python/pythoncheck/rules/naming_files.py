# python-kind: library
"""The naming rules (NAME) about the name of the file.

They judge a file that has the name of a standard-library module, the
names of test files and test functions, and the form of a file name.
"""

__all__ = [
    "FileNameForm",
    "NoModuleShadowing",
    "RULES",
    "TestNames",
]

import ast

from pythoncheck import standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

SLASH = "/"
SUFFIX = ".py"

SPECIAL_FILES = frozenset({"__init__", "__main__", "conftest"})
ASSERT_METHODS = ("assert", "fail")
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def stem_of(path: str) -> str:
    """Give the name of a file without its folder and its `.py`.

    Args:
        path: The path.

    Returns:
        The name of a file without its folder and its `.py`.
    """
    name = path.rsplit(SLASH, 1)[-1]
    return name[:-3] if name.endswith(SUFFIX) else name


class NoModuleShadowing(base.Rule):
    """NAME-006: no file is named like a standard-library module."""

    rule_id = "PYT-NAME-006"

    def check_source(self, source: Source) -> base.Outcome:
        """Report a file named like a standard-library module.

        Args:
            source: The file being judged.

        Returns:
            A file named like a standard-library module.
        """
        if stem_of(source.path) not in standard.STANDARD_LIBRARY:
            return base.Outcome(True)
        found = base.Finding(
            1, 1, "the file is named after a standard-library module")
        return base.Outcome(True, (found,))


def is_lower_with_under(stem: str) -> bool:
    """Say whether a name is made of lower-case letters.

    Args:
        stem: The stem.

    Returns:
        True when a name is made of lower-case letters, digits and
        underscores.
    """
    if not stem or stem[0].isdigit():
        return False
    return all(
        char.isascii() and (char.islower() or char.isdigit() or char == "_")
        for char in stem
    )


class FileNameForm(base.Rule):
    """NAME-009: the file name is `lower_with_under.py`."""

    rule_id = "PYT-NAME-009"

    def check_source(self, source: Source) -> base.Outcome:
        """Report a file name that is not lower_with_under.

        Args:
            source: The file being judged.

        Returns:
            A file name that is not lower_with_under.
        """
        name = source.path.rsplit(SLASH, 1)[-1]
        stem = name[:-3] if name.endswith(SUFFIX) else name
        if name.endswith(SUFFIX) and is_lower_with_under(stem):
            return base.Outcome(True)
        found = base.Finding(
            1, 1, "the file name is not lower case with underscores")
        return base.Outcome(True, (found,))


def asserts(function: ast.AST) -> bool:
    """Say whether a function checks something.

    Functions defined inside it are not looked at.

    Args:
        function: The function definition.

    Returns:
        True when a function checks something, with `assert` or a test
        call.
    """
    pending = list(ast.iter_child_nodes(function))
    while pending:
        node = pending.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                             ast.ClassDef)):
            continue
        if isinstance(node, ast.Assert) or is_assert_call(node):
            return True
        pending.extend(ast.iter_child_nodes(node))
    return False


def is_assert_call(node: ast.AST) -> bool:
    """Say whether a node is a call that checks.

    A call of `self.fail(...)` and of `pytest.raises(...)` checks too.

    Args:
        node: The syntax node.

    Returns:
        True when a node is a call that checks, such as
        `self.assertEqual(...)`.
    """
    if not (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)):
        return False
    attr = node.func.attr
    return attr.startswith(ASSERT_METHODS) or attr == "raises"


def top_functions(tree: ast.Module) -> list[object]:
    """List the functions of a module and the methods of its classes.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The functions of a module and the methods of its classes.
    """
    found = []
    for statement in tree.body:
        if isinstance(statement, ast.ClassDef):
            found += [
                item for item in statement.body
                if isinstance(item, FUNCTIONS)
            ]
        elif isinstance(statement, FUNCTIONS):
            found.append(statement)
    return found


def untested_names(tree: ast.Module) -> list[object]:
    """List the functions that check but are not named `test_`.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The functions that check but are not named `test_`.
    """
    return [
        function
        for function in top_functions(tree)
        if not function.name.startswith(("test_", "_"))
        and function.name not in standard.UNITTEST_HOOKS
        and asserts(function)
    ]


class TestNames(base.Rule):
    """NAME-007: test files are `test_*.py`."""

    rule_id = "PYT-NAME-007"
    profiles = ("T",)

    def check_source(self, source: Source) -> base.Outcome:
        """Report a test file with another name.

        Report each function that checks something and is not named
        `test_...`.

        Args:
            source: The file being judged.

        Returns:
            A test file with another name, and each function that checks
            something and is not named `test_...`.
        """
        name = source.path.rsplit(SLASH, 1)[-1]
        stem = stem_of(source.path)
        found = []
        if not name.startswith("test_") and stem not in SPECIAL_FILES:
            found.append(base.Finding(
                1, 1, "the name of a test file does not start with `test_`"))
        module = source.parsed.module
        untested = untested_names(module) if module is not None else ()
        found += [
            base.at_node(source, node, "a test function not named `test_...`")
            for node in untested
        ]
        return base.Outcome(True, tuple(found))


RULES = (NoModuleShadowing, TestNames, FileNameForm)
