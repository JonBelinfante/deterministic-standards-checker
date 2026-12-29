# python-kind: library
"""The grammar of a whole file and of the type declarations in it.

The last mixin: the compilation unit, `package` and `import`, classes,
interfaces, enums, records and annotation interfaces, with `sealed`,
`non-sealed` and `permits`. It gives the two hooks that the earlier
grammars call:

- `parse_type_declaration(modifiers)`, at `class`, `interface`, `enum`,
  `@interface` or the word `record`, with the modifiers already read (a
  Modifiers or None). It returns the declaration.
- `parse_class_body(owner=None, kind="anonymous")`, at `{`: the members
  of a body and its closing brace, for an anonymous class or the body of
  an enum constant.

Nesting (Java decision 008): the body of a type, anonymous or not, adds
one level, and so does the body of an enum.

A file that is a `module` declaration is refused with the kind "module",
and a top-level method or field, which only a compact source file has,
with the kind "newer", at its first token. So is `import module`.

A name that a type declares may not be `var`, `yield`, `record`,
`sealed` or `permits` (JLS 3.8).
"""

__all__ = ["DeclarationGrammar"]

from bisect import bisect_left

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_members import MemberGrammar
from javacheck.syntax.tokens import Comment
from javacheck.syntax.tree import (
    AnnotationTypeDecl,
    ClassDecl,
    CommentRef,
    CompilationUnit,
    EnumConstant,
    EnumDecl,
    FieldDecl,
    ImportDecl,
    InterfaceDecl,
    MethodDecl,
    Modifiers,
    Node,
    PackageDecl,
    Parameter,
    RecordDecl,
    TypeDecl,
    TypeParameter,
)

_CLASS = "class"
_INTERFACE = "interface"
_RECORD = "record"
_OPEN_BRACE = "{"
_CLOSE_BRACE = "}"
_SEMICOLON = ";"
_MODULE = "module"
_NEWER_KIND = "newer"
_COMMA = ","

_RESERVED_TYPE_NAMES = frozenset(
    ("var", "yield", _RECORD, "sealed", "permits")
)


class DeclarationGrammar(MemberGrammar):
    """The productions for a file and its type declarations."""

    # The file

    def parse_compilation_unit(
        self, comments: tuple[Comment, ...] = ()
    ) -> CompilationUnit:
        """Read every token as a package, imports and type declarations.

        Args:
            comments: The comments of the lexer. Each becomes a
                CommentRef at the token that follows it.

        Returns:
            The compilation unit. A lone `;` between declarations is
            read and dropped.

        Raises:
            RefusalError: The tokens are not an ordinary compilation
            unit.
        """
        package = self._package()
        imports: list[ImportDecl] = []
        types: list[TypeDecl] = []
        while self.pos < len(self.tokens):
            if self.accept(_SEMICOLON):
                continue
            if self.at("import") and not types:
                imports.append(self._import())
            else:
                types.append(self._top_level())
        return CompilationUnit(
            0,
            len(self.tokens) - 1,
            package,
            tuple(imports),
            tuple(types),
            self._comment_refs(comments),
        )

    def _comment_refs(
        self, comments: tuple[Comment, ...]
    ) -> tuple[CommentRef, ...]:
        starts = [token.start for token in self.tokens]
        found = []
        for number, comment in enumerate(comments):
            index = bisect_left(starts, comment.start)
            found.append(CommentRef(index, index, number))
        return tuple(found)

    def _package(self) -> PackageDecl | None:
        # Read `package` with the annotations before it, or leave the
        # cursor at the start.
        start = self.pos
        annotations = self.parse_annotations()
        if not self.at("package"):
            self.pos = start
            return None
        self.advance()
        name = self.parse_qualified_name()
        return PackageDecl(start, self.expect(_SEMICOLON), annotations, name)

    def _import(self) -> ImportDecl:
        first = self.advance()
        if self.at_name(_MODULE) and self.at_name(None, 1):
            raise RefusalError(_NEWER_KIND, first)
        is_static = self.accept("static") is not None
        name = self.parse_qualified_name()
        on_demand = False
        if self.at(".") and self.at("*", 1):
            self.advance()
            self.advance()
            on_demand = True
        return ImportDecl(
            first, self.expect(_SEMICOLON), is_static, name, on_demand
        )

    def _top_level(self) -> Node:
        start = self.pos
        modifiers = self.parse_declaration_modifiers()
        if self._module_ahead():
            raise RefusalError(_MODULE)
        if not self.type_declaration_ahead():
            self.pos = start
            raise self._not_a_type()
        return self.parse_type_declaration(modifiers)

    def _module_ahead(self) -> bool:
        # Say whether `module` or `open module`, a name and `{` come
        # next.
        ahead = 1 if self.at_name("open") else 0
        if not self.at_name(_MODULE, ahead):
            return False
        ahead += 1
        while self.at_name(None, ahead):
            ahead += 1
            if not self.at(".", ahead):
                return self.at(_OPEN_BRACE, ahead)
            ahead += 1
        return False

    def _not_a_type(self) -> RefusalError:
        # Make the refusal for a top level that is not a type.
        #
        # A method or a field there belongs to a compact source file,
        # which is newer than Java 21. Anything else is not Java.
        start = self.pos
        try:
            found = self.parse_member(None, _CLASS)
        except RefusalError as refusal:
            return refusal if refusal.kind != "syntax" else self.fail()
        if isinstance(found, MethodDecl):
            return RefusalError(_NEWER_KIND, start, (found.name,))
        if isinstance(found, FieldDecl):
            return RefusalError(
                _NEWER_KIND, start, (found.declarators[0].name,)
            )
        return self.fail()

    # Type declarations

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
        return getattr(self, reader)(start, modifiers)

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

    # Bodies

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


_READERS: dict[str, str] = {
    _CLASS: "_class",
    _INTERFACE: "_interface",
    "enum": "_enum",
    _RECORD: "_record",
}
