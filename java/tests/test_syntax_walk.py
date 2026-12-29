# python-kind: test
"""Helpers for tests that read a file and look at the tree."""

from javacheck.syntax.parse import parse
from javacheck.syntax.tree_base import child_nodes

STATEMENT = "class A {{ void f() {{ {} }} }}\n"
EXPRESSION = "class A {{ Object o = {}; }}\n"
MEMBER = "class A {{ {} }}\n"
FILE = "{}\n"


def read(text, wrap=STATEMENT):
    """Parse a snippet in its wrapper, which must give a unit.

    Args:
        text: The snippet to put in the wrapper.
        wrap: The wrapper, with one `{}` where the snippet goes.

    Returns:
        The compilation unit.
    """
    result = parse(wrap.format(text).encode("utf-8"))
    if result.state != "parsed":
        raise AssertionError((text, result.state, result.error))
    return result.unit


def state(text, wrap=STATEMENT):
    """Parse a snippet and give how it ended, for a refusal.

    Args:
        text: The snippet to put in the wrapper.
        wrap: The wrapper, with one `{}` where the snippet goes.

    Returns:
        The state of the parse and the kind of its error, or None.
    """
    result = parse(wrap.format(text).encode("utf-8"))
    return result.state, result.error.kind if result.error else None


def walk(root):
    """List a node and the nodes below it in document order.

    Args:
        root: The node to start from.

    Returns:
        The node and every node below it.
    """
    found, pending = [], [root]
    while pending:
        current = pending.pop()
        found.append(current)
        pending.extend(reversed(child_nodes(current)))
    return found


def kinds(text, wrap=STATEMENT, after="Block"):
    """Name the nodes inside the first node of a kind.

    Args:
        text: The snippet to put in the wrapper.
        wrap: The wrapper, with one `{}` where the snippet goes.
        after: The kind of node whose inside is wanted.

    Returns:
        The class names of the nodes after the first node of that kind.
    """
    names = [type(node).__name__ for node in walk(read(text, wrap))]
    return names[names.index(after) + 1 :]


def of_expression(text):
    """Name the nodes of a field initialiser expression.

    Args:
        text: The expression.

    Returns:
        The class names of the nodes after the declarator.
    """
    return kinds(text, EXPRESSION, "VariableDeclarator")
