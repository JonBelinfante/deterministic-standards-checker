# python-kind: library
"""Find costly patterns in loops that the standard has no rule for yet.

Each pattern is a candidate rule, reported so its findings can be
judged before any rule is written:

- `list membership in a loop`: `x in names` in a loop, where every
  assignment to `names` in the same function makes a list. A set would
  make each test constant time.
- `regex built in a loop`: a call such as `re.match("...", text)` with
  a literal pattern in a loop. PYT-RE-003 already reports some of these;
  places it reports are left out here.
- `front of a list in a loop`: `pop(0)` or `insert(0, ...)` in a loop,
  which moves every item each time. A `deque` would not.
"""

__all__ = ["Candidate", "find"]

import ast
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
import itertools

from pythoncheck.nodes import own_nodes
from survey.files import Module

LOOPS = (ast.For, ast.AsyncFor, ast.While)
NESTED = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
SCOPES = (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef)
RE_FUNCTIONS = frozenset({
    "compile", "findall", "finditer", "fullmatch", "match", "search",
    "split", "sub", "subn",
})
LIST_CALLS = frozenset({"list", "sorted"})
MEMBERSHIP = "list membership in a loop"
REGEX = "regex built in a loop"
FRONT = "front of a list in a loop"


@dataclass(frozen=True)
class Candidate:
    """One place that matches a candidate pattern.

    Attributes:
        pattern: The name of the pattern.
        path: The path of the file.
        line: The line, counted from 1.
    """

    pattern: str
    path: str
    line: int


def loop_nodes(loop: ast.AST) -> Iterator[ast.AST]:
    """Give the nodes run on each pass of a loop.

    Args:
        loop: A `for` or `while` loop.

    Yields:
        The nodes of its body, and of its test for a `while`. Nested
        functions and classes are left out.
    """
    roots = list(loop.body)
    if isinstance(loop, ast.While):
        roots.append(loop.test)
    for root in roots:
        yield root
        if not isinstance(root, NESTED):
            yield from own_nodes(root)


def makes_list(value: ast.AST) -> bool:
    """Say whether an expression makes a list.

    Args:
        value: The expression.

    Returns:
        True for a list display, a list comprehension, `list(...)` and
        `sorted(...)`.
    """
    if isinstance(value, (ast.List, ast.ListComp)):
        return True
    return (
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Name)
        and value.func.id in LIST_CALLS
    )


def plain_assignments(node: ast.AST) -> list[tuple[ast.AST, ast.AST]]:
    """Give the targets and value of an assignment statement.

    Args:
        node: Any node.

    Returns:
        Each target with the value assigned to it, for `x = value` and
        `x: type = value`, else nothing.
    """
    if isinstance(node, ast.Assign):
        return [(target, node.value) for target in node.targets]
    if isinstance(node, ast.AnnAssign) and node.value is not None:
        return [(node.target, node.value)]
    return []


def list_names(nodes: list[ast.AST]) -> frozenset[str]:
    """Give the names a scope binds only to lists.

    A name bound any other way, such as by a loop, an augmented
    assignment or a value that is not a list, is left out.

    Args:
        nodes: The nodes of the scope.

    Returns:
        The names whose every assignment makes a list.
    """
    pairs = list(itertools.chain.from_iterable(
        plain_assignments(node) for node in nodes
    ))
    plain = {id(target) for target, _ in pairs}
    lists, others = split_by_value(pairs)
    others.update(
        node.id for node in nodes if is_other_store(node, plain)
    )
    return frozenset(lists - others)


def split_by_value(
    pairs: list[tuple[ast.AST, ast.AST]],
) -> tuple[set[str], set[str]]:
    """Sort the names plainly assigned by whether the value is a list.

    Args:
        pairs: Each target with the value assigned to it.

    Returns:
        The names assigned a list, and the names assigned anything else.
    """
    named = [
        (target.id, makes_list(value)) for target, value in pairs
        if isinstance(target, ast.Name)
    ]
    lists = {name for name, is_list in named if is_list}
    return lists, {name for name, is_list in named if not is_list}


