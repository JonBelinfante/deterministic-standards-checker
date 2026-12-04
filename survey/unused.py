# python-kind: library
"""Find code that nothing uses: definitions, parameters, dead code.

A definition is used when its name is read anywhere in the files of the
survey, measured or context, other than inside the definition itself.
Names are matched by text, not resolved: two definitions with one name
are both used when either is. A method that a class outside the files
may call, such as a hook of `ast.NodeVisitor` or `unittest.TestCase`,
cannot be told from one nobody calls, so these are left out:

- names in double underscores, `main`, `test*`, `setUp*`, `tearDown*`
  and `visit_*`, and the names given as entry points;
- anything defined in a test file, which the test runner finds;
- methods of a class with a base that is not defined in the files.

Unused parameters are found by `survey.parameters`.
"""

__all__ = ["Line", "Unused", "find"]

import ast
from collections.abc import Sequence
from dataclasses import dataclass

from survey.definitions import (
    Definition,
    Site,
    defined_classes,
    is_dunder,
    outside_base,
    sites,
)
from survey.files import TEST, Module
from survey.fingerprint import statement_lists
from survey.names import Reads, references
from survey.parameters import Parameter, unused_parameters

ENDINGS = (ast.Return, ast.Raise, ast.Continue, ast.Break)
HOOK_PREFIXES = (TEST, "setUp", "tearDown", "visit_")


@dataclass(frozen=True)
class Line:
    """A line of a file.

    Attributes:
        path: The path of the file.
        line: The line, counted from 1.
    """

    path: str
    line: int


@dataclass(frozen=True)
class Unused:
    """What the survey found unused.

    Attributes:
        definitions: Definitions whose name nothing reads.
        test_only: Definitions whose name only test files read.
        parameters: Parameters their function never reads.
        unreachable: Each statement after a `return`, `raise`, `break`
            or `continue` in the same list.
    """

    definitions: tuple[Definition, ...]
    test_only: tuple[Definition, ...]
    parameters: tuple[Parameter, ...]
    unreachable: tuple[Line, ...]


def is_hook(name: str, entries: frozenset[str]) -> bool:
    """Say whether a name may be called from outside the files.

    Args:
        name: The name.
        entries: The names declared as entry points.

    Returns:
        True for the names left out of the search.
    """
    return (
        name in entries
        or name == "main"
        or is_dunder(name)
        or name.startswith(HOOK_PREFIXES)
    )


def skipped(
    site: Site, classes: frozenset[str], entries: frozenset[str]
) -> bool:
    """Say whether a definition is left out of the search.

    Args:
        site: The definition.
        classes: The classes defined in the measured files.
        entries: The names declared as entry points.

    Returns:
        True when the definition may be used from outside the files.
    """
    return (
        site.module.profile == TEST
        or is_hook(site.definition.name, entries)
        or outside_base(site.owner, classes)
    )


def is_read(site: Site, reads: Reads) -> bool:
    """Say whether a definition's name is read outside its own body.

    Args:
        site: The definition.
        reads: The index of names read.

    Returns:
        True when any read is outside the definition.
    """
    node = site.node
    last = node.end_lineno or node.lineno
    return any(
        path != site.module.path or not node.lineno <= line <= last
        for path, line in reads.get(site.definition.name, ())
    )


def unused_definitions(
    found: list[Site],
    modules: Sequence[Module],
    entries: frozenset[str],
) -> tuple[tuple[Definition, ...], tuple[Definition, ...]]:
    """Find the definitions nothing reads, and those only tests read.

    Args:
        found: The definitions.
        modules: The files of the survey.
        entries: The names declared as entry points.

    Returns:
        The definitions nothing reads, and the definitions only test
        files read, each in file and line order.
    """
    classes = defined_classes(found)
    every = references(modules, tests=True)
    outside_tests = references(modules, tests=False)
    judged = [
        site for site in found if not skipped(site, classes, entries)
    ]
    unread = tuple(
        site.definition for site in judged if not is_read(site, every)
    )
    test_only = tuple(
        site.definition for site in judged
        if only_tests_read(site, every, outside_tests)
    )
    return unread, test_only


def only_tests_read(site: Site, every: Reads, outside_tests: Reads) -> bool:
    """Say whether only test files read a definition's name.

    Args:
        site: The definition.
        every: The names read in every file.
        outside_tests: The names read in files that are not tests.

    Returns:
        True when a test reads it and no other file does.
    """
    return is_read(site, every) and not is_read(site, outside_tests)


def dead_after_ending(statements: list[ast.stmt]) -> ast.stmt | None:
    """Give the first statement after an ending in one list.

    Args:
        statements: The list.

    Returns:
        The statement after the first `return`, `raise`, `break` or
        `continue`, or None.
    """
    for index, statement in enumerate(statements[:-1]):
        if isinstance(statement, ENDINGS):
            return statements[index + 1]
    return None


def unreachable(modules: Sequence[Module]) -> tuple[Line, ...]:
    """Find the statements no path reaches, after an ending.

    Args:
        modules: The files of the survey.

    Returns:
        The first unreachable statement of each list, in file and line
        order.
    """
    found = []
    for module in modules:
        if module.measured and module.tree is not None:
            dead = (
                dead_after_ending(statements)
                for statements in statement_lists(module.tree)
            )
            found.extend(
                Line(module.path, item.lineno)
                for item in dead if item is not None
            )
    return tuple(sorted(found, key=lambda item: (item.path, item.line)))


def find(modules: Sequence[Module], entries: Sequence[str]) -> Unused:
    """Find the unused definitions, parameters and statements.

    Args:
        modules: The files of the survey.
        entries: The names declared as entry points.

    Returns:
        What was found.
    """
    found = sites(modules)
    names = frozenset(entries)
    unread, test_only = unused_definitions(found, modules, names)
    return Unused(
        unread, test_only, unused_parameters(found, modules),
        unreachable(modules),
    )
