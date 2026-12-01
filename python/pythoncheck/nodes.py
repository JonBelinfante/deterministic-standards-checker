# python-kind: library
"""Facts about syntax nodes.

They cover names, the main guard, docstrings and the statements that may
stand at module level.
"""

__all__ = [
    "DEFINITIONS",
    "IMPORTS",
    "all_annotations",
    "all_statements",
    "allowed_at_top",
    "annotation_roots",
    "assigned",
    "defined_names",
    "call_name",
    "dunder_assignment",
    "exits_with_main",
    "is_docstring",
    "is_exact_guard",
    "is_exit_statement",
    "is_literal",
    "is_mutable",
    "is_main_call",
    "is_name",
    "is_sys_exit",
    "is_system_exit",
    "is_text",
    "is_text_constant",
    "mentions_main",
    "names_only",
    "own_nodes",
    "type_checking",
]

import ast
import itertools

from pythoncheck import names

DEFINITIONS = (
    ast.FunctionDef,
    ast.AsyncFunctionDef,
    ast.ClassDef,
    ast.TypeAlias,
)
IMPORTS = (ast.Import, ast.ImportFrom)
MUTABLE_CALLS = frozenset(
    {"list", "dict", "set", "bytearray", "deque", "defaultdict"}
)
TYPE_CHECKING = "TYPE_CHECKING"


def is_name(node: ast.AST, name: str) -> bool:
    """Say whether a node is the plain name `name`.

    Args:
        node: The syntax node.
        name: The name.

    Returns:
        True when a node is the plain name `name`.
    """
    return isinstance(node, ast.Name) and node.id == name


def is_number(node: ast.AST, value: int) -> bool:
    """Say whether a node is the whole number `value`.

    Args:
        node: The node to test.
        value: The number to look for.

    Returns:
        True for an integer constant that equals `value`.
    """
    return (isinstance(node, ast.Constant)
            and isinstance(node.value, int)
            and not isinstance(node.value, bool) and node.value == value)


def is_text(node: ast.AST, text: str) -> bool:
    """Say whether a node is the string constant `text`.

    Args:
        node: The syntax node.
        text: The text.

    Returns:
        True when a node is the string constant `text`.
    """
    return isinstance(node, ast.Constant) and node.value == text


def literal_parts(node: ast.AST) -> list[object] | None:
    """Give the parts of a literal node.

    Or None for a node that is not one.

    A constant has no parts. A container has its items, and an operation
    has its operands.

    Args:
        node: The syntax node.

    Returns:
        The parts of a literal node, or None for a node that is not one.
    """
    if isinstance(node, ast.Constant):
        return []
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return list(node.elts)
    if isinstance(node, ast.Dict):
        parts = [*node.keys, *node.values]
        return None if None in parts else parts
    if isinstance(node, ast.UnaryOp):
        return [node.operand]
    if isinstance(node, ast.BinOp):
        return [node.left, node.right]
    return None


def is_literal(node: ast.AST) -> bool:
    """Say whether a node is a literal value, built only from literals.

    A number, a string, a constant, a tuple, list, set or dictionary of
    literals, and arithmetic on literals are literal. A name and a call
    are not.

    Args:
        node: The syntax node.

    Returns:
        True when a node is a literal value, built only from literals.
    """
    parts = literal_parts(node)
    return parts is not None and all(is_literal(part) for part in parts)


def annotation_roots(node: ast.AST) -> list[object]:
    """Give the annotations that a node carries.

    Args:
        node: The syntax node.

    Returns:
        The annotations that a node carries.
    """
    if isinstance(node, ast.arg):
        return [node.annotation] if node.annotation else []
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return [node.returns] if node.returns else []
    if isinstance(node, ast.AnnAssign):
        return [node.annotation]
    return []


def all_annotations(tree: ast.Module) -> list[object]:
    """List every annotation of a module, in the order of the tree.

    Args:
        tree: The syntax tree of a file.

    Returns:
        Every annotation of a module, in the order of the tree.
    """
    return list(itertools.chain.from_iterable(
        annotation_roots(node) for node in ast.walk(tree)
    ))


