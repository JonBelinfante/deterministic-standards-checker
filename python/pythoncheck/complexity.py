# python-kind: library
"""Facts about the size and shape of a function (FUNC rules).

Each answer is counted from the syntax tree and never by running the
code. A function or class defined inside another is counted on its own,
so it adds nothing to the count of the one around it.
"""

__all__ = ["lines", "nesting", "parameters", "returns", "score"]

import ast

DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
DECISIONS = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.IfExp,
    ast.Assert,
    ast.match_case,
)
BLOCKS = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.With,
    ast.AsyncWith,
    ast.Try,
    ast.TryStar,
    ast.Match,
)
SELF_NAMES = ("self", "cls")


def score(function: ast.AST) -> int:
    """Count the cyclomatic complexity of a function.

    The count is 1 for the function, plus 1 for each `if` and `elif`,
    `for`, `while`, `except`, conditional expression, `assert`, `case`,
    comprehension `for` and comprehension `if`, plus 1 for each extra
    operand of `and` or `or`.

    Args:
        function: A function definition.

    Returns:
        The count.
    """
    total = 1
    pending = list(ast.iter_child_nodes(function))
    while pending:
        node = pending.pop()
        if isinstance(node, DEFINITIONS):
            continue
        total += weight(node)
        pending.extend(ast.iter_child_nodes(node))
    return total


def weight(node: ast.AST) -> int:
    """Say what a node adds to the complexity of its function.

    Args:
        node: The syntax node.

    Returns:
        What the node adds to the count, 0 or 1.
    """
    if isinstance(node, DECISIONS):
        return 1
    if isinstance(node, ast.comprehension):
        return 1 + len(node.ifs)
    if isinstance(node, ast.BoolOp):
        return len(node.values) - 1
    return 0


def lines(function: ast.AST) -> int:
    """Count the lines from the `def` line to the last line.

    Decorators are not counted.

    Args:
        function: A function definition.

    Returns:
        The number of lines.
    """
    return function.end_lineno - function.lineno + 1


def parameters(function: ast.AST) -> int:
    """Count the parameters that are not keyword-only.

    A first `self` or `cls` is not counted. More parameters go after a
    `*`, where they are keyword-only and are not counted (FUNC-003).

    Args:
        function: A function definition.

    Returns:
        The number of parameters, `*args` and `**kwargs` included.
    """
    arguments = function.args
    positional = arguments.posonlyargs + arguments.args
    total = len(positional)
    total += (arguments.vararg is not None) + (arguments.kwarg is not None)
    if positional and positional[0].arg in SELF_NAMES:
        total -= 1
    return total


def returns(function: ast.AST) -> int:
    """Count the `return` statements of a function.

    Args:
        function: A function definition.

    Returns:
        The number of `return` statements, leaving out nested functions.
    """
    total = 0
    pending = list(ast.iter_child_nodes(function))
    while pending:
        node = pending.pop()
        if isinstance(node, DEFINITIONS):
            continue
        total += isinstance(node, ast.Return)
        pending.extend(ast.iter_child_nodes(node))
    return total


def nesting(function: ast.AST) -> int:
    """Find the deepest block nesting of a function.

    The blocks are `if`, `for`, `while`, `with`, `try` and `match`. An
    `elif` is on the level of its `if`.

    Args:
        function: A function definition.

    Returns:
        0 for a function with no block, and 1 for one block.
    """
    return deepest(function.body, 0)


def deepest(statements: list[object], depth: int) -> int:
    """Find the deepest nesting of a list of statements.

    Args:
        statements: The statements.
        depth: The depth.

    Returns:
        The deepest nesting of a list of statements.
    """
    return max((reach(item, depth) for item in statements), default=depth)


def reach(statement: ast.AST, depth: int) -> int:
    """Find the deepest nesting that a statement and its parts reach.

    Args:
        statement: The statement.
        depth: The depth.

    Returns:
        The deepest nesting that a statement and its parts reach.
    """
    if not isinstance(statement, BLOCKS):
        return depth
    found = [deepest(group, depth + 1) for group in groups(statement)]
    if is_elif(statement):
        found.append(reach(statement.orelse[0], depth))
    return max(found, default=depth + 1)


def groups(statement: ast.AST) -> list[object]:
    """List the bodies of a block statement, leaving out an `elif`.

    Args:
        statement: The statement.

    Returns:
        The bodies of a block statement, leaving out an `elif`.
    """
    found = [getattr(statement, "body", [])]
    found += [getattr(statement, "finalbody", [])]
    if not is_elif(statement):
        found.append(getattr(statement, "orelse", []))
    found += [handler.body for handler in getattr(statement, "handlers", [])]
    found += [case.body for case in getattr(statement, "cases", [])]
    return found


def is_elif(statement: ast.AST) -> bool:
    """Say whether the only statement is in an `else` an `elif`.

    Args:
        statement: The statement.

    Returns:
        True when the only statement is in an `else` an `elif`, not a
        nested `if`.
    """
    if not isinstance(statement, ast.If) or len(statement.orelse) != 1:
        return False
    inner = statement.orelse[0]
    same_column = inner.col_offset == statement.col_offset
    return isinstance(inner, ast.If) and same_column
