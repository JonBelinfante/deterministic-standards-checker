# python-kind: library
"""Find the names that code reads, to tell used definitions from unused.

Names read include plain names, attributes, imported names and strings
that are identifiers, since `getattr(self, "name")` and a table of
method names read a name too. The strings of `__all__` list names but
read none, so they are left out.
"""

__all__ = ["Reads", "names_as_values", "names_read", "references"]

import ast
from collections.abc import Iterator, Sequence
import itertools
import operator

from survey.files import TEST, Module

type Reads = dict[str, list[tuple[str, int]]]


def names_read(node: ast.AST) -> Iterator[tuple[str, int]]:
    """Give every name a tree reads, with its line.

    Names read include plain names, attributes, imported names and
    strings that are identifiers, since `getattr(self, "name")` and a
    table of method names read a name too.

    Args:
        node: The tree.

    Yields:
        The name and line of each read.
    """
    exported = export_strings(node)
    for item in ast.walk(node):
        if id(item) not in exported:
            yield from ((name, item.lineno) for name in read_by(item))


def read_by(node: ast.AST) -> list[str]:
    """Give the names one node reads.

    Args:
        node: The node.

    Returns:
        The name of a plain name that is not stored, an attribute or an
        identifier string, or the names an import takes, else nothing.
    """
    if isinstance(node, ast.Name):
        return [] if isinstance(node.ctx, ast.Store) else [node.id]
    if isinstance(node, ast.Attribute):
        return [node.attr]
    if isinstance(node, ast.ImportFrom):
        return [alias.name for alias in node.names]
    return [node.value] if is_identifier_text(node) else []


def export_strings(tree: ast.AST) -> frozenset[int]:
    """Give the strings of `__all__`, which list names but read none.

    Args:
        tree: The tree.

    Returns:
        The `id` of each node in the value given to `__all__`.
    """
    found: set[int] = set()
    for node in ast.walk(tree):
        if is_export(node):
            found.update(id(item) for item in ast.walk(node.value))
    return frozenset(found)


def is_export(node: ast.AST) -> bool:
    """Say whether a node assigns `__all__`.

    Args:
        node: The node.

    Returns:
        True for `__all__ = [...]`.
    """
    return isinstance(node, ast.Assign) and any(
        isinstance(target, ast.Name) and target.id == "__all__"
        for target in node.targets
    )


def is_identifier_text(node: ast.AST) -> bool:
    """Say whether a node is a string that could name a definition.

    Args:
        node: The node.

    Returns:
        True for a string constant that is a Python identifier.
    """
    return (
        isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and node.value.isidentifier()
    )


def names_as_values(modules: Sequence[Module]) -> frozenset[str]:
    """Give the names read other than to call them.

    A function whose name is passed as a value, such as a callback or an
    entry of a table, has a signature its caller fixes.

    Args:
        modules: The files of the survey.

    Returns:
        The names read as a value anywhere, or named by a string.
    """
    found: set[str] = set()
    for module in modules:
        if module.tree is None:
            continue
        nodes = list(ast.walk(module.tree))
        called = {
            id(node.func) for node in nodes if isinstance(node, ast.Call)
        }
        called |= export_strings(module.tree)
        for node in nodes:
            if id(node) not in called:
                found.update(value_names(node))
    return frozenset(found)


def value_names(node: ast.AST) -> list[str]:
    """Give the name a node reads as a value, if any.

    Args:
        node: A node that is not the function of a call.

    Returns:
        The name of a plain name or attribute that is read, or of an
        identifier string, else nothing.
    """
    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
        return [node.id]
    if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
        return [node.attr]
    if is_identifier_text(node):
        return [node.value]
    return []


def references(modules: Sequence[Module], *, tests: bool) -> Reads:
    """Index every name read in the files of the survey.

    Args:
        modules: The files of the survey.
        tests: False to leave out the reads in test files.

    Returns:
        The path and line of each read, for each name.
    """
    kept = [
        module for module in modules
        if module.tree is not None and (tests or module.profile != TEST)
    ]
    reads = sorted(itertools.chain.from_iterable(
        module_reads(module) for module in kept
    ))
    return {
        name: [place for _, place in group]
        for name, group in itertools.groupby(reads, key=operator.itemgetter(0))
    }


def module_reads(module: Module) -> list[tuple[str, tuple[str, int]]]:
    """Give every name a file reads, with where it reads it.

    Args:
        module: A file with a syntax tree.

    Returns:
        Each name with the path and line of the read.
    """
    return [
        (name, (module.path, line))
        for name, line in names_read(module.tree)
    ]