def call_name(node: ast.AST) -> str:
    """Give the name that a call or a reference uses, if it has one.

    Args:
        node: The syntax node.

    Returns:
        The name that a call or a reference uses, if it has one.
    """
    if isinstance(node, ast.Call):
        node = node.func
    if isinstance(node, ast.Name):
        return node.id
    return node.attr if isinstance(node, ast.Attribute) else ""


def loop_iterables(tree: ast.Module) -> list[ast.AST]:
    """List what each loop and each comprehension runs over.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The iterated expressions, loops first and then comprehensions.
    """
    found = [node.iter for node in ast.walk(tree)
             if isinstance(node, (ast.For, ast.AsyncFor))]
    comprehensions = (ast.ListComp, ast.SetComp, ast.DictComp,
                      ast.GeneratorExp)
    for node in ast.walk(tree):
        if isinstance(node, comprehensions):
            found.extend(item.iter for item in node.generators)
    return found


def walk_outside(
    root: ast.AST, stops: tuple[type[ast.AST], ...]
) -> list[ast.AST]:
    """List what lies under a node, without entering some kinds of node.

    Args:
        root: The node to look under.
        stops: The node classes that are listed but not entered.

    Returns:
        The descendants of `root`, in no fixed order.
    """
    found = []
    pending = list(ast.iter_child_nodes(root))
    while pending:
        node = pending.pop()
        found.append(node)
        if not isinstance(node, stops):
            pending.extend(ast.iter_child_nodes(node))
    return found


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


def assignment_targets(statement: ast.AST) -> list[ast.AST]:
    """List what a statement assigns to, with tuples and lists opened.

    Args:
        statement: Any node.

    Returns:
        The targets of an `Assign`, `AugAssign` or `AnnAssign`, and an
        empty list for any other node.
    """
    if isinstance(statement, ast.Assign):
        pending = list(statement.targets)
    elif isinstance(statement, (ast.AugAssign, ast.AnnAssign)):
        pending = [statement.target]
    else:
        return []
    found = []
    while pending:
        item = pending.pop()
        if isinstance(item, (ast.Tuple, ast.List)):
            pending.extend(item.elts)
        elif isinstance(item, ast.Starred):
            pending.append(item.value)
        else:
            found.append(item)
    return found


def own_nodes(function: ast.AST) -> list[ast.AST]:
    """List the nodes of a function, leaving out the code inside others.

    Args:
        function: A function definition.

    Returns:
        The nodes of its body. A function, a class or a lambda inside it
        is one node, and what it holds is not listed.
    """
    found = []
    pending = list(ast.iter_child_nodes(function))
    while pending:
        node = pending.pop()
        found.append(node)
        inner = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
                 ast.Lambda)
        if not isinstance(node, inner):
            pending.extend(ast.iter_child_nodes(node))
    return found


def is_mutable(value: ast.AST) -> bool:
    """Say whether a value is a mutable display.

    Args:
        value: An expression.

    Returns:
        True for a list, dictionary or set display or comprehension, and
        for a call of `list`, `dict`, `set` and the like.
    """
    displays = (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp,
                ast.SetComp)
    if isinstance(value, displays):
        return True
    return isinstance(value, ast.Call) and (
        call_name(value) in MUTABLE_CALLS)


