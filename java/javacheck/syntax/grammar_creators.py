# python-kind: library
"""The grammar of creators: `new`, arrays, arguments and initialisers.

A mixin on the type grammar. It reads what follows `new` (a class
creation with an optional anonymous body, or an array creation), the
arguments of a call and the initialiser of an array or of a variable.
`self.parse_expression()` and `self.parse_class_body()` belong to later
parts of the grammar, and the parser that composes the mixins provides
them.
"""

__all__ = ["CreatorGrammar"]

from javacheck.syntax.grammar_types import TypeGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_exprs import (
    ArrayCreation,
    ArrayInitializer,
    ClassCreation,
)
from javacheck.syntax.tree_types import ArrayType, ClassType, PrimitiveType

_OPEN_PAREN = "("
_LESS_THAN = "<"
_AT = "@"
_CLOSE_PAREN = ")"
_OPEN_BRACKET = "["
_CLOSE_BRACKET = "]"
_OPEN_BRACE = "{"
_CLOSE_BRACE = "}"
_COMMA = ","


class CreatorGrammar(TypeGrammar):
    """The productions for creators, arguments and initialisers."""

    def _argument_list(self) -> tuple[Node, ...]:
        # Read `(`, the arguments and `)`; it runs inside `nested`.
        self.expect(_OPEN_PAREN)
        found: list[Node] = []
        if not self.at(_CLOSE_PAREN):
            found.append(self.parse_expression())
            while self.accept(_COMMA):
                found.append(self.parse_expression())
        self.expect(_CLOSE_PAREN)
        return tuple(found)

    def parse_arguments(self) -> tuple[Node, ...]:
        """Read the arguments of a call, in brackets.

        Returns:
            The arguments, none or more.
        """
        return self.nested(self._argument_list)

    def _creation(self) -> Node:
        first = self.advance()
        type_arguments = (
            self.parse_type_arguments() if self.at(_LESS_THAN) else None
        )
        found = self.parse_type(allow_diamond=True)
        array = self._array_creation(first, found, type_arguments)
        if array is not None:
            return array
        if isinstance(found, PrimitiveType) or not self.at(_OPEN_PAREN):
            raise self.fail()
        arguments = self.nested(self._argument_list)
        body = self._anonymous_body()
        return ClassCreation(
            first, self.pos - 1, type_arguments, found, arguments, body
        )

    def _array_creation(
        self, first: int, found: Node, type_arguments: tuple[Node, ...] | None
    ) -> Node | None:
        # Read the rest of `new T[...]`, or give None when the type is
        # not an array's.
        starts_array = (
            isinstance(found, ArrayType)
            or self.at(_OPEN_BRACKET)
            or self.at(_AT)
        )
        if not starts_array or _has_diamond(found):
            if starts_array:
                # JLS 15.10.1: an array creator has no diamond.
                raise self.fail()
            return None
        if type_arguments is not None:
            return None
        if isinstance(found, ArrayType):
            return self._array_with_initializer(first, found)
        return self._array_with_sizes(first, found)

    def _anonymous_body(self) -> tuple[Node, ...] | None:
        if not self.at(_OPEN_BRACE):
            return None
        # Java decision 008: an anonymous body counts as three levels.
        return self.nested(lambda: self.nested(self.parse_class_body))

    def _array_with_initializer(self, first: int, found: ArrayType) -> Node:
        if not self.at(_OPEN_BRACE):
            raise self.fail()
        initializer = self.parse_array_initializer()
        return ArrayCreation(
            first,
            initializer.last,
            found.element,
            (),
            found.dimensions,
            initializer,
        )

    def _array_with_sizes(self, first: int, element: Node) -> Node:
        sizes: list[Node] = []
        while self.at(_OPEN_BRACKET) or self.at(_AT):
            size = self.speculate("size", self._size)
            if size is None:
                break
            sizes.append(size)
        count, _ = self.parse_dimensions()
        if not sizes or self.at(_OPEN_BRACKET) or self.at(_AT):
            raise self.fail()
        return ArrayCreation(
            first,
            self.pos - 1,
            element,
            tuple(sizes),
            len(sizes) + count,
            None,
        )

    def _size(self) -> Node:
        # Read one annotated size of an array creation: `@A [1]`.
        self.parse_annotations()
        self.expect(_OPEN_BRACKET)
        if self.at(_CLOSE_BRACKET):
            raise self.fail()
        size = self.nested(self.parse_expression)
        self.expect(_CLOSE_BRACKET)
        return size

    def parse_array_initializer(self) -> ArrayInitializer:
        """Read the braces round the elements of an array.

        Returns:
            The initialiser. A trailing comma is allowed.
        """
        return self.nested(self._array_initializer)

    def _array_initializer(self) -> ArrayInitializer:
        first = self.expect(_OPEN_BRACE)
        elements: list[Node] = []
        if self.at(_COMMA) and self.at(_CLOSE_BRACE, 1):
            self.advance()
        while not self.at(_CLOSE_BRACE):
            elements.append(self.parse_variable_initializer())
            if not self.accept(_COMMA):
                break
        return ArrayInitializer(
            first, self.expect(_CLOSE_BRACE), tuple(elements)
        )

    def parse_variable_initializer(self) -> Node:
        """Read what follows `=` in a declaration, or an array element.

        Returns:
            An ArrayInitializer or an expression.
        """
        if self.at(_OPEN_BRACE):
            return self.parse_array_initializer()
        return self.parse_expression()


def _has_diamond(found: Node) -> bool:
    element = found.element if isinstance(found, ArrayType) else found
    return isinstance(element, ClassType) and any(
        segment.arguments == () for segment in element.segments
    )
