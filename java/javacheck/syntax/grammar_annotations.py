# python-kind: library
"""The grammar of dotted names and annotations.

A mixin on the cursor. The element values of an annotation are
expressions, which belong to a later part of the grammar: this one calls
`self.parse_conditional()`, and the parser that composes the mixins
provides it.
"""

__all__ = ["AnnotationGrammar"]

from javacheck.syntax.cursor import Cursor
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_types import (
    Annotation,
    AnnotationArgument,
    ElementArray,
    QualifiedName,
)

_AT = "@"
_COMMA = ","


class AnnotationGrammar(Cursor):
    """The productions for dotted names and annotations."""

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
        while self.at(_AT) and self.at_name(None, 1):
            found.append(self.parse_annotation())
        return tuple(found)

    def parse_annotation(self) -> Annotation:
        """Read one annotation: a marker, a single value or pairs.

        Returns:
            The annotation.
        """
        first = self.expect(_AT)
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
        while self.accept(_COMMA):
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
        if self.at(_AT):
            return self.parse_annotation()
        if self.at("{"):
            return self.nested(self._element_array)
        return self.parse_conditional()

    def _element_array(self) -> ElementArray:
        first = self.expect("{")
        values = []
        if not self.accept(_COMMA):
            while not self.at("}"):
                values.append(self.parse_element_value())
                if not self.accept(_COMMA):
                    break
        last = self.expect("}")
        return ElementArray(first, last, tuple(values))
