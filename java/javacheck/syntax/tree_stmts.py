# python-kind: library
"""Statements, and the switches that expressions share with them.

An `if` with any number of `else if` is one IfChain, so a long chain
is a flat list and not a deep tree.
"""

__all__ = [
    "AssertStatement",
    "Block",
    "BreakStatement",
    "CatchClause",
    "ContinueStatement",
    "DefaultLabel",
    "DoStatement",
    "EmptyStatement",
    "ExpressionStatement",
    "ForEachStatement",
    "ForStatement",
    "IfBranch",
    "IfChain",
    "LabeledStatement",
    "LocalClassStatement",
    "LocalVariableStatement",
    "Resource",
    "ReturnStatement",
    "SwitchCase",
    "SwitchExpression",
    "SwitchStatement",
    "SynchronizedStatement",
    "ThrowStatement",
    "TryStatement",
    "WhileStatement",
    "YieldStatement",
]

from javacheck.syntax.tree_base import Node, node
from javacheck.syntax.tree_types import Modifiers, VariableDeclarator


@node
class Block(Node):
    """Statements between braces.

    Attributes:
        statements: The statements in order.
    """

    statements: tuple[Node, ...]


@node
class EmptyStatement(Node):
    """A lone semicolon."""


@node
class LocalVariableStatement(Node):
    """A local variable declaration, which includes "var".

    Attributes:
        modifiers: The modifiers, or None.
        type: The type.
        declarators: The names declared, in order.
    """

    modifiers: Modifiers | None
    type: Node
    declarators: tuple[VariableDeclarator, ...]


@node
class LocalClassStatement(Node):
    """A class, interface, enum or record declared in a block.

    Attributes:
        declaration: The type declaration.
    """

    declaration: Node


@node
class ExpressionStatement(Node):
    """An expression used as a statement.

    Attributes:
        expression: The expression.
    """

    expression: Node


@node
class IfBranch(Node):
    """One "if (...) body" of a chain, written after "if" or "else if".

    Attributes:
        condition: The condition.
        body: The statement.
    """

    condition: Node
    body: Node


@node
class IfChain(Node):
    """An if, every "else if" after it, and the last "else".

    Attributes:
        branches: The first branch is the "if"; the others each follow
            an "else". At least one.
        otherwise: The statement after the last "else", or None.
    """

    branches: tuple[IfBranch, ...]
    otherwise: Node | None


@node
class WhileStatement(Node):
    """A while loop.

    Attributes:
        condition: The condition.
        body: The statement.
    """

    condition: Node
    body: Node


@node
class DoStatement(Node):
    """A do loop.

    Attributes:
        body: The statement.
        condition: The condition.
    """

    body: Node
    condition: Node


@node
class ForStatement(Node):
    """A for loop with three parts.

    Attributes:
        init: A LocalVariableStatement, or expression statements.
        condition: The condition, or None.
        update: The expressions of the update.
        body: The statement.
    """

    init: tuple[Node, ...]
    condition: Node | None
    update: tuple[Node, ...]
    body: Node


@node
class ForEachStatement(Node):
    """A for loop over a collection or an array.

    Attributes:
        modifiers: The modifiers of the variable, or None.
        type: The type of the variable.
        name: The token of the identifier.
        iterable: The expression after the colon.
        body: The statement.
    """

    modifiers: Modifiers | None
    type: Node
    name: int
    iterable: Node
    body: Node


@node
class LabeledStatement(Node):
    """A statement with a label.

    Attributes:
        label: The token of the label.
        body: The statement.
    """

    label: int
    body: Node


@node
class ReturnStatement(Node):
    """A return.

    Attributes:
        value: The expression, or None.
    """

    value: Node | None


@node
class BreakStatement(Node):
    """A break.

    Attributes:
        label: The token of the label, or None.
    """

    label: int | None


@node
class ContinueStatement(Node):
    """A continue.

    Attributes:
        label: The token of the label, or None.
    """

    label: int | None


@node
class ThrowStatement(Node):
    """A throw.

    Attributes:
        value: The expression.
    """

    value: Node


@node
class YieldStatement(Node):
    """A yield in a switch expression.

    Attributes:
        value: The expression.
    """

    value: Node


@node
class AssertStatement(Node):
    """An assert.

    Attributes:
        condition: The condition.
        message: The expression after the colon, or None.
    """

    condition: Node
    message: Node | None


@node
class SynchronizedStatement(Node):
    """A synchronized block.

    Attributes:
        lock: The expression.
        body: The block.
    """

    lock: Node
    body: Block


@node
class Resource(Node):
    """One resource of a try.

    Attributes:
        modifiers: The modifiers, or None.
        type: The type, None when the resource is an existing variable.
        name: The token of the identifier, None for a variable.
        value: The initialiser, or the name or field access that is the
            resource.
    """

    modifiers: Modifiers | None
    type: Node | None
    name: int | None
    value: Node


@node
class CatchClause(Node):
    """A catch clause.

    Attributes:
        modifiers: The modifiers, or None.
        types: The types, more than one when joined by "|".
        name: The token of the identifier.
        body: The block.
    """

    modifiers: Modifiers | None
    types: tuple[Node, ...]
    name: int
    body: Block


@node
class TryStatement(Node):
    """A try, with resources, catches and finally.

    Attributes:
        resources: The resources, empty if none.
        body: The block.
        catches: The catch clauses in order.
        finally_block: The block after "finally", or None.
    """

    resources: tuple[Resource, ...]
    body: Block
    catches: tuple[CatchClause, ...]
    finally_block: Block | None


@node
class DefaultLabel(Node):
    """The word "default" as a label of a case."""


@node
class SwitchCase(Node):
    """One case of a switch, with its labels and its body.

    Attributes:
        labels: Expressions, patterns, a null literal or a DefaultLabel.
            Empty for "default" written alone.
        guard: The expression after "when", or None.
        is_arrow: True for "->", False for ":".
        body: For an arrow, one statement: an expression statement, a
            block or a throw. For a colon, the statements after it.
        is_default: True for "default" written alone.
    """

    labels: tuple[Node, ...]
    guard: Node | None
    is_arrow: bool
    body: tuple[Node, ...]
    is_default: bool


@node
class SwitchStatement(Node):
    """A switch used as a statement.

    Attributes:
        selector: The expression in the brackets.
        cases: The cases in order.
    """

    selector: Node
    cases: tuple[SwitchCase, ...]


@node
class SwitchExpression(Node):
    """A switch that has a value.

    Attributes:
        selector: The expression in the brackets.
        cases: The cases in order.
    """

    selector: Node
    cases: tuple[SwitchCase, ...]
