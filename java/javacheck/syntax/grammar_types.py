# python-kind: library
"""The grammar of types: class types, arrays and the primitive types.

A mixin on the argument grammar, which reads the type arguments and the
type parameters, and on the annotation grammar below it. A `>` closes
one generic argument list, because the lexer gives `>>` and `>>>` as
adjacent single `>` tokens (design, 4.10).
"""

__all__ = ["PRIMITIVES", "TypeGrammar"]

from javacheck.syntax.grammar_arguments import ArgumentGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_types import (
    Annotation,
    ArrayType,
    ClassType,
    PrimitiveType,
    TypeSegment,
)

_AT = "@"
_COMMA = ","
_LESS_THAN = "<"

PRIMITIVES = frozenset(
    ("boolean", "byte", "short", "int", "long", "char", "float", "double")
)


class TypeGrammar(ArgumentGrammar):
    """The productions for types."""

    def parse_type(self, *, allow_diamond: bool = False) -> Node:
        """Read a primitive or reference type, with its array brackets.

        Args:
            allow_diamond: True where `<>` may stand, after `new`.

        Returns:
            A PrimitiveType, ClassType or ArrayType.
        """
        start = self.pos
        return self._finish_type(
            start, self.parse_annotations(), diamond=allow_diamond
        )

    def parse_reference_type(self, *, allow_diamond: bool = False) -> Node:
        """Read a class type or an array type; a bare primitive refuses.

        Args:
            allow_diamond: True where `<>` may stand, after `new`.

        Returns:
            A ClassType or an ArrayType.

        Raises:
            RefusalError: A primitive type with no brackets is next.
        """
        found = self.parse_type(allow_diamond=allow_diamond)
        if isinstance(found, PrimitiveType):
            raise self.fail()
        return found

    def parse_result_type(self) -> Node:
        """Read the type of a method result, which may be `void`.

        Returns:
            A PrimitiveType (for void too), ClassType or ArrayType.
        """
        start = self.pos
        annotations = self.parse_annotations()
        if self.at("void"):
            index = self.advance()
            return PrimitiveType(start, index, annotations, index)
        return self._finish_type(start, annotations, diamond=False)

    def parse_class_type(self) -> ClassType:
        """Read a class type with no array brackets, as in `extends`.

        Returns:
            The class type.
        """
        start = self.pos
        return self._class_type(start, self.parse_annotations(), diamond=False)

    def parse_class_type_list(self) -> tuple[ClassType, ...]:
        """Read class types separated by commas, as after `implements`.

        Returns:
            At least one class type.
        """
        found = [self.parse_class_type()]
        while self.accept(_COMMA):
            found.append(self.parse_class_type())
        return tuple(found)

    def parse_dimensions(self) -> tuple[int, int]:
        """Read the pairs of brackets, `[]`, each with its annotations.

        Annotations that are not followed by `[` `]` are left unread.

        Returns:
            The number of pairs, and the index of the last `]` (the
            index before the cursor when there are none).
        """
        count = 0
        while self.at("[") or self.at(_AT):
            if self.speculate("dimension", self._dimension) is None:
                break
            count += 1
        return count, self.pos - 1

    def _dimension(self) -> int:
        self.parse_annotations()
        self.expect("[")
        return self.expect("]")

    def _finish_type(
        self, start: int, annotations: tuple[Annotation, ...], *, diamond: bool
    ) -> Node:
        token = self.peek()
        if token.kind == "keyword" and token.text in PRIMITIVES:
            index = self.advance()
            element: Node = PrimitiveType(start, index, annotations, index)
        else:
            element = self._class_type(start, annotations, diamond=diamond)
        count, last = self.parse_dimensions()
        if count == 0:
            return element
        return ArrayType(start, last, element, count)

    def _class_type(
        self, start: int, annotations: tuple[Annotation, ...], *, diamond: bool
    ) -> ClassType:
        segments = [self._segment(start, annotations, diamond=diamond)]
        while self.at(".") and (self.at_name(None, 1) or self.at(_AT, 1)):
            self.advance()
            begin = self.pos
            segments.append(
                self._segment(begin, self.parse_annotations(), diamond=diamond)
            )
        return ClassType(start, segments[-1].last, tuple(segments))

    def _segment(
        self, start: int, annotations: tuple[Annotation, ...], *, diamond: bool
    ) -> TypeSegment:
        name = self.expect_name()
        arguments = (
            self.parse_type_arguments(allow_diamond=diamond)
            if self.at(_LESS_THAN)
            else None
        )
        return TypeSegment(start, self.pos - 1, annotations, name, arguments)