def is_other_store(node: ast.AST, plain: set[int]) -> bool:
    """Say whether a node binds a name other than by `name = value`.

    Args:
        node: The node.
        plain: The `id` of each target of a plain assignment.

    Returns:
        True for a stored name that is not such a target.
    """
    stored = isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)
    return stored and id(node) not in plain


def is_membership(node: ast.AST, names: frozenset[str]) -> bool:
    """Say whether a node tests membership of a list name.

    Args:
        node: The node.
        names: The names bound only to lists.

    Returns:
        True for `x in names` or `x not in names`.
    """
    if not isinstance(node, ast.Compare):
        return False
    return any(
        isinstance(op, (ast.In, ast.NotIn))
        and isinstance(right, ast.Name)
        and right.id in names
        for op, right in zip(node.ops, node.comparators, strict=True)
    )


def is_literal_regex(node: ast.AST) -> bool:
    """Say whether a node calls `re` with a literal pattern.

    Args:
        node: The node.

    Returns:
        True for a call such as `re.match("a+", text)`.
    """
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "re"
        and node.func.attr in RE_FUNCTIONS
        and bool(node.args)
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, (str, bytes))
    )


def is_front_change(node: ast.AST) -> bool:
    """Say whether a node takes from or adds to the front of a list.

    Args:
        node: The node.

    Returns:
        True for `x.pop(0)` and `x.insert(0, item)`.
    """
    is_method_call = (
        isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    )
    if not is_method_call:
        return False
    first = node.args[0] if node.args else None
    is_zero = isinstance(first, ast.Constant) and first.value == 0
    return node.func.attr in {"pop", "insert"} and is_zero


def pattern_of(node: ast.AST, names: frozenset[str]) -> str | None:
    """Say which pattern a node in a loop matches.

    Args:
        node: The node.
        names: The names bound only to lists in its scope.

    Returns:
        The name of the pattern, or None.
    """
    if is_membership(node, names):
        return MEMBERSHIP
    if is_literal_regex(node):
        return REGEX
    if is_front_change(node):
        return FRONT
    return None


def in_scope(scope: ast.AST, path: str) -> Iterator[Candidate]:
    """Find the candidates in the loops of one scope.

    Args:
        scope: A module or function.
        path: The path of the file.

    Yields:
        Each place that matches a pattern.
    """
    nodes = own_nodes(scope)
    names = list_names(nodes)
    for node in nodes_in_loops(nodes):
        pattern = pattern_of(node, names)
        if pattern is not None:
            yield Candidate(pattern, path, node.lineno)


def nodes_in_loops(nodes: list[ast.AST]) -> Iterator[ast.AST]:
    """Give the nodes run on each pass of each loop of a scope.

    Args:
        nodes: The nodes of the scope.

    Yields:
        The nodes of every loop, in the order of the loops.
    """
    for loop in nodes:
        if isinstance(loop, LOOPS):
            yield from loop_nodes(loop)


def scopes_of(modules: Sequence[Module]) -> Iterator[tuple[ast.AST, str]]:
    """Give each module and function of the measured files.

    Args:
        modules: The files of the survey.

    Yields:
        Each scope with the path of its file.
    """
    for module in modules:
        if module.measured and module.tree is not None:
            yield from (
                (node, module.path) for node in ast.walk(module.tree)
                if isinstance(node, SCOPES)
            )


def find(
    modules: Sequence[Module], reported: frozenset[tuple[str, int]]
) -> list[Candidate]:
    """Find the candidates in the measured files.

    Args:
        modules: The files of the survey.
        reported: The path and line of each PYT-RE-003 finding.

    Returns:
        The candidates, in file and line order, each place once.
    """
    found: set[Candidate] = set()
    for scope, path in scopes_of(modules):
        found.update(in_scope(scope, path))
    kept = (
        item for item in found
        if item.pattern != REGEX or (item.path, item.line) not in reported
    )
    return sorted(kept, key=lambda item: (
        item.path.encode("utf-8"), item.line, item.pattern,
    ))
