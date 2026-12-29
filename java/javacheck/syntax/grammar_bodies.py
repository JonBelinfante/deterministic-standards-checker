# python-kind: library
"""The grammar of the bodies of types and of the constants of an enum.

A mixin on the file grammar. The body of a type, anonymous or not, adds
one level (Java decision 008), and so does the body of an enum.
`parse_member(owner, kind)` belongs to the member grammar.
"""

__all__ = ["BodyGrammar"]

from javacheck.syntax.grammar_files import FileGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_decls import EnumConstant

_OPEN_BRACE = "{"
_CLOSE_BRACE = "}"
_SEMICOLON = ";"
_COMMA = ","


class BodyGrammar(FileGrammar):
    """The productions for the bodies of types and enums."""

    def parse_class_body(
        self, owner: int | None = None, kind: str = "anonymous"
    ) -> tuple[Node, ...]:
        """Read `{`, the members of a body and `}`.

        Args:
            owner: The token of the name of the type, or None.
            kind: "class", "interface", "record", "annotation" or
                "anonymous".

        Returns:
            The members in order. A lone `;` is read and dropped.
        """
        return self.nested(lambda: self._type_body(owner, kind))

    def _type_body(self, owner: int | None, kind: str) -> tuple[Node, ...]:
        self.expect(_OPEN_BRACE)
        found = self._members(owner, kind)
        self.expect(_CLOSE_BRACE)
        return found

    def _members(self, owner: int | None, kind: str) -> tuple[Node, ...]:
        found = []
        while not self.at(_CLOSE_BRACE):
            if not self.accept(_SEMICOLON):
                found.append(self.parse_member(owner, kind))
        return tuple(found)

    def _enum_body(
        self, owner: int
    ) -> tuple[tuple[EnumConstant, ...], tuple[Node, ...]]:
        self.expect(_OPEN_BRACE)
        constants = self._constants()
        members = (
            self._members(owner, "enum") if self.accept(_SEMICOLON) else ()
        )
        self.expect(_CLOSE_BRACE)
        return constants, members

    def _constants(self) -> tuple[EnumConstant, ...]:
        found: list[EnumConstant] = []
        while self.at_name() or self.at("@"):
            found.append(self._constant())
            if not self.accept(_COMMA):
                break
        if not found:
            self.accept(_COMMA)
        return tuple(found)

    def _constant(self) -> EnumConstant:
        start = self.pos
        annotations = self.parse_annotations()
        name = self.expect_name()
        arguments = self.parse_arguments() if self.at("(") else None
        members = self.parse_class_body() if self.at(_OPEN_BRACE) else None
        return EnumConstant(
            start, self.pos - 1, annotations, name, arguments, members
        )
