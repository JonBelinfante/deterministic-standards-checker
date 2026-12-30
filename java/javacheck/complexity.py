# python-kind: library
"""A method's complexity, lines, nesting, returns and parameters.

The complexity is the Checkstyle 14.5.0 count that FUNC-001 spells out.
The walks below keep their own stack, so a body 10,000 levels deep needs
no recursion. A class declared inside a method is not entered: its
methods are counted on their own. Nothing here judges a number.
"""

__all__ = ["complexity", "levels", "lines", "nesting", "parameters", "returns"]

from collections.abc import Iterator, Sequence

from javacheck.syntax.tree_base import Node, child_nodes
from javacheck.syntax.tree_decls import (
    CompactConstructorDecl,
    ConstructorDecl,
    Initializer,
    MethodDecl,
)
from javacheck.syntax.tree_exprs import (
    AndChain,
    ClassCreation,
    Conditional,
    Lambda,
    OrChain,
)
from javacheck.syntax.tree_stmts import (
    CatchClause,
    DoStatement,
    ForEachStatement,
    ForStatement,
    IfBranch,
    IfChain,
    LocalClassStatement,
    ReturnStatement,
    SwitchCase,
    SwitchExpression,
    SwitchStatement,
    SynchronizedStatement,
    TryStatement,
    WhileStatement,
)

_CONTROL = (
    IfChain,
    ForStatement,
    ForEachStatement,
    WhileStatement,
    DoStatement,
    SwitchStatement,
    TryStatement,
    SynchronizedStatement,
)
_LEVELLED = (*_CONTROL, SwitchExpression)
_ONE_EACH = (
    IfBranch,
    ForStatement,
    ForEachStatement,
    WhileStatement,
    DoStatement,
    CatchClause,
    Conditional,
    SwitchStatement,
    SwitchExpression,
)
_UNITS = (MethodDecl, ConstructorDecl, CompactConstructorDecl, Initializer)


def _body(unit: Node) -> Node | None:
    if isinstance(unit, _UNITS):
        return unit.body
    raise TypeError("a method, constructor or initialiser is needed")


def _is_closed(parent: Node, *, enter_lambdas: bool) -> bool:
    return isinstance(parent, LocalClassStatement) or (
        isinstance(parent, Lambda) and not enter_lambdas
    )


def _children(parent: Node, *, enter_lambdas: bool) -> tuple[Node, ...]:
    if _is_closed(parent, enter_lambdas=enter_lambdas):
        return ()
    if not isinstance(parent, ClassCreation):
        return child_nodes(parent)
    # The arguments belong to the method, the class body does not.
    members = {id(member) for member in parent.body or ()}
    return tuple(
        found for found in child_nodes(parent) if id(found) not in members
    )


def _depth_below(
    parent: Node, child: Node, depth: int, control: tuple[type[object], ...]
) -> int:
    if isinstance(parent, IfChain) and child is parent.otherwise:
        return depth + (0 if isinstance(child, IfChain) else 1)
    return depth + (1 if isinstance(parent, control) else 0)


def _scan(
    unit: Node,
    *,
    enter_lambdas: bool,
    control: tuple[type[object], ...] = _CONTROL,
) -> Iterator[tuple[Node, int]]:
    # Give each node of a unit body with the control depth around it.
    #
    # Args:
    #     unit: A method, constructor or initialiser.
    #     enter_lambdas: Whether the bodies of lambdas are entered.
    #     control: The kinds of node that add a level.
    #
    # Yields:
    #     Each node of the body (not the body itself), with the number
    #     of
    #     control statements that enclose it, an `else if` not counting.
    body = _body(unit)
    pending = [] if body is None else [(body, 0)]
    while pending:
        found, depth = pending.pop()
        children = _children(found, enter_lambdas=enter_lambdas)
        pending.extend(
            (child, _depth_below(found, child, depth, control))
            for child in reversed(children)
        )
        yield found, depth


def _points(found: Node) -> int:
    if isinstance(found, SwitchCase):
        return int(bool(found.labels)) + int(found.guard is not None)
    if isinstance(found, (AndChain, OrChain)):
        return len(found.operators)
    return int(isinstance(found, _ONE_EACH))


def complexity(unit: Node) -> int:
    """Count the cyclomatic complexity as Checkstyle 14.5.0 does.

    Args:
        unit: A method, constructor, compact constructor or initialiser.

    Returns:
        1, plus 1 for each switch, case label (a plain default counts
        0), guard, if, for, while, do, catch, `?:`, `&&` and `||` in the
        body, lambdas included and classes declared inside left out. A
        method with no body gives 1.

    Raises:
        TypeError: The node is not a method, constructor or initialiser.
    """
    return 1 + sum(
        _points(found) for found, _ in _scan(unit, enter_lambdas=True)
    )


def nesting(unit: Node) -> int:
    """Count the deepest nesting of control statements.

    Args:
        unit: A method, constructor, compact constructor or initialiser.

    Returns:
        The most `if`, `for`, `while`, `do`, `switch` (statement), `try`
        and `synchronized` statements one inside another: an `else if`
        is not a new level, a lambda body continues the count and a
        class declared inside is left out. 0 when there is none.

    Raises:
        TypeError: The node is not a method, constructor or initialiser.
    """
    levels = [
        depth + 1
        for found, depth in _scan(unit, enter_lambdas=True)
        if isinstance(found, _CONTROL)
    ]
    return max(levels, default=0)


def returns(unit: Node) -> int:
    """Count the `return` statements of a method.

    Args:
        unit: A method, constructor, compact constructor or initialiser.

    Returns:
        The returns in the body, those of lambdas and of classes
        declared inside left out.

    Raises:
        TypeError: The node is not a method, constructor or initialiser.
    """
    return sum(
        isinstance(found, ReturnStatement)
        for found, _ in _scan(unit, enter_lambdas=False)
    )


def parameters(unit: Node) -> int:
    """Count the parameters of a method or constructor.

    Args:
        unit: A method, constructor, compact constructor or initialiser.

    Returns:
        The number of parameters. A compact constructor and an
        initialiser have none: the components of a record are not
        parameters.

    Raises:
        TypeError: The node is not a method, constructor or initialiser.
    """
    _body(unit)
    return (
        len(unit.parameters)
        if isinstance(unit, (MethodDecl, ConstructorDecl))
        else 0
    )


def lines(unit: Node, line_of_token: Sequence[int]) -> int:
    """Count the lines from the first token of a unit to its last.

    Args:
        unit: A method, constructor, compact constructor or initialiser.
            Its first token is its first annotation or modifier, and
            its last token is the closing brace.
        line_of_token: The line of each token, by token index.

    Returns:
        The number of lines, blank and comment lines between included.

    Raises:
        TypeError: The node is not a method, constructor or initialiser.
    """
    _body(unit)
    return line_of_token[unit.last] - line_of_token[unit.first] + 1


def levels(unit: Node) -> int:
    """Count the deepest nesting, a `switch` expression being a level.

    Args:
        unit: A method, constructor, compact constructor or initialiser.

    Returns:
        The most `if`, `for`, `while`, `do`, `switch` (statement or
        expression), `try` and `synchronized` one inside another: an
        `else if` is not a new level, code in a `catch` or `finally` is
        nested in its `try`, a lambda body continues the count and a
        class declared inside is left out. 0 when there is none.

    Raises:
        TypeError: The node is not a method, constructor or initialiser.
    """
    deepest = [
        depth + 1
        for found, depth in _scan(unit, enter_lambdas=True, control=_LEVELLED)
        if isinstance(found, _LEVELLED)
    ]
    return max(deepest, default=0)
