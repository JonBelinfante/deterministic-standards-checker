# python-kind: test
"""Builders of small trees for the complexity tests."""

from javacheck.syntax import tree_decls, tree_exprs, tree_stmts, tree_types

NAME = tree_exprs.NameExpression(0, 0, 0)
TYPE = tree_types.ClassType(0, 0, ())
PARAM = tree_types.Parameter(0, 0, None, TYPE, False, 0, 0)


def block(*statements):
    """Make a `Block` node.

    Args:
        *statements: The statements of the body.

    Returns:
        The `Block` node.
    """
    return tree_stmts.Block(0, 0, statements)


def stmt(expression=NAME):
    """Make an `ExpressionStatement` node.

    Args:
        expression: The expression of the statement.

    Returns:
        The `ExpressionStatement` node.
    """
    return tree_stmts.ExpressionStatement(0, 0, expression)


def branch(body=None):
    """Make an `IfBranch` node.

    Args:
        body: The body statement.

    Returns:
        The `IfBranch` node.
    """
    return tree_stmts.IfBranch(0, 0, NAME, body or block())


def if_(body=None, branches=1, otherwise=None):
    """Make an `IfChain` node.

    Args:
        body: The body statement.
        branches: How many branches the statement has.
        otherwise: The statement after else, or None.

    Returns:
        The `IfChain` node.
    """
    return tree_stmts.IfChain(
        0, 0, tuple(branch(body) for _ in range(branches)), otherwise
    )


def for_(body=None):
    """Make a `ForStatement` node.

    Args:
        body: The body statement.

    Returns:
        The `ForStatement` node.
    """
    return tree_stmts.ForStatement(0, 0, (), None, (), body or block())


def foreach(body=None):
    """Make a `ForEachStatement` node.

    Args:
        body: The body statement.

    Returns:
        The `ForEachStatement` node.
    """
    return tree_stmts.ForEachStatement(
        0, 0, None, TYPE, 0, NAME, body or block()
    )


def while_(body=None):
    """Make a `WhileStatement` node.

    Args:
        body: The body statement.

    Returns:
        The `WhileStatement` node.
    """
    return tree_stmts.WhileStatement(0, 0, NAME, body or block())


def do_(body=None):
    """Make a `DoStatement` node.

    Args:
        body: The body statement.

    Returns:
        The `DoStatement` node.
    """
    return tree_stmts.DoStatement(0, 0, body or block(), NAME)


def sync(body=None):
    """Make a `SynchronizedStatement` node.

    Args:
        body: The body statement.

    Returns:
        The `SynchronizedStatement` node.
    """
    return tree_stmts.SynchronizedStatement(0, 0, NAME, body or block())


def catch(body=None):
    """Make a `CatchClause` node.

    Args:
        body: The body statement.

    Returns:
        The `CatchClause` node.
    """
    return tree_stmts.CatchClause(0, 0, None, (TYPE,), 0, body or block())


def try_(body=None, catches=0, final=None):
    """Make a `TryStatement` node.

    Args:
        body: The body statement.
        catches: How many catch clauses.
        final: The finally block, or None.

    Returns:
        The `TryStatement` node.
    """
    inner = body or block()
    return tree_stmts.TryStatement(
        0, 0, (), inner, tuple(catch() for _ in range(catches)), final
    )


def case(labels=(NAME,), guard=None, body=(), default=False):
    """Make a `SwitchCase` node.

    Args:
        labels: The labels of the case.
        guard: The guard of the case, or None.
        body: The body statement.
        default: Whether the case is the default.

    Returns:
        The `SwitchCase` node.
    """
    return tree_stmts.SwitchCase(0, 0, labels, guard, True, body, default)


def switch(*cases):
    """Make a `SwitchStatement` node.

    Args:
        *cases: The cases of the switch.

    Returns:
        The `SwitchStatement` node.
    """
    return tree_stmts.SwitchStatement(0, 0, NAME, cases)


