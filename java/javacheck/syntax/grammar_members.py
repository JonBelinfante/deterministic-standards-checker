# python-kind: library
"""The grammar of the members of a class body.

A mixin on the parameter grammar: fields, methods, constructors, the
compact constructor of a record and initialisers. It reads one member
with `parse_member(owner, kind)`. The modifiers and the parameters of a
method are in `grammar_parameters`.

The parts that belong to `grammar_declarations`, which composes this
mixin, are provided there: `parse_type_declaration(modifiers)` for a
member type, and `parse_class_body(owner, kind)`.

`kind` is the kind of the body that holds the member: "class",
"interface", "enum", "record", "annotation" or "anonymous" (the body of
an anonymous class or of an enum constant). It decides which members
the body may hold. `owner` is the token of the name of the type, which a
constructor repeats, or None for an anonymous body.

Nesting: a method body is a block, which adds a level. A modifier and a
parameter list add none.
"""

__all__ = ["MemberGrammar"]

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_parameters import ParameterGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_decls import (
    CompactConstructorDecl,
    ConstructorDecl,
    FieldDecl,
    Initializer,
    MethodDecl,
)
from javacheck.syntax.tree_exprs import ConstructorCall
from javacheck.syntax.tree_stmts import Block, ExpressionStatement
from javacheck.syntax.tree_types import Modifiers, PrimitiveType, TypeParameter

_CLASS = "class"
_INTERFACE = "interface"
_ENUM = "enum"
_STATIC = "static"
_RECORD = "record"
_KEYWORD_KIND = "keyword"
_AT = "@"
_OPEN_BRACE = "{"
_OPEN_PAREN = "("
_SEMICOLON = ";"

_TYPE_WORDS = (_CLASS, _INTERFACE, _ENUM)
_INSTANCE_INITIALIZERS = frozenset((_CLASS, _ENUM, "anonymous"))
_STATIC_INITIALIZERS = _INSTANCE_INITIALIZERS | {_RECORD}
_CONSTRUCTORS = frozenset((_CLASS, _ENUM, _RECORD))


