# python-kind: library
"""Text built from a value: a `+` concatenation with a variable operand.

A text that is only string literals and constants is fixed. A text with
any other operand, a name, a call, a number, is built from a value. A
constant is a string literal, or a name or a qualified name
(`Messages.GREETING`) whose last part is written in UPPER_SNAKE_CASE.
The module judges nothing: API-011 and SEC-004 each say where the
question is asked.
"""

__all__ = ["has_value_operand", "is_concatenation", "is_constant"]

from collections.abc import Callable

from javacheck import names
from javacheck.syntax import tree_base, tree_exprs

type Spelling = Callable[[int], str]
_STRING_KINDS = frozenset({"string", "textblock"})


def is_constant(operand: tree_base.Node, spelling: Spelling) -> bool:
    """Say whether an operand is a string literal or a constant.

    Args:
        operand: An expression.
        spelling: The text of a token, from its index.

    Returns:
        True for a string literal (a text block too), a simple name in
        UPPER_SNAKE_CASE, or a qualified name of simple names whose last
        part is.
    """
    if isinstance(operand, tree_exprs.Literal):
        return operand.kind in _STRING_KINDS
    if isinstance(operand, tree_exprs.NameExpression):
        return names.is_upper_snake(spelling(operand.name))
    if isinstance(operand, tree_exprs.MemberChain):
        return _is_qualified_constant(operand, spelling)
    return False


def _is_qualified_constant(
    chain: tree_exprs.MemberChain, spelling: Spelling
) -> bool:
    if not isinstance(chain.root, tree_exprs.NameExpression):
        return False
    last = chain.links[-1]
    if not isinstance(last, tree_exprs.FieldLink):
        return False
    if not all(isinstance(link, tree_exprs.FieldLink) for link in chain.links):
        return False
    return names.is_upper_snake(spelling(last.name))


def is_concatenation(node: tree_base.Node, spelling: Spelling) -> bool:
    """Say whether an expression is a `+` concatenation.

    Args:
        node: An expression.
        spelling: The text of a token, from its index.

    Returns:
        True for a chain of operands joined by operators, one of which
        is `+`.
    """
    if not isinstance(node, tree_exprs.AdditiveChain):
        return False
    return any(spelling(operator) == "+" for operator in node.operators)


def has_value_operand(node: tree_base.Node, spelling: Spelling) -> bool:
    """Say whether an expression is a concatenation with a value in it.

    Args:
        node: An expression.
        spelling: The text of a token, from its index.

    Returns:
        True for a `+` concatenation that has an operand which is
        neither a string literal nor a constant.
    """
    if not isinstance(node, tree_exprs.AdditiveChain):
        return False
    if not is_concatenation(node, spelling):
        return False
    return not all(is_constant(item, spelling) for item in node.operands)
