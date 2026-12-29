# python-kind: library
"""The grammar of type arguments and type parameters.

A mixin on the annotation grammar. A `>` closes one generic argument
list, because the lexer gives `>>` and `>>>` as adjacent single `>`
tokens (design, 4.10). The types inside the brackets are read by
`self.parse_reference_type()` and `self._finish_type()` of the type
grammar, which composes this mixin.
"""

__all__ = ["ArgumentGrammar"]

from javacheck.syntax.grammar_annotations import AnnotationGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_types import (
    Annotation,
    PrimitiveType,
    TypeParameter,
    Wildcard,
)

_COMMA = ","
_LESS_THAN = "<"
_GREATER_THAN = ">"


class ArgumentGrammar(AnnotationGrammar):
    """The productions for type arguments and type parameters."""

    def parse_type_arguments(
        self, *, allow_diamond: bool = False
    ) -> tuple[Node, ...]:
        """Read `<` type arguments `>`; a `>` ends one list only.

        Args:
            allow_diamond: True where `<>` may stand, after `new`.

        Returns:
            The arguments: types and wildcards. Empty for the diamond.
        """
        self.expect(_LESS_THAN)
        return self.nested(
            lambda: self._arguments(allow_diamond=allow_diamond)
        )

    def _arguments(self, *, allow_diamond: bool) -> tuple[Node, ...]:
        if self.at(_GREATER_THAN) and allow_diamond:
            self.advance()
            return ()
        found = [self._argument()]
        while self.accept(_COMMA):
            found.append(self._argument())
        self.expect(_GREATER_THAN)
        return tuple(found)

    def _argument(self) -> Node:
        start = self.pos
        annotations = self.parse_annotations()
        if self.at("?"):
            return self._wildcard(start, annotations)
        found = self._finish_type(start, annotations, diamond=False)
        if isinstance(found, PrimitiveType):
            raise self.fail()
        return found

    def _wildcard(
        self, start: int, annotations: tuple[Annotation, ...]
    ) -> Wildcard:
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
        self.expect(_LESS_THAN)
        return self.nested(self._type_parameters)

    def _type_parameters(self) -> tuple[TypeParameter, ...]:
        found = [self._type_parameter()]
        while self.accept(_COMMA):
            found.append(self._type_parameter())
        self.expect(_GREATER_THAN)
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
        return TypeParameter(
            start, self.pos - 1, annotations, name, tuple(bounds)
        )
