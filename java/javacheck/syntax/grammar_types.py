# python-kind: library
"""The grammar of names, annotations, types and type parameters.

A mixin on the cursor. The element values of an annotation are
expressions, which belong to a later part of the grammar: this one calls
`self.parse_conditional()`, and the parser that composes the mixins
provides it. A `>` closes one generic argument list, because the lexer
gives `>>` and `>>>` as adjacent single `>` tokens (design, 4.10).
"""

__all__ = ["PRIMITIVES", "TypeGrammar"]

from javacheck.syntax.cursor import Cursor
from javacheck.syntax.tree import (
    Annotation,
    AnnotationArgument,
    ArrayType,
    ClassType,
    ElementArray,
    Node,
    PrimitiveType,
    QualifiedName,
    TypeParameter,
    TypeSegment,
    Wildcard,
)

PRIMITIVES = frozenset(
    ("boolean", "byte", "short", "int", "long", "char", "float", "double")
)


class TypeGrammar(Cursor):
    """The productions for names, annotations and types."""

    def parse_qualified_name(self) -> QualifiedName:
        """Read a dotted name, such as `java.util.List`.

        Returns:
            The name. A dot not followed by an identifier is left.
        """
        first = self.expect_name()
        parts = [first]
        while self.at(".") and self.at_name(None, 1):
            self.advance()
            parts.append(self.advance())
        return QualifiedName(first, parts[-1], tuple(parts))

    def parse_annotations(self) -> tuple[Annotation, ...]:
        """Read the annotations at the cursor, which may be none.

        Returns:
            The annotations. `@interface` is not one.
        """
        found = []
        while self.at("@") and self.at_name(None, 1):
            found.append(self.parse_annotation())
        return tuple(found)

    def parse_annotation(self) -> Annotation:
        """Read one annotation: a marker, a single value or pairs.

        Returns:
            The annotation.
        """
        first = self.expect("@")
        name = self.parse_qualified_name()
        if not self.at("("):
            return Annotation(first, name.last, name, (), False)
        self.advance()
        arguments = self.nested(self._annotation_arguments)
        last = self.expect(")")
        return Annotation(first, last, name, arguments, True)

    def _annotation_arguments(self) -> tuple[AnnotationArgument, ...]:
        if self.at(")"):
            return ()
        found = [self._annotation_argument()]
        while self.accept(","):
            found.append(self._annotation_argument())
        return tuple(found)

    def _annotation_argument(self) -> AnnotationArgument:
        start = self.pos
        name = None
        if self.at_name() and self.at("=", 1):
            name = self.advance()
            self.advance()
        value = self.parse_element_value()
        return AnnotationArgument(start, value.last, name, value)

    def parse_element_value(self) -> Node:
        """Read the value of an annotation element.

        Returns:
            An annotation, an ElementArray or a conditional expression.
        """
        if self.at("@"):
            return self.parse_annotation()
        if self.at("{"):
            return self.nested(self._element_array)
        return self.parse_conditional()  # type: ignore[attr-defined, no-any-return]

    def _element_array(self) -> ElementArray:
        first = self.expect("{")
        values = []
        if not self.accept(","):
            while not self.at("}"):
                values.append(self.parse_element_value())
                if not self.accept(","):
                    break
        last = self.expect("}")
        return ElementArray(first, last, tuple(values))

    def parse_type(self, allow_diamond: bool = False) -> Node:
        """Read a primitive or reference type, with its array brackets.

        Args:
            allow_diamond: True where `<>` may stand, after `new`.

        Returns:
            A PrimitiveType, ClassType or ArrayType.
        """
        start = self.pos
        return self._finish_type(start, self.parse_annotations(), allow_diamond)

    def parse_reference_type(self, allow_diamond: bool = False) -> Node:
        """Read a class type or an array type; a bare primitive refuses.

        Args:
            allow_diamond: True where `<>` may stand, after `new`.

        Returns:
            A ClassType or an ArrayType.

        Raises:
            Refusal: A primitive type with no brackets is next.
        """
        found = self.parse_type(allow_diamond)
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
        return self._finish_type(start, annotations, False)

    def parse_class_type(self) -> ClassType:
        """Read a class type with no array brackets, as in `extends`.

        Returns:
            The class type.
        """
        start = self.pos
        return self._class_type(start, self.parse_annotations(), False)

    def parse_class_type_list(self) -> tuple[ClassType, ...]:
        """Read class types separated by commas, as after `implements`.

        Returns:
            At least one class type.
        """
        found = [self.parse_class_type()]
        while self.accept(","):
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
        while self.at("[") or self.at("@"):
            if self.speculate("dimension", self._dimension) is None:
                break
            count += 1
        return count, self.pos - 1

    def _dimension(self) -> int:
        self.parse_annotations()
        self.expect("[")
        return self.expect("]")

    def _finish_type(
        self, start: int, annotations: tuple[Annotation, ...], diamond: bool
    ) -> Node:
        token = self.peek()
        if token.kind == "keyword" and token.text in PRIMITIVES:
            index = self.advance()
            element: Node = PrimitiveType(start, index, annotations, index)
        else:
            element = self._class_type(start, annotations, diamond)
        count, last = self.parse_dimensions()
        if count == 0:
            return element
        return ArrayType(start, last, element, count)

    def _class_type(
        self, start: int, annotations: tuple[Annotation, ...], diamond: bool
    ) -> ClassType:
        segments = [self._segment(start, annotations, diamond)]
        while self.at(".") and (self.at_name(None, 1) or self.at("@", 1)):
            self.advance()
            begin = self.pos
            segments.append(
                self._segment(begin, self.parse_annotations(), diamond)
            )
        return ClassType(start, segments[-1].last, tuple(segments))

    def _segment(
        self, start: int, annotations: tuple[Annotation, ...], diamond: bool
    ) -> TypeSegment:
        name = self.expect_name()
        arguments = self.parse_type_arguments(diamond) if self.at("<") else None
        return TypeSegment(start, self.pos - 1, annotations, name, arguments)

    def parse_type_arguments(self, allow_diamond: bool = False) -> tuple[Node, ...]:
        """Read `<` type arguments `>`; a `>` ends one list only.

        Args:
            allow_diamond: True where `<>` may stand, after `new`.

        Returns:
            The arguments: types and wildcards. Empty for the diamond.
        """
        self.expect("<")
        return self.nested(lambda: self._arguments(allow_diamond))

    def _arguments(self, allow_diamond: bool) -> tuple[Node, ...]:
        if self.at(">") and allow_diamond:
            self.advance()
            return ()
        found = [self._argument()]
        while self.accept(","):
            found.append(self._argument())
        self.expect(">")
        return tuple(found)

    def _argument(self) -> Node:
        start = self.pos
        annotations = self.parse_annotations()
        if self.at("?"):
            return self._wildcard(start, annotations)
        found = self._finish_type(start, annotations, False)
        if isinstance(found, PrimitiveType):
            raise self.fail()
        return found

    def _wildcard(self, start: int, annotations: tuple[Annotation, ...]) -> Wildcard:
        self.advance()
        if self.at("extends") or self.at("super"):
            word = self.peek().text
            self.advance()
            bound = self.parse_reference_type()
            return Wildcard(start, self.pos - 1, annotations, word, bound)
        return Wildcard(start, self.pos - 1, annotations, None, None)

    def parse_type_parameters(self) -> tuple[TypeParameter, ...]:
        """Read `<` type parameters `>`, as after a class name.

        Returns:
            At least one type parameter.
        """
        self.expect("<")
        return self.nested(self._type_parameters)

    def _type_parameters(self) -> tuple[TypeParameter, ...]:
        found = [self._type_parameter()]
        while self.accept(","):
            found.append(self._type_parameter())
        self.expect(">")
        return tuple(found)

    def _type_parameter(self) -> TypeParameter:
        start = self.pos
        annotations = self.parse_annotations()
        name = self.expect_name()
        bounds: list[Node] = []
        if self.accept("extends"):
            bounds.append(self.parse_class_type())
            while self.accept("&"):
                bounds.append(self.parse_class_type())
        return TypeParameter(start, self.pos - 1, annotations, name, tuple(bounds))