def is_text_constant(node: ast.AST) -> bool:
    """Say whether a node is a string constant.

    Args:
        node: The syntax node.

    Returns:
        True when a node is a string constant.
    """
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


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
    return any(is_name(part, "__name__") for part in parts) and any(
        is_text(piece, "__main__") for piece in parts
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
        and is_name(test.left, "__name__")
        and is_text(test.comparators[0], "__main__")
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
        and is_name(node.func, "main")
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
    return is_name(call.func, "SystemExit") and exits_with_main(call)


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
        and is_name(func.value, "sys")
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


def names_only(target: ast.AST) -> bool:
    """Say whether a target is a name, or names in a tuple or list.

    Args:
        target: The assignment target.

    Returns:
        True when a target is a name, or names in a tuple or list, with
        a star.
    """
    if isinstance(target, ast.Name):
        return True
    if isinstance(target, ast.Starred):
        return names_only(target.value)
    if isinstance(target, (ast.Tuple, ast.List)):
        return all(names_only(item) for item in target.elts)
    return False


def type_checking(test: ast.AST) -> bool:
    """Say whether a test is `TYPE_CHECKING` or `typing.TYPE_CHECKING`.

    Args:
        test: The test.

    Returns:
        True when a test is `TYPE_CHECKING` or `typing.TYPE_CHECKING`.
    """
    if isinstance(test, ast.Attribute):
        return test.attr == TYPE_CHECKING and is_name(test.value, "typing")
    return is_name(test, TYPE_CHECKING)


def is_docstring(statement: ast.AST) -> bool:
    """Say whether a statement is an expression.

    Args:
        statement: The statement.

    Returns:
        True when a statement is an expression that is a string
        constant.
    """
    if not isinstance(statement, ast.Expr):
        return False
    value = statement.value
    return isinstance(value, ast.Constant) and isinstance(value.value, str)


def dunder_assignment(statement: ast.AST) -> bool:
    """Say whether a statement assigns to a name like `__all__`.

    Args:
        statement: The statement.

    Returns:
        True when a statement assigns to a name like `__all__`.
    """
    if isinstance(statement, ast.Assign):
        targets = statement.targets
    elif isinstance(statement, (ast.AnnAssign, ast.AugAssign)):
        targets = [statement.target]
    else:
        return False
    return any(
        isinstance(item, ast.Name)
        and names.is_dunder(item.id)
        for item in targets
    )


def assigned(target: ast.AST) -> str:
    """Give the name that a target assigns, or an empty string.

    Args:
        target: The assignment target.

    Returns:
        The name that a target assigns, or an empty string.
    """
    return target.id if isinstance(target, ast.Name) else ""


def all_statements(tree: ast.Module) -> list[object]:
    """List the module-level statements that assign to `__all__`.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The module-level statements that assign to `__all__`.
    """
    found = []
    for statement in tree.body:
        if isinstance(statement, ast.Assign):
            targets = statement.targets
        elif isinstance(statement, (ast.AugAssign, ast.AnnAssign)):
            targets = [statement.target]
        else:
            continue
        if any(is_name(target, "__all__") for target in targets):
            found.append(statement)
    return found


def defined_names(tree: ast.Module) -> set[object]:
    """Collect the names that the module defines at its top level.

    A function, a class, a type alias and an assigned name are
    definitions. An imported name is not.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The names that the module defines at its top level.
    """
    found = set()
    for statement in tree.body:
        if isinstance(statement, DEFINITIONS):
            found.add(statement.name.id if isinstance(
                statement, ast.TypeAlias) else statement.name)
        elif isinstance(statement, ast.Assign):
            found.update(assigned(item) for item in statement.targets)
        elif isinstance(statement, ast.AnnAssign):
            found.add(assigned(statement.target))
    return found


def allowed_at_top(statement: ast.AST, *, first: bool) -> bool:
    """May a statement stand at module level, outside any function?.

    Imports, definitions, assignments to names, the docstring and an `if
    TYPE_CHECKING:` block may.

    Args:
        statement: A statement of the module body.
        first: Whether it is the first statement, where a docstring
            goes.

    Returns:
        True when the statement runs no code of its own.
    """
    if isinstance(statement, IMPORTS + DEFINITIONS):
        return True
    if isinstance(statement, ast.Assign):
        return all(names_only(item) for item in statement.targets)
    if isinstance(statement, ast.AnnAssign):
        return names_only(statement.target)
    if isinstance(statement, ast.AugAssign):
        return is_name(statement.target, "__all__")
    if isinstance(statement, ast.If):
        return type_checking(statement.test)
    return first and is_docstring(statement)