class MemberGrammar(ParameterGrammar):
    """The productions for the members of a type."""

    def parse_member(self, owner: int | None, kind: str) -> Node:
        """Read one member of a body, which is not a lone semicolon.

        Args:
            owner: The token of the name of the type, or None.
            kind: The kind of body that holds it.

        Returns:
            The member: a field, method, constructor, initialiser or
            type.
        """
        start = self.pos
        if self._initializer_ahead(kind):
            return self._initializer(start)
        modifiers = self.parse_declaration_modifiers()
        if self.type_declaration_ahead():
            return self.parse_type_declaration(modifiers)
        return self._member_rest(start, modifiers, owner, kind)

    def _initializer_ahead(self, kind: str) -> bool:
        if self.at(_OPEN_BRACE):
            return kind in _INSTANCE_INITIALIZERS
        return (
            self.at(_STATIC)
            and self.at(_OPEN_BRACE, 1)
            and kind in _STATIC_INITIALIZERS
        )

    def _member_rest(
        self,
        start: int,
        modifiers: Modifiers | None,
        owner: int | None,
        kind: str,
    ) -> Node:
        # Read a constructor, a compact constructor, a method or a
        # field.
        parameters = self.parse_type_parameters() if self.at("<") else ()
        if self.at_name() and self.at(_OPEN_PAREN, 1):
            return self._constructor(start, modifiers, parameters, owner, kind)
        if self.at_name() and self.at(_OPEN_BRACE, 1) and not parameters:
            return self._compact(start, modifiers, owner, kind)
        return self._method_or_field(start, modifiers, parameters, kind)

    def type_declaration_ahead(self) -> bool:
        """Say whether a type declaration starts here.

        Returns:
            The result.
        """
        token = self.peek()
        if token.kind == _KEYWORD_KIND and token.text in _TYPE_WORDS:
            return True
        if self.at(_AT) and self.at(_INTERFACE, 1):
            return True
        return (
            self.at_name(_RECORD)
            and self.at_name(None, 1)
            and (self.at(_OPEN_PAREN, 2) or self.at("<", 2))
        )

    def _initializer(self, start: int) -> Initializer:
        is_static = self.accept(_STATIC) is not None
        body = self.parse_block()
        self._check_calls(body, may_start=False)
        return Initializer(start, body.last, is_static, body)

    def _owned(self, owner: int | None) -> int:
        # Take the name of a constructor, which must be the name of its
        # type.
        if owner is None or self.peek().text != self.tokens[owner].text:
            raise self.fail()
        return self.advance()

    def _constructor(
        self,
        start: int,
        modifiers: Modifiers | None,
        type_parameters: tuple[TypeParameter, ...],
        owner: int | None,
        kind: str,
    ) -> ConstructorDecl:
        if kind not in _CONSTRUCTORS:
            raise self.fail()
        name = self._owned(owner)
        parameters = self.parse_formal_parameters()
        throws = self.parse_class_type_list() if self.accept("throws") else ()
        body = self.parse_block()
        self._check_calls(body, may_start=True)
        return ConstructorDecl(
            start,
            body.last,
            modifiers,
            type_parameters,
            name,
            parameters,
            throws,
            body,
        )

    def _compact(
        self,
        start: int,
        modifiers: Modifiers | None,
        owner: int | None,
        kind: str,
    ) -> CompactConstructorDecl:
        if kind != _RECORD:
            raise self.fail()
        name = self._owned(owner)
        body = self.parse_block()
        self._check_calls(body, may_start=False)
        return CompactConstructorDecl(start, body.last, modifiers, name, body)

    def _check_calls(self, body: Node, *, may_start: bool) -> None:
        # Refuse `this(...)` or `super(...)` as a statement of a body,
        # where it may not stand.
        #
        # It may stand as the first statement of a constructor. A call
        # in
        # a block inside the body is a plain statement, which the
        # statement grammar has already refused.
        statements = body.statements
        for index, statement in enumerate(statements):
            if _is_constructor_call(statement) and not (
                may_start and index == 0
            ):
                if may_start:
                    # A statement before `super(...)` is newer than Java
                    # 21.
                    before = tuple(item.first for item in statements[:index])
                    raise RefusalError("newer", statements[0].first, before)
                raise self.fail()

    # Methods and fields

    def _method_or_field(
        self,
        start: int,
        modifiers: Modifiers | None,
        type_parameters: tuple[TypeParameter, ...],
        kind: str,
    ) -> Node:
        found = self.parse_result_type()
        if self.at_name() and self.at(_OPEN_PAREN, 1):
            name = self.advance()
            read = self._element if kind == "annotation" else self._method
            return read(start, modifiers, type_parameters, found, name)
        if type_parameters or _is_void(self, found):
            raise self.fail()
        declared = self._declarators()
        return FieldDecl(
            start, self.expect(_SEMICOLON), modifiers, found, declared
        )

    def _method(
        self,
        start: int,
        modifiers: Modifiers | None,
        type_parameters: tuple[TypeParameter, ...],
        result: Node,
        name: int,
    ) -> MethodDecl:
        parameters = self.parse_formal_parameters()
        dimensions, _ = self.parse_dimensions()
        throws = self.parse_class_type_list() if self.accept("throws") else ()
        body: Block | None = None
        if self.at(_OPEN_BRACE):
            body = self.parse_block()
            self._check_calls(body, may_start=False)
            last = body.last
        else:
            last = self.expect(_SEMICOLON)
        return MethodDecl(
            start,
            last,
            modifiers,
            type_parameters,
            result,
            name,
            parameters,
            dimensions,
            throws,
            body,
            None,
        )

    def _element(
        self,
        start: int,
        modifiers: Modifiers | None,
        type_parameters: tuple[TypeParameter, ...],
        result: Node,
        name: int,
    ) -> MethodDecl:
        # Read the rest of an element of an annotation interface: `()`,
        # `default` and a value.
        if type_parameters or self.parse_formal_parameters():
            raise self.fail()
        dimensions, _ = self.parse_dimensions()
        value = self.parse_element_value() if self.accept("default") else None
        return MethodDecl(
            start,
            self.expect(_SEMICOLON),
            modifiers,
            (),
            result,
            name,
            (),
            dimensions,
            (),
            None,
            value,
        )


def _is_constructor_call(statement: Node) -> bool:
    return isinstance(statement, ExpressionStatement) and isinstance(
        statement.expression, ConstructorCall
    )


def _is_void(grammar: MemberGrammar, found: Node) -> bool:
    return (
        isinstance(found, PrimitiveType)
        and grammar.tokens[found.name].text == "void"
    )
