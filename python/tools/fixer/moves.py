# python-kind: library
"""Turn private static methods into module functions."""

__all__ = ["is_static", "moved_text", "references"]

import ast
from collections.abc import Iterator
import itertools
from typing import NamedTuple

from tools.fixer import common

type Moves = list[tuple[str, str]]
INDENT = "    "


class _Cut(NamedTuple):
    """The lines of one method: first, past the last, and decorator."""

    start: int
    end: int
    decorator: int


class _ClassCuts(NamedTuple):
    """What leaves one class."""

    first: int
    cuts: list[_Cut]
    emptied: bool
    end: int


def is_static(node: ast.AST) -> bool:
    """Say whether a node is a method decorated only `staticmethod`.

    Args:
        node: A statement of a class body.

    Returns:
        True for such a method.
    """
    if not isinstance(node, ast.FunctionDef):
        return False
    if len(node.decorator_list) != 1:
        return False
    return getattr(node.decorator_list[0], "id", "") == "staticmethod"


def references(tree: ast.Module,
               name: str) -> Iterator[tuple[str | None, ast.Attribute]]:
    """Find each `x.name` of a file.

    Args:
        tree: The parsed file.
        name: The attribute.

    Yields:
        The class the reference sits in, or None, and the node.
    """
    for top in tree.body:
        owner = top.name if isinstance(top, ast.ClassDef) else None
        for node in ast.walk(top):
            if isinstance(node, ast.Attribute) and node.attr == name:
                yield owner, node


def _shape(tree: ast.Module) -> str:
    # Describe a tree whatever the spacing in its strings of text.
    for node in common.docstring_nodes(tree):
        node.value = " ".join(node.value.split())
    return ast.dump(tree)


def _plain(dumped: str, moves: Moves) -> str:
    # In a tree dump, write each moved `x.name` as the plain name.
    contexts = (ast.Load(), ast.Store(), ast.Del())
    for (cls, name), context in itertools.product(moves, contexts):
        for owner in ("self", cls):
            receiver = ast.Name(owner, ast.Load())
            old = ast.dump(ast.Attribute(receiver, name, context))
            dumped = dumped.replace(old, ast.dump(ast.Name(name, context)))
    return dumped


def _expected(source: str, moves: Moves) -> str:
    # Describe the tree that the move must give.
    tree = ast.parse(source)
    body: list[ast.stmt] = []
    for top in tree.body:
        if isinstance(top, ast.ClassDef):
            moved = [item for item in top.body
                     if (top.name, getattr(item, "name", "")) in moves]
            for item in moved:
                top.body.remove(item)
                item.decorator_list = []
            top.body = top.body or [ast.Pass()]
            body.extend(moved)
        body.append(top)
    tree.body = body
    return _plain(_shape(tree), moves)


def _rename_references(source: str, tree: ast.Module, moves: Moves,
                       ) -> list[str]:
    # Write each reference to a moved method as a plain name.
    data = [line.encode() for line in source.split(common.NEWLINE)]
    spots: set[tuple[int, int, int, bytes]] = set()
    for cls, name in moves:
        for _, node in references(tree, name):
            if ast.unparse(node.value) not in {"self", cls}:
                continue
            if node.lineno != node.end_lineno:
                message = "reference over two lines"
                raise common.FixerError(message)
            spots.add((node.lineno - 1, node.col_offset,
                       node.end_col_offset, name.encode()))
    for row, start, end, new in sorted(spots, reverse=True):
        data[row] = data[row][:start] + new + data[row][end:]
    return [line.decode() for line in data]


def _cut(method: ast.FunctionDef, lines: list[str]) -> _Cut:
    # Measure one method, with the comments above it.
    decorator = method.decorator_list[0].lineno - 1
    start = decorator
    while lines[start - 1].lstrip().startswith("#"):
        start -= 1
    return _Cut(start, method.end_lineno, decorator)


def _plan(tree: ast.Module, moves: Moves,
          lines: list[str]) -> list[_ClassCuts]:
    # Say what leaves each class.
    plan = []
    for top in tree.body:
        if not isinstance(top, ast.ClassDef):
            continue
        cuts = [_cut(item, lines) for item in top.body
                if (top.name, getattr(item, "name", "")) in moves]
        if cuts:
            head = top.decorator_list[0] if top.decorator_list else top
            plan.append(_ClassCuts(head.lineno - 1, cuts,
                                   len(cuts) == len(top.body),
                                   top.end_lineno))
    return plan


def _lift(lines: list[str], part: _ClassCuts) -> None:
    # Move the methods of one class above it, in place.
    moved: list[str] = []
    for cut in part.cuts:
        moved.extend(
            line.removeprefix(INDENT)
            for index, line in enumerate(lines[cut.start: cut.end], cut.start)
            if index != cut.decorator)
        moved.extend(["", ""])
    if part.emptied:
        lines.insert(part.end, f"{INDENT}pass")
    for cut in reversed(part.cuts):
        del lines[cut.start: cut.end]
    lines[part.first: part.first] = moved


def moved_text(source: str, moves: Moves) -> str:
    """Move methods out of their classes.

    Args:
        source: The source.
        moves: The class and method name of each method to move.

    Returns:
        The new source.

    Raises:
        FixerError: The result would not be the expected tree.
    """
    tree = ast.parse(source)
    lines = _rename_references(source, tree, moves)
    for part in reversed(_plan(tree, moves, lines)):
        _lift(lines, part)
    new = common.NEWLINE.join(lines)
    if _shape(ast.parse(new)) != _expected(source, moves):
        message = "tree differs from the expected one"
        raise common.FixerError(message)
    return new
