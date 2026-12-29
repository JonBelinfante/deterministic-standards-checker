# python-kind: library
"""The grammar of the members of a class body.

A mixin on the statement grammar: modifiers, fields, methods,
constructors, the compact constructor of a record, initialisers and the
parameters of a method. It reads one member with `parse_member(owner,
kind)`.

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
from javacheck.syntax.grammar_statements import StatementGrammar
from javacheck.syntax.tree import (
    Block,
    ClassType,
    CompactConstructorDecl,
    ConstructorCall,
    ConstructorDecl,
    ExpressionStatement,
    FieldDecl,
    Initializer,
    MethodDecl,
    Modifiers,
    Node,
    Parameter,
    PrimitiveType,
    TypeParameter,
)

_THREE_WORDS = 3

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

_MODIFIER_WORDS = frozenset(
    (
        "public",
        "protected",
        "private",
        _STATIC,
        "final",
        "abstract",
        "native",
        "synchronized",
        "transient",
        "volatile",
        "strictfp",
        "default",
    )
)
_SEALED_NEXT = _MODIFIER_WORDS | {_CLASS, _INTERFACE}
_TYPE_WORDS = (_CLASS, _INTERFACE, _ENUM)
_INSTANCE_INITIALIZERS = frozenset((_CLASS, _ENUM, "anonymous"))
_STATIC_INITIALIZERS = _INSTANCE_INITIALIZERS | {_RECORD}
_CONSTRUCTORS = frozenset((_CLASS, _ENUM, _RECORD))


class MemberGrammar(StatementGrammar):
    """The productions for the members of a type."""

    # Modifiers

    def parse_declaration_modifiers(self) -> Modifiers | None:
        """Read the annotations and words before a declaration.

        `sealed` and `non-sealed` are words only where a modifier or a
        type keyword follows. The token of `non-sealed` kept is `non`.

        Returns:
            The modifiers, or None when there are none.

        Raises:
            RefusalError: A word is written twice, or `non-sealed` is
            spaced.
        """
        start = self.pos
        annotations: list[Node] = []
        words: list[int] = []
        order: list[int] = []
        while self._modifier(annotations, words, order):
            pass
        if not order:
            return None
        return Modifiers(
            start, self.pos - 1, tuple(annotations), tuple(words), tuple(order)
        )

    def _modifier(
        self, annotations: list[Node], words: list[int], order: list[int]
    ) -> bool:
        if self.at(_AT) and self.at_name(None, 1):
            annotations.append(self.parse_annotation())
            order.append(annotations[-1].first)
            return True
        length = self._word_length()
        if length == 0:
            return False
        if self.peek().text in {self.tokens[word].text for word in words}:
            raise self.fail()
        words.append(self.pos)
        order.append(self.pos)
        for _ in range(length):
            self.advance()
        return True

    def _word_length(self) -> int:
        # Give the tokens of the modifier word ahead: 1, 3 for
        # `non-sealed`, else 0.
        token = self.peek()
        if token.kind == _KEYWORD_KIND:
            return 1 if token.text in _MODIFIER_WORDS else 0
        if self.at_name("sealed"):
            return 1 if self._sealed_next() else 0
        return self._non_sealed_length()

    def _non_sealed_length(self) -> int:
        if not (
            self.at_name("non")
            and self.at("-", 1)
            and self.at_name("sealed", 2)
        ):
            return 0
        if not self._touching(0) or not self._touching(1):
            raise self.fail()
        return _THREE_WORDS

    def _sealed_next(self) -> bool:
        following = self.peek(1)
        if following.kind == _KEYWORD_KIND:
            return following.text in _SEALED_NEXT
        return self.at(_AT, 1)

    def _touching(self, ahead: int) -> bool:
        # Say whether two tokens touch, with no white space or comment
        # between.
        return self.peek(ahead).end == self.peek(ahead + 1).start

    # Members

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
            return self._method(
                start, modifiers, type_parameters, found, name, kind
            )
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
        kind: str,
    ) -> MethodDecl:
        if kind == "annotation":
            return self._element(
                start, modifiers, type_parameters, result, name
            )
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

    # Parameters

    def parse_formal_parameters(self) -> tuple[Parameter, ...]:
        """Read `(`, the parameters of a method or constructor and `)`.

        The first may be a receiver parameter, `Type this` or `Type
        Outer.this`, whose name is the token of `this`. A varargs
        parameter is the last.

        Returns:
            The parameters, none or more.
        """
        self.expect(_OPEN_PAREN)
        found: list[Parameter] = []
        if not self.at(")"):
            found.append(self._formal_parameter(first=True))
            while self.accept(","):
                found.append(self._formal_parameter(first=False))
        self.expect(")")
        if any(item.is_varargs for item in found[:-1]):
            raise self.fail()
        return tuple(found)

    def _formal_parameter(self, *, first: bool) -> Parameter:
        start = self.pos
        modifiers = self._modifiers()
        found = self.parse_type()
        varargs = self.parse_varargs()
        if (
            first
            and isinstance(found, ClassType)
            and not varargs
            and self._receiver_ahead()
        ):
            name = self._receiver_name()
            return Parameter(start, name, modifiers, found, False, name, 0)
        name = self.expect_name()
        dimensions, _ = self.parse_dimensions()
        return Parameter(
            start, self.pos - 1, modifiers, found, varargs, name, dimensions
        )

    def parse_varargs(self) -> bool:
        """Read the optional `...` of a parameter, with annotations.

        Returns:
            True when `...` was read.

        Raises:
            RefusalError: Annotations stand with no `...` after them.
        """
        annotations = self.parse_annotations()
        if self.accept("..."):
            return True
        if annotations:
            raise self.fail()
        return False

    def _receiver_ahead(self) -> bool:
        ahead = 0
        while self.at_name(None, ahead) and self.at(".", ahead + 1):
            ahead += 2
        return self.at("this", ahead)

    def _receiver_name(self) -> int:
        while not self.at("this"):
            self.advance()
        return self.advance()


def _is_constructor_call(statement: Node) -> bool:
    return isinstance(statement, ExpressionStatement) and isinstance(
        statement.expression, ConstructorCall
    )


def _is_void(grammar: MemberGrammar, found: Node) -> bool:
    return (
        isinstance(found, PrimitiveType)
        and grammar.tokens[found.name].text == "void"
    )
