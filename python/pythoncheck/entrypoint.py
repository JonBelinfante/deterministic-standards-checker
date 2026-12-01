# python-kind: library
"""Facts about the entry point of a file: `main()`, the guard and exits.

A script ends with `main()` and a `__main__` guard that exits with its
result. These functions say whether a statement is the guard, a call of
`main`, or an exit, and which nodes lie inside `main()`.
"""

__all__ = [
    "exits_with_main",
    "inside_main",
    "is_exact_guard",
    "is_exit_statement",
    "is_main_call",
    "is_sys_exit",
    "is_system_exit",
    "mentions_main",
]

import ast

from pythoncheck import nodes


def inside_main(tree: ast.Module, *, guarded: bool) -> set[int]:
    """Collect the identity of every node in `main()`.

    Args:
        tree: The syntax tree of a file.
        guarded: Whether the `__main__` block counts as `main()`.

    Returns:
        The identities of the nodes of each function called `main`, and
        of the body of each `__main__` block when `guarded` is true.
    """
    found: set[int] = set()
    functions = (ast.FunctionDef, ast.AsyncFunctionDef)
    for node in ast.walk(tree):
        if isinstance(node, functions) and node.name == "main":
            roots = [node]
        elif guarded and mentions_main(node):
            roots = node.body
        else:
            continue
        for root in roots:
            found.update(id(part) for part in ast.walk(root))
    return found


def mentions_main(statement: ast.AST) -> bool:
    """Say whether a statement is an `if` that compares `__name__`.

    The comparison may be in either order and with any operator, so that
    a guard written in an unusual way is still found.

    Args:
        statement: The statement.

    Returns:
        True when a statement is an `if` that compares `__name__` with
        `"__main__"`.
    """
    if not isinstance(statement, ast.If):
        return False
    test = statement.test
    if not isinstance(test, ast.Compare):
        return False
    parts = [test.left, *test.comparators]
    return any(nodes.is_name(part, "__name__") for part in parts) and any(
        nodes.is_text(piece, "__main__") for piece in parts
    )


def is_exact_guard(statement: ast.AST) -> bool:
    """Say whether a statement is exactly `if __name__ == "__main__":`.

    Args:
        statement: The statement.

    Returns:
        True when a statement is exactly `if __name__ == "__main__":`
        with no `else`.
    """
    if not mentions_main(statement) or statement.orelse:
        return False
    test = statement.test
    return (
        len(test.ops) == 1
        and isinstance(test.ops[0], ast.Eq)
        and nodes.is_name(test.left, "__name__")
        and nodes.is_text(test.comparators[0], "__main__")
    )


def is_main_call(node: ast.AST) -> bool:
    """Say whether a node is the call `main()` with no arguments.

    Args:
        node: The syntax node.

    Returns:
        True when a node is the call `main()` with no arguments.
    """
    return (
        isinstance(node, ast.Call)
        and nodes.is_name(node.func, "main")
        and not node.args
        and not node.keywords
    )


def is_exit_statement(statement: ast.AST) -> bool:
    """Say whether a statement is `sys.exit(main())`.

    Args:
        statement: The statement.

    Returns:
        True when a statement is `sys.exit(main())` or `raise
        SystemExit(main())`.
    """
    if isinstance(statement, ast.Raise):
        return is_system_exit(statement)
    return isinstance(statement, ast.Expr) and is_sys_exit(statement.value)


def is_system_exit(statement: ast.Raise) -> bool:
    """Say whether a `raise` is `raise SystemExit(main())`.

    Args:
        statement: The statement.

    Returns:
        True when a `raise` is the statement `raise SystemExit(main())`.
    """
    call = statement.exc
    if statement.cause is not None or not isinstance(call, ast.Call):
        return False
    return nodes.is_name(call.func, "SystemExit") and exits_with_main(call)


def is_sys_exit(call: ast.AST) -> bool:
    """Say whether a node is the call `sys.exit(main())`.

    Args:
        call: The call.

    Returns:
        True when a node is the call `sys.exit(main())`.
    """
    if not isinstance(call, ast.Call):
        return False
    func = call.func
    return (
        isinstance(func, ast.Attribute)
        and func.attr == "exit"
        and nodes.is_name(func.value, "sys")
        and exits_with_main(call)
    )


def exits_with_main(call: ast.Call) -> bool:
    """Say whether a call takes one argument, and is it `main()`.

    Args:
        call: The call.

    Returns:
        True when a call takes one argument, and is it `main()`.
    """
    return (
        len(call.args) == 1
        and not call.keywords
        and is_main_call(call.args[0])
    )
