# python-kind: test
"""Helpers for tests that read a file through the entry point and look at the tree."""

from javacheck.syntax.parse import parse
from javacheck.syntax.tree_base import child_nodes

STATEMENT = "class A {{ void f() {{ {} }} }}\n"
EXPRESSION = "class A {{ Object o = {}; }}\n"
MEMBER = "class A {{ {} }}\n"
FILE = "{}\n"


def read(text, wrap=STATEMENT):
    """Parse a snippet in its wrapper; the state must be 'parsed'. Gives the unit."""
    result = parse(wrap.format(text).encode("utf-8"))
    assert result.state == "parsed", (text, result.state, result.error)
    return result.unit


def state(text, wrap=STATEMENT):
    """The state of a snippet and its error kind, for a refusal."""
    result = parse(wrap.format(text).encode("utf-8"))
    return result.state, result.error.kind if result.error else None


def walk(root):
    """The nodes at and below a node in document order, without recursion."""
    found, pending = [], [root]
    while pending:
        current = pending.pop()
        found.append(current)
        pending.extend(reversed(child_nodes(current)))
    return found


def kinds(text, wrap=STATEMENT, after="Block"):
    """The kinds of the nodes inside the first node of a kind, in document order."""
    names = [type(n).__name__ for n in walk(read(text, wrap))]
    return names[names.index(after) + 1:]


def of_expression(text):
    """The kinds of the nodes of an expression written as a field initialiser."""
    return kinds(text, EXPRESSION, "VariableDeclarator")
