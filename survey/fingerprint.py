# python-kind: library
"""Fingerprints of code that ignore what does not change its shape.

A fingerprint is a digest of the syntax tree of a run of statements,
with positions and docstrings left out. Four levels say how much more
is left out:

- `EXACT` keeps every name and value.
- `VALUES` replaces each constant with its type.
- `NAMES` also renames every identifier in order of first use, `v0`,
  `v1` and so on, but keeps the name of a function where it is called.
- `ALL` renames the called names too.

Two runs equal at `ALL` but not at `NAMES` differ in what they call: the
call could be passed in. Two runs equal at `VALUES` differ only in their
values: a function with parameters could replace both.
"""

__all__ = [
    "ALL",
    "EXACT",
    "LEVELS",
    "NAMES",
    "VALUES",
    "Fingerprint",
    "bodies",
    "fingerprint",
    "is_docstring",
    "statement_lists",
]

import ast
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
import hashlib

EXACT = "exact"
VALUES = "values"
NAMES = "names"
ALL = "all"
LEVELS = (EXACT, VALUES, NAMES, ALL)
RANK = {level: index for index, level in enumerate(LEVELS)}
IDENTIFIER_FIELDS = frozenset({"id", "arg", "attr", "name", "asname"})
CALLED_FIELDS = frozenset({"id", "attr"})
SKIPPED_FIELDS = frozenset({"ctx", "type_comment", "kind"})
DIGEST_LENGTH = 20


@dataclass(frozen=True)
class Fingerprint:
    """The digest of a run of statements and its size.

    Attributes:
        digest: A hex digest of the shape at one level.
        nodes: The number of syntax nodes the shape counts.
    """

    digest: str
    nodes: int


def is_docstring(statement: ast.AST) -> bool:
    """Say whether a statement is a bare string, such as a docstring.

    Args:
        statement: The statement.

    Returns:
        True when the statement is a string and nothing else.
    """
    return (
        isinstance(statement, ast.Expr)
        and isinstance(statement.value, ast.Constant)
        and isinstance(statement.value.value, str)
    )


def bodies(node: ast.AST) -> list[object]:
    """Give the fields of a node that may hold statements.

    Args:
        node: Any node.

    Returns:
        Its `body`, `orelse` and `finalbody`, or None for each it lacks.
    """
    return [
        getattr(node, "body", None),
        getattr(node, "orelse", None),
        getattr(node, "finalbody", None),
    ]


def statements_in(value: object) -> list[ast.stmt]:
    """Give the statements of a field, without bare strings.

    Args:
        value: The value of a field.

    Returns:
        The statements, or nothing when the field holds none.
    """
    if not isinstance(value, list):
        return []
    return [
        item for item in value
        if isinstance(item, ast.stmt) and not is_docstring(item)
    ]


def statement_lists(tree: ast.AST) -> Iterator[list[ast.stmt]]:
    """Give every list of statements in a tree, without its docstrings.

    Args:
        tree: The syntax tree.

    Yields:
        Each body, `else` and `finally` list that has a statement left.
    """
    for node in ast.walk(tree):
        for value in bodies(node):
            kept = statements_in(value)
            if kept:
                yield kept


class Shape:
    """Write the tokens of a shape at one level.

    Attributes:
        level: One of `LEVELS`.
        names: The new name of each identifier seen so far.
        tokens: The tokens written so far.
        nodes: The number of nodes visited so far.
    """

    def __init__(self, level: str) -> None:
        """Start an empty shape.

        Args:
            level: One of `LEVELS`.
        """
        self.level = RANK[level]
        self.names: dict[str, str] = {}
        self.tokens: list[str] = []
        self.nodes = 0

    def identifier(self, text: str, *, called: bool) -> str:
        """Give the token for an identifier.

        Args:
            text: The identifier.
            called: True when it is the name of a called function.

        Returns:
            The identifier, or its new name at the levels that rename.
        """
        keep = RANK[NAMES] if called else RANK[VALUES]
        if self.level <= keep:
            return text
        return self.names.setdefault(text, f"v{len(self.names)}")

    def constant(self, value: object) -> str:
        """Give the token for a constant.

        Args:
            value: The value of the constant.

        Returns:
            Its text at `EXACT`, else the name of its type.
        """
        if self.level == RANK[EXACT]:
            return repr(value)
        return type(value).__name__

    def visit(self, node: ast.AST, *, called: bool = False) -> None:
        """Write the tokens of a node and everything under it.

        Args:
            node: The node.
            called: True when the node is the function of a call.
        """
        self.nodes += 1
        self.tokens.append(type(node).__name__)
        for field, value in ast.iter_fields(node):
            if field not in SKIPPED_FIELDS:
                self.field(node, field, value, called=called)

    def field(
        self, node: ast.AST, field: str, value: object, *, called: bool
    ) -> None:
        """Write the tokens of one field of a node.

        Args:
            node: The node.
            field: The name of the field.
            value: The value of the field.
            called: True when the node is the function of a call.
        """
        if isinstance(value, ast.AST):
            is_function = isinstance(node, ast.Call) and field == "func"
            self.visit(value, called=is_function)
        elif isinstance(value, list):
            self.sequence(value)
        else:
            self.tokens.append(self.scalar(node, field, value, called=called))

    def scalar(
        self, node: ast.AST, field: str, value: object, *, called: bool
    ) -> str:
        """Give the token for a field that holds no node.

        Args:
            node: The node.
            field: The name of the field.
            value: The value of the field.
            called: True when the node is the function of a call.

        Returns:
            The token of a constant, an identifier or another value.
        """
        if isinstance(node, ast.Constant) and field == "value":
            return self.constant(value)
        if isinstance(value, str) and field in IDENTIFIER_FIELDS:
            name_is_called = called and field in CALLED_FIELDS
            return self.identifier(value, called=name_is_called)
        return repr(value)

    def sequence(self, items: list[object]) -> None:
        """Write the tokens of a list field, without docstrings.

        Args:
            items: The items of the list.
        """
        self.tokens.append("[")
        for item in items:
            if isinstance(item, ast.AST) and not is_docstring(item):
                self.visit(item)
            elif isinstance(item, str):
                self.tokens.append(self.identifier(item, called=False))
            elif not isinstance(item, ast.AST):
                self.tokens.append(repr(item))
        self.tokens.append("]")


def fingerprint(statements: Sequence[ast.AST], level: str) -> Fingerprint:
    """Give the fingerprint of a run of statements at one level.

    Args:
        statements: The statements, in order.
        level: One of `LEVELS`.

    Returns:
        The digest and the number of nodes.
    """
    shape = Shape(level)
    shape.sequence(list(statements))
    text = "\x1f".join(shape.tokens).encode("utf-8")
    digest = hashlib.sha256(text).hexdigest()[:DIGEST_LENGTH]
    return Fingerprint(digest, shape.nodes)
