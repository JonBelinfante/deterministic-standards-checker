# python-kind: library
"""Facts about scopes: the records of a reading of a module.

A scope holds bindings, a read names a place where a name is used, and
an analysis is the result of reading a whole module. The queries that
answer the SCOPE rules are in `scopes.py`; the reader is in
`scope_builder.py`.
"""

from __future__ import annotations

__all__ = [
    "Analysis",
    "Binding",
    "Capture",
    "FUNCTIONS",
    "IMPLICIT",
    "LOCAL_KINDS",
    "LOOP_KINDS",
    "PARSE_FAULTS",
    "RECURSION_LIMIT",
    "REDEFINED_KINDS",
    "Read",
    "Reassignment",
    "Redefinition",
    "Scope",
    "all_arguments",
    "finish",
    "place",
]

import ast
from dataclasses import dataclass, field

RECURSION_LIMIT = 20000
IMPLICIT = frozenset(
    {
        "__builtins__", "__cached__", "__class__", "__doc__", "__file__",
        "__loader__", "__module__", "__name__", "__package__", "__path__",
        "__qualname__", "__spec__",
    }
)
LOCAL_KINDS = frozenset(
    {
        "assign", "unpack", "annassign", "augassign", "walrus", "with",
        "except", "match",
    }
)
REDEFINED_KINDS = frozenset(
    {"assign", "unpack", "annassign", "walrus", "def", "class", "import"}
)
LOOP_KINDS = ("for", "comprehension")
FUNCTIONS = ("function", "lambda")
PARSE_FAULTS = (SyntaxError, ValueError, RecursionError, MemoryError)


@dataclass(eq=False)
class Scope:
    """A place where names are bound.

    Attributes:
        kind: "module", "class", "function", "lambda", "comprehension"
            or "type" (the scope of the type parameters of a
            definition).
        node: The syntax node that opens the scope.
        parent: The scope around it, or None for the module.
        bindings: The bindings by name, in the order they are made.
        declared_global: Names declared `global` in this scope.
        declared_nonlocal: Names declared `nonlocal` in this scope.
    """

    kind: str
    node: ast.AST
    parent: Scope | None
    bindings: dict[str, object] = field(default_factory=dict)
    declared_global: set[object] = field(default_factory=set)
    declared_nonlocal: set[object] = field(default_factory=set)


@dataclass(frozen=True, eq=False)
class Binding:
    """A place where a name is given a value.

    Attributes:
        name: The name.
        kind: "import", "future", "param", "assign", "unpack",
            "annassign", "augassign", "walrus", "for", "comprehension",
            "with", "except", "match", "def", "class", "alias",
            "typeparam" or "global".
        node: The node that carries the position of the binding.
        scope: The scope that holds the name.
        statement: The statement that makes the binding.
        block: The number of the list of statements it is in.
        after: The line and column where the binding takes effect, the
            end of its statement.
    """

    name: str
    kind: str
    node: ast.AST
    scope: Scope
    statement: ast.AST
    block: int
    after: tuple[object, ...]

    @property
    def position(self) -> tuple[object, ...]:
        """The line and column of the node.

        Returns:
            The line and column.
        """
        return place(self.node)


@dataclass(eq=False)
class Read:
    """A place where a name is used.

    Attributes:
        name: The name.
        node: The node that carries the position of the read.
        scope: The scope the read is in.
        strict: False for a name found in a string annotation.
        home: The scope that binds the name, or None.
        status: "scope" when a scope binds it, "builtin" when it is a
            builtin or an implicit name, and "undefined" otherwise.
    """

    name: str
    node: ast.AST
    scope: Scope
    strict: bool
    home: Scope | None = None
    status: str = "undefined"


@dataclass(frozen=True)
class Analysis:
    """The result of reading a module.

    Attributes:
        scopes: Every scope, in tree order, the module first.
        bindings: Every binding, in tree order.
        reads: Every read, in tree order.
        uses: The reads by (home scope, name).
        exported: The names listed in `__all__`.
        wildcard: Whether a `from x import *` was found.
    """

    scopes: tuple[object, ...]
    bindings: tuple[object, ...]
    reads: tuple[object, ...]
    uses: dict[str, object]
    exported: frozenset[object]
    wildcard: bool


@dataclass(frozen=True)
class Redefinition:
    """A name bound twice in one block with no use between.

    Attributes:
        first: The first binding.
        second: The binding that replaces it.
    """

    first: Binding
    second: Binding


@dataclass(frozen=True)
class Capture:
    """A function made in a loop that reads the loop variable.

    Attributes:
        function: The function or lambda node.
        loop: The binding of the loop variable.
        read: The first read of it inside the function.
    """

    function: ast.AST
    loop: Binding
    read: Read


@dataclass(frozen=True)
class Reassignment:
    """A loop variable bound again inside its own loop.

    Attributes:
        loop: The binding of the loop variable.
        again: The binding inside the loop body.
    """

    loop: Binding
    again: Binding


def place(node: ast.AST) -> tuple[object, ...]:
    """Give the line and column where a node starts.

    Args:
        node: The syntax node.

    Returns:
        The line and column where a node starts.
    """
    return (node.lineno, node.col_offset)


def finish(node: ast.AST) -> tuple[object, ...]:
    """Give the line and column where a node ends.

    Args:
        node: The syntax node.

    Returns:
        The line and column where a node ends.
    """
    return (node.end_lineno, node.end_col_offset)


def all_arguments(arguments: ast.arguments) -> list[object]:
    """List every parameter of a signature, in the order it is written.

    Args:
        arguments: The arguments.

    Returns:
        Every parameter of a signature, in the order it is written.
    """
    found = arguments.posonlyargs + arguments.args
    found = found + [arguments.vararg] + arguments.kwonlyargs
    return [item for item in found + [arguments.kwarg] if item is not None]
