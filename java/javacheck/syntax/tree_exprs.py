# python-kind: library
"""Expressions.

A run of one binary operator level is one chain node: the operands and
the operator tokens between them, in a loop and not a tree. A primary
followed by dots, calls and indexes is one MemberChain. A long
concatenation or a long call chain is therefore a flat list.
"""

__all__ = [
    "AdditiveChain",
    "AndChain",
    "ArrayCreation",
    "ArrayInitializer",
    "Assignment",
    "BinaryChain",
    "BitAndChain",
    "BitOrChain",
    "BitXorChain",
    "CallLink",
    "Cast",
    "ClassCreation",
    "Conditional",
    "ConstructorCall",
    "EqualityChain",
    "FieldLink",
    "IndexLink",
    "InstanceOf",
    "KeywordLink",
    "Lambda",
    "Literal",
    "MemberChain",
    "MethodReference",
    "MultiplicativeChain",
    "NameExpression",
    "NewLink",
    "OrChain",
    "Parenthesized",
    "PostfixExpression",
    "PrefixExpression",
    "RelationalChain",
    "ShiftChain",
    "SuperExpression",
    "ThisExpression",
    "UnqualifiedCall",
]

from javacheck.syntax.tree_base import Node, node
from javacheck.syntax.tree_types import Parameter


@node
class Literal(Node):
    """A literal.

    Attributes:
        kind: The kind of the token: "int", "float", "char", "string"
            or "textblock"; or "true", "false" or "null".
    """

    kind: str


@node
class NameExpression(Node):
    """A simple name used as an expression or the start of a name.

    Attributes:
        name: The token of the identifier.
    """

    name: int


@node
class ThisExpression(Node):
    """The word "this"."""


@node
class SuperExpression(Node):
    """The word "super", before a dot or a double colon."""


@node
class Parenthesized(Node):
    """An expression in brackets.

    Attributes:
        expression: The expression.
    """

    expression: Node


@node
class UnqualifiedCall(Node):
    """A call of a method by its simple name.

    Attributes:
        name: The token of the identifier.
        arguments: The arguments.
    """

    name: int
    arguments: tuple[Node, ...]


@node
class ConstructorCall(Node):
    """An explicit constructor call: this(...) or super(...).

    Attributes:
        keyword: The token of "this" or "super".
        qualifier: The outer expression before ".super", or None.
        arguments: The arguments.
        type_arguments: The type arguments before the word, as in
            `<T>this(1)`, or None.
    """

    keyword: int
    qualifier: Node | None
    arguments: tuple[Node, ...]
    type_arguments: tuple[Node, ...] | None = None


@node
class FieldLink(Node):
    """A dot and a name.

    Attributes:
        name: The token of the identifier.
    """

    name: int


@node
class CallLink(Node):
    """A dot, a method name and its arguments.

    Attributes:
        type_arguments: The type arguments before the name, or None.
        name: The token of the identifier.
        arguments: The arguments.
    """

    type_arguments: tuple[Node, ...] | None
    name: int
    arguments: tuple[Node, ...]


@node
class IndexLink(Node):
    """An index in square brackets.

    Attributes:
        index: The expression.
    """

    index: Node


@node
class KeywordLink(Node):
    """A dot and "this", "class" or "super".

    Attributes:
        word: "this", "class" or "super".
    """

    word: str


@node
class NewLink(Node):
    """A dot and a creation of an inner class: outer.new Inner().

    Attributes:
        creation: The creation, without a qualifier of its own.
    """

    creation: "ClassCreation"


@node
class MemberChain(Node):
    """A primary and the links after it, however many.

    Attributes:
        root: The primary.
        links: The links, at least one, in order.
    """

    root: Node
    links: tuple[Node, ...]


@node
class ClassCreation(Node):
    """A creation of an object with "new".

    Attributes:
        type_arguments: The type arguments before the class, or None.
        type: The class type, which may have a diamond.
        arguments: The arguments.
        body: The members of an anonymous class, or None.
    """

    type_arguments: tuple[Node, ...] | None
    type: Node
    arguments: tuple[Node, ...]
    body: tuple[Node, ...] | None


@node
class ArrayInitializer(Node):
    """Braces round the elements of an array.

    Attributes:
        elements: The elements, which may be initialisers.
    """

    elements: tuple[Node, ...]


@node
class ArrayCreation(Node):
    """A creation of an array with "new".

    Attributes:
        element: The type of the elements, not an array type.
        sizes: The expression in each pair of brackets that has one.
        dimensions: The pairs of brackets in all, with and without size.
        initializer: The braces, or None.
    """

    element: Node
    sizes: tuple[Node, ...]
    dimensions: int
    initializer: ArrayInitializer | None


@node
class MethodReference(Node):
    """A method reference.

    Attributes:
        target: An expression or a type.
        type_arguments: The type arguments after the colons, or None.
        name: The token of the identifier or of "new".
    """

    target: Node
    type_arguments: tuple[Node, ...] | None
    name: int


@node
class Lambda(Node):
    """A lambda.

    Attributes:
        parameters: The parameters. A parameter with no type has
            type None.
        has_brackets: True when the parameters are in brackets.
        body: An expression or a block.
    """

    parameters: tuple[Parameter, ...]
    has_brackets: bool
    body: Node


@node
class Cast(Node):
    """A cast.

    Attributes:
        types: The type, or the types joined by "&".
        operand: The expression cast.
    """

    types: tuple[Node, ...]
    operand: Node


@node
class PrefixExpression(Node):
    """An operator before its operand: + - ++ -- ! ~.

    Attributes:
        operator: The token of the operator.
        operand: The expression.
    """

    operator: int
    operand: Node


@node
class PostfixExpression(Node):
    """An operator after its operand: ++ --.

    Attributes:
        operand: The expression.
        operator: The token of the operator.
    """

    operand: Node
    operator: int


@node
class BinaryChain(Node):
    """What the chains of every level have.

    Attributes:
        operands: Two or more operands.
        operators: The token of the first character of each operator
            between them: one fewer than the operands. For ">>" and
            ">>>" it is the first ">".
    """

    operands: tuple[Node, ...]
    operators: tuple[int, ...]


@node
class MultiplicativeChain(BinaryChain):
    """Operands joined by * / %."""


@node
class AdditiveChain(BinaryChain):
    """Operands joined by + -."""


@node
class ShiftChain(BinaryChain):
    """Operands joined by << >> >>>."""


@node
class RelationalChain(BinaryChain):
    """Operands joined by < > <= >=."""


@node
class EqualityChain(BinaryChain):
    """Operands joined by == !=."""


@node
class BitAndChain(BinaryChain):
    """Operands joined by &."""


@node
class BitXorChain(BinaryChain):
    """Operands joined by ^."""


@node
class BitOrChain(BinaryChain):
    """Operands joined by |."""


@node
class AndChain(BinaryChain):
    """Operands joined by &&."""


@node
class OrChain(BinaryChain):
    """Operands joined by ||."""


@node
class InstanceOf(Node):
    """An instanceof test.

    Attributes:
        operand: The expression tested.
        test: A type or a pattern.
    """

    operand: Node
    test: Node


@node
class Conditional(Node):
    """The question mark and the colon.

    Attributes:
        condition: The condition.
        when_true: The expression after the question mark.
        when_false: The expression after the colon.
    """

    condition: Node
    when_true: Node
    when_false: Node


@node
class Assignment(Node):
    """An assignment, simple or compound.

    Attributes:
        target: The left side.
        operator: The token of the first character of the operator.
        value: The right side.
    """

    target: Node
    operator: int
    value: Node