def switch_expression(*cases):
    """Make a `SwitchExpression` node.

    Args:
        *cases: The cases of the switch.

    Returns:
        The `SwitchExpression` node.
    """
    return tree_stmts.SwitchExpression(0, 0, NAME, cases)


def lambda_(*statements):
    """Make a `Lambda` node.

    Args:
        *statements: The statements of the body.

    Returns:
        The `Lambda` node.
    """
    return tree_exprs.Lambda(0, 0, (), True, block(*statements))


def conditional():
    """Make a `Conditional` node.

    Returns:
        The `Conditional` node.
    """
    return tree_exprs.Conditional(0, 0, NAME, NAME, NAME)


def and_(operators):
    """Make an `AndChain` node.

    Args:
        operators: How many operators the chain has.

    Returns:
        The `AndChain` node.
    """
    return tree_exprs.AndChain(
        0, 0, (NAME,) * (operators + 1), (0,) * operators
    )


def or_(operators):
    """Make an `OrChain` node.

    Args:
        operators: How many operators the chain has.

    Returns:
        The `OrChain` node.
    """
    return tree_exprs.OrChain(
        0, 0, (NAME,) * (operators + 1), (0,) * operators
    )


def method(*statements, count=0):
    """Wrap code as a method of a class.

    Args:
        *statements: The statements.
        count: How many times to repeat the part.

    Returns:
        The source of the class.
    """
    return tree_decls.MethodDecl(
        0,
        0,
        None,
        (),
        TYPE,
        0,
        (PARAM,) * count,
        0,
        (),
        block(*statements),
        None,
    )


def abstract_method():
    """Make a `MethodDecl` node.

    Returns:
        The `MethodDecl` node.
    """
    return tree_decls.MethodDecl(
        0, 0, None, (), TYPE, 0, (), 0, (), None, None
    )


def constructor(*statements, count=0):
    """Make a `ConstructorDecl` node.

    Args:
        *statements: The statements of the body.
        count: How many parameters it has.

    Returns:
        The `ConstructorDecl` node.
    """
    return tree_decls.ConstructorDecl(
        0, 0, None, (), 0, (PARAM,) * count, (), block(*statements)
    )


def compact(*statements):
    """Make a `CompactConstructorDecl` node.

    Args:
        *statements: The statements of the body.

    Returns:
        The `CompactConstructorDecl` node.
    """
    return tree_decls.CompactConstructorDecl(0, 0, None, 0, block(*statements))


def initializer(*statements, is_static=False):
    """Make an `Initializer` node.

    Args:
        *statements: The statements of the body.
        is_static: Whether the initializer is static.

    Returns:
        The `Initializer` node.
    """
    return tree_decls.Initializer(0, 0, is_static, block(*statements))


def class_with(*members):
    """Make a `ClassDecl` node.

    Args:
        *members: The members of the body.

    Returns:
        The `ClassDecl` node.
    """
    return tree_decls.ClassDecl(0, 0, None, 0, (), members, None, (), ())


def local_class(*members):
    """Make a `LocalClassStatement` node.

    Args:
        *members: The members of the body.

    Returns:
        The `LocalClassStatement` node.
    """
    return tree_stmts.LocalClassStatement(0, 0, class_with(*members))


def anonymous(arguments=(), members=()):
    """Make a `ClassCreation` node.

    Args:
        arguments: The arguments of the creation.
        members: The members of the body.

    Returns:
        The `ClassCreation` node.
    """
    return tree_exprs.ClassCreation(0, 0, None, TYPE, arguments, members)


def returning():
    """Make a `ReturnStatement` node.

    Returns:
        The `ReturnStatement` node.
    """
    return tree_stmts.ReturnStatement(0, 0, None)


def nested(build, levels, inner=None):
    """Wrap a body in blocks, one level of the given kind inside each.

    Args:
        build: The function that wraps a body in one control statement.
        levels: How many control statements to nest.
        inner: The innermost body, or None for an empty block.

    Returns:
        The outermost block.
    """
    body = inner or block()
    for _ in range(levels):
        body = block(build(body))
    return body
