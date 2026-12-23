# python-kind: library
"""Names, annotations, types, type parameters and patterns.

Where a field says "token", it is the index of one token. A node that
may be absent is None, never an empty node.
"""

__all__ = [
    "Annotation",
    "AnnotationArgument",
    "ArrayType",
    "ClassType",
    "ElementArray",
    "Modifiers",
    "Parameter",
    "PrimitiveType",
    "QualifiedName",
    "RecordPattern",
    "TypeParameter",
    "TypePattern",
    "TypeSegment",
    "VariableDeclarator",
    "Wildcard",
]

from javacheck.syntax.tree_base import Node, node


@node
class QualifiedName(Node):
    """A dotted name.

    Attributes:
        parts: The token of each identifier, in order.
    """

    parts: tuple[int, ...]


@node
class Annotation(Node):
    """An annotation, with or without arguments.

    Attributes:
        name: The name of the annotation.
        arguments: The pairs between the brackets, empty for a marker.
        has_brackets: True when "(" and ")" are written.
    """

    name: QualifiedName
    arguments: tuple["AnnotationArgument", ...]
    has_brackets: bool


@node
class AnnotationArgument(Node):
    """One argument of an annotation.

    Attributes:
        name: The token of the element name, None for the single value.
        value: An expression, an annotation or an ElementArray.
    """

    name: int | None
    value: Node


@node
class ElementArray(Node):
    """The braces of an annotation value, as in {1, 2}.

    Attributes:
        values: The elements.
    """

    values: tuple[Node, ...]


@node
class Modifiers(Node):
    """The annotations and keywords before a declaration.

    Attributes:
        annotations: The annotations, in order.
        words: The token of each modifier word. For non-sealed it is
            the token "non".
        order: The tokens of the annotations and words together, in
            the order written.
    """

    annotations: tuple[Annotation, ...]
    words: tuple[int, ...]
    order: tuple[int, ...]


@node
class PrimitiveType(Node):
    """A primitive type or void.

    Attributes:
        annotations: The annotations before it.
        name: The token of the keyword.
    """

    annotations: tuple[Annotation, ...]
    name: int


@node
class TypeSegment(Node):
    """One name of a class type with its type arguments.

    Attributes:
        annotations: The annotations before the name.
        name: The token of the identifier.
        arguments: The type arguments, None when there are no angle
            brackets, empty for the diamond.
    """

    annotations: tuple[Annotation, ...]
    name: int
    arguments: tuple[Node, ...] | None


@node
class ClassType(Node):
    """A class or interface type, possibly qualified.

    Attributes:
        segments: One segment for each name between the dots.
    """

    segments: tuple[TypeSegment, ...]


@node
class ArrayType(Node):
    """An array type.

    Attributes:
        element: The type of the elements, never an array type.
        dimensions: The number of pairs of square brackets.
    """

    element: Node
    dimensions: int


@node
class Wildcard(Node):
    """A wildcard type argument.

    Attributes:
        annotations: The annotations before the question mark.
        bound_kind: "extends", "super" or None.
        bound: The type after the word, or None.
    """

    annotations: tuple[Annotation, ...]
    bound_kind: str | None
    bound: Node | None


@node
class TypeParameter(Node):
    """A type parameter of a class or method.

    Attributes:
        annotations: The annotations before the name.
        name: The token of the identifier.
        bounds: The types after "extends", joined by "&".
    """

    annotations: tuple[Annotation, ...]
    name: int
    bounds: tuple[Node, ...]


@node
class TypePattern(Node):
    """A pattern that tests a type and names the value.

    Attributes:
        modifiers: The modifiers (final), or None.
        type: The type tested.
        name: The token of the identifier.
    """

    modifiers: Modifiers | None
    type: Node
    name: int


@node
class RecordPattern(Node):
    """A record pattern.

    Attributes:
        type: The record type.
        patterns: The patterns of the components.
    """

    type: Node
    patterns: tuple[Node, ...]


@node
class VariableDeclarator(Node):
    """A name with its own array brackets and its initialiser.

    Attributes:
        name: The token of the identifier.
        dimensions: The pairs of brackets after the name.
        initializer: The initialiser, or None.
    """

    name: int
    dimensions: int
    initializer: Node | None


@node
class Parameter(Node):
    """A parameter of a method, constructor, lambda or record.

    Attributes:
        modifiers: The modifiers, or None.
        type: The type, None for a lambda parameter with no type.
        is_varargs: True when the type is followed by "...".
        name: The token of the identifier or of "this" or "_".
        dimensions: The pairs of brackets after the name.
    """

    modifiers: Modifiers | None
    type: Node | None
    is_varargs: bool
    name: int
    dimensions: int
