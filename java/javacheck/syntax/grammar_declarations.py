# python-kind: library
"""The grammar of the type declarations.

The last mixin: classes, interfaces, enums, records and annotation
interfaces, with `sealed`, `non-sealed` and `permits`. The file is read
by `grammar_files` and the bodies by `grammar_bodies`. It gives the
hook that the earlier grammars call:

- `parse_type_declaration(modifiers)`, at `class`, `interface`, `enum`,
  `@interface` or the word `record`, with the modifiers already read (a
  Modifiers or None). It returns the declaration.

A name that a type declares may not be `var`, `yield`, `record`,
`sealed` or `permits` (JLS 3.8).
"""

__all__ = ["DeclarationGrammar"]

from javacheck.syntax.grammar_bodies import BodyGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_decls import (
    AnnotationTypeDecl,
    ClassDecl,
    EnumDecl,
    InterfaceDecl,
    RecordDecl,
)
from javacheck.syntax.tree_types import Modifiers, Parameter, TypeParameter

_CLASS = "class"
_INTERFACE = "interface"
_RECORD = "record"
_COMMA = ","

_RESERVED_TYPE_NAMES = frozenset(
    ("var", "yield", _RECORD, "sealed", "permits")
)


class DeclarationGrammar(BodyGrammar):
    """The productions for type declarations."""

    def parse_type_declaration(self, modifiers: Modifiers | None) -> Node:
        """Read a class, interface, enum, record or annotation type.

        Args:
            modifiers: The modifiers already read, or None.

        Returns:
            The declaration.
        """
        start = modifiers.first if modifiers is not None else self.pos
        if self.at("@"):
            return self._annotation_type(start, modifiers)
        reader = _READERS.get(
            self.peek().text if self.peek().kind == "keyword" else _RECORD
        )
        if reader is None or not self.type_declaration_ahead():
            raise self.fail()
        return reader(self, start, modifiers)

    def _type_name(self) -> int:
        # Take the name of a declared type, which is not a restricted
        # word.
        if self.peek().text in _RESERVED_TYPE_NAMES:
            raise self.fail()
        return self.expect_name()

    def _header(self) -> tuple[int, tuple[TypeParameter, ...]]:
        # Read the word that starts a declaration, its name and its type
        # parameters.
        self.advance()
        name = self._type_name()
        return name, self.parse_type_parameters() if self.at("<") else ()

    def _implements(self) -> tuple[Node, ...]:
        return (
            self.parse_class_type_list() if self.accept("implements") else ()
        )

    def _permits(self) -> tuple[Node, ...]:
        if not self.at_name("permits"):
            return ()
        self.advance()
        return self.parse_class_type_list()

    def _class(self, start: int, modifiers: Modifiers | None) -> ClassDecl:
        name, parameters = self._header()
        extends = self.parse_class_type() if self.accept("extends") else None
        implements = self._implements()
        permits = self._permits()
        members = self.parse_class_body(name, _CLASS)
        return ClassDecl(
            start,
            self.pos - 1,
            modifiers,
            name,
            parameters,
            members,
            extends,
            implements,
            permits,
        )

    def _interface(
        self, start: int, modifiers: Modifiers | None
    ) -> InterfaceDecl:
        name, parameters = self._header()
        extends = (
            self.parse_class_type_list() if self.accept("extends") else ()
        )
        permits = self._permits()
        members = self.parse_class_body(name, _INTERFACE)
        return InterfaceDecl(
            start,
            self.pos - 1,
            modifiers,
            name,
            parameters,
            members,
            extends,
            permits,
        )

    def _annotation_type(
        self, start: int, modifiers: Modifiers | None
    ) -> AnnotationTypeDecl:
        self.advance()
        self.expect(_INTERFACE)
        name = self._type_name()
        members = self.parse_class_body(name, "annotation")
        return AnnotationTypeDecl(
            start, self.pos - 1, modifiers, name, (), members
        )

    def _record(self, start: int, modifiers: Modifiers | None) -> RecordDecl:
        name, parameters = self._header()
        components = self._record_components()
        implements = self._implements()
        members = self.parse_class_body(name, _RECORD)
        return RecordDecl(
            start,
            self.pos - 1,
            modifiers,
            name,
            parameters,
            members,
            components,
            implements,
        )

    def _record_components(self) -> tuple[Parameter, ...]:
        # Read `(`, the components of a record and `)`; only the last
        # may be varargs.
        self.expect("(")
        found: list[Parameter] = []
        if not self.at(")"):
            found.append(self._component())
            while self.accept(_COMMA):
                found.append(self._component())
        self.expect(")")
        if any(item.is_varargs for item in found[:-1]):
            raise self.fail()
        return tuple(found)

    def _component(self) -> Parameter:
        start = self.pos
        annotations = self.parse_annotations()
        modifiers = (
            Modifiers(
                start,
                self.pos - 1,
                annotations,
                (),
                tuple(annotation.first for annotation in annotations),
            )
            if annotations
            else None
        )
        found = self.parse_type()
        varargs = self.parse_varargs()
        name = self.expect_name()
        return Parameter(start, name, modifiers, found, varargs, name, 0)

    def _enum(self, start: int, modifiers: Modifiers | None) -> EnumDecl:
        self.advance()
        name = self._type_name()
        implements = self._implements()
        constants, members = self.nested(lambda: self._enum_body(name))
        return EnumDecl(
            start,
            self.pos - 1,
            modifiers,
            name,
            (),
            members,
            implements,
            constants,
        )


_READERS = {
    _CLASS: DeclarationGrammar._class,
    _INTERFACE: DeclarationGrammar._interface,
    "enum": DeclarationGrammar._enum,
    _RECORD: DeclarationGrammar._record,
}
