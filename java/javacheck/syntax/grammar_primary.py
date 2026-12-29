# python-kind: library
"""The grammar of primary expressions: names, literals, calls, creators.

A mixin on the type grammar. A primary and the dots, calls and indexes
after it are one `MemberChain`, read in a loop. The operators are in
`grammar_expressions`, which calls `parse_chain`; this part calls
`self.parse_expression`.

Some forms belong to later parts of the grammar, and the parser that
composes the mixins provides them:

- `parse_class_body()`: the braces and members of an anonymous class
  (declarations); it returns the members.
- `parse_method_reference(target)`: at "::", the rest of a method
  reference (patterns and lambdas).
- `parse_switch_expression()`: at "switch", a switch with a value.
"""

__all__ = ["PrimaryGrammar"]

from collections.abc import Callable

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_types import PRIMITIVES, TypeGrammar
from javacheck.syntax.tree import (
    ArrayCreation,
    ArrayInitializer,
    ArrayType,
    CallLink,
    ClassCreation,
    ClassType,
    ConstructorCall,
    FieldLink,
    IndexLink,
    KeywordLink,
    Literal,
    MemberChain,
    NameExpression,
    NewLink,
    Node,
    Parenthesized,
    PrimitiveType,
    SuperExpression,
    ThisExpression,
    UnqualifiedCall,
)

_OPEN_PAREN = "("
_LESS_THAN = "<"
_AT = "@"
_THIS = "this"
_SUPER = "super"
_DOUBLE_COLON = "::"
_CLOSE_PAREN = ")"
_OPEN_BRACKET = "["
_CLOSE_BRACKET = "]"
_OPEN_BRACE = "{"
_DOT = "."
_CLASS = "class"
_COMMA = ","
_CLOSE_BRACE = "}"

_LITERAL_KINDS = frozenset(("int", "float", "char", "string", "textblock"))
_LITERAL_WORDS = frozenset(("true", "false", "null"))
_SYMBOL_PRIMARIES = {
    _OPEN_PAREN: "_parenthesised",
    _LESS_THAN: "_generic_constructor_call",
    _AT: "_annotated_type",
}
_KEYWORD_PRIMARIES = {
    "new": "_creation",
    _THIS: "_this_or_super",
    _SUPER: "_this_or_super",
    "switch": "_switch",
    "void": "_type_primary",
    **{word: "_type_primary" for word in PRIMITIVES},
}
_TYPE_ROOTS = (NameExpression, ClassType, ArrayType, PrimitiveType)


class PrimaryGrammar(TypeGrammar):
    """The productions for primaries, links, creators, initialisers."""

    def parse_chain(self) -> Node:
        """Read a primary and the links after it.

        Returns:
            The primary alone, or a MemberChain. A method reference or a
            qualified `super(...)` ends the chain and is returned.
        """
        root = self.parse_primary()
        links: list[Node] = []
        while True:
            if self.at(_DOUBLE_COLON):
                return self.parse_method_reference(_joined(root, links))
            if self.at(_DOT):
                link = self._dot_link(root, links)
            elif self.at(_OPEN_BRACKET):
                link = self._index_link()
            else:
                return _joined(root, links)
            if isinstance(link, ConstructorCall):
                return link
            links.append(link)

    def parse_primary(self) -> Node:
        """Read a literal, a name, a call, a creator or a bracket.

        Returns:
            The expression. A `this(...)` or `super(...)` is a
            ConstructorCall.

        Raises:
            RefusalError: No primary starts here.
        """
        token = self.peek()
        if token.kind in _LITERAL_KINDS or token.text in _LITERAL_WORDS:
            return self._literal()
        if token.kind == "ident":
            return self._name()
        if token.kind in ("sep", "op") and token.text in _SYMBOL_PRIMARIES:
            return getattr(self, _SYMBOL_PRIMARIES[token.text])()
        if token.kind == "keyword" and token.text in _KEYWORD_PRIMARIES:
            return getattr(self, _KEYWORD_PRIMARIES[token.text])()
        raise self.fail()

    def _parenthesised(self) -> Node:
        first = self.advance()
        inner = self.nested(self.parse_expression)
        return Parenthesized(first, self.expect(_CLOSE_PAREN), inner)

    def _generic_constructor_call(self) -> Node:
        # Read `<T>this(...)` or `<T>super(...)`, an explicit call with
        # type arguments.
        type_arguments = self.parse_type_arguments()
        if not (self.at(_THIS) or self.at(_SUPER)) or not self.at(
            _OPEN_PAREN, 1
        ):
            raise self.fail()
        index = self.advance()
        arguments = self.nested(self._argument_list)
        return ConstructorCall(
            index, self.pos - 1, index, None, arguments, type_arguments
        )

    def _literal(self) -> Node:
        token = self.peek()
        index = self.advance()
        kind = token.kind if token.kind in _LITERAL_KINDS else token.text
        return Literal(index, index, kind)

    def _switch(self) -> Node:
        return self.parse_switch_expression()

    def _this_or_super(self) -> Node:
        word = self.peek().text
        index = self.advance()
        if self.at(_OPEN_PAREN):
            arguments = self.nested(self._argument_list)
            return ConstructorCall(index, self.pos - 1, index, None, arguments)
        if word == _THIS:
            return ThisExpression(index, index)
        if self.at(_DOT) or self.at(_DOUBLE_COLON):
            return SuperExpression(index, index)
        raise self.fail()

    def _name(self) -> Node:
        if self._type_like_ahead():
            found = self._attempt("type-target", self._type_then_tail)
            if found is not None:
                return found
        index = self.advance()
        if self.at(_OPEN_PAREN):
            arguments = self.nested(self._argument_list)
            return UnqualifiedCall(index, self.pos - 1, index, arguments)
        return NameExpression(index, index, index)

    def _type_like_ahead(self) -> bool:
        # Say whether a name is followed by `<` or by `[` `]`.
        ahead = 0
        while self.at(_DOT, ahead + 1) and self.at_name(None, ahead + 2):
            ahead += 2
        return self.at(_LESS_THAN, ahead + 1) or (
            self.at(_OPEN_BRACKET, ahead + 1)
            and self.at(_CLOSE_BRACKET, ahead + 2)
        )

    def _attempt[T](self, name: str, production: Callable[[], T]) -> T | None:
        # Try a production; a refusal of any kind leaves the cursor.
        start = self.pos
        try:
            return self.speculate(name, production)
        except RefusalError:
            self.pos = start
            return None

    def _type_then_tail(self) -> Node:
        found = self.parse_type()
        if self.at(_DOUBLE_COLON):
            return found
        if (
            self.at(_DOT)
            and self.at(_CLASS, 1)
            and not isinstance(found, ClassType)
        ):
            return found
        raise self.fail()

    def _annotated_type(self) -> Node:
        # Read an annotated type that is the target of a method
        # reference.
        found = self.parse_type()
        if self.at(_DOUBLE_COLON):
            return found
        raise self.fail()

    def _type_primary(self) -> Node:
        if self.at("void"):
            index = self.advance()
            found: Node = PrimitiveType(index, index, (), index)
            if self.at(_DOT) and self.at(_CLASS, 1):
                return found
            raise self.fail()
        found = self.parse_type()
        if self.at(_DOUBLE_COLON) or (self.at(_DOT) and self.at(_CLASS, 1)):
            return found
        raise self.fail()

    def _dot_link(self, root: Node, links: list[Node]) -> Node:
        dot = self.pos
        if self.at_name(None, 1):
            self.advance()
            name = self.advance()
            if not self.at(_OPEN_PAREN):
                return FieldLink(dot, name, name)
            arguments = self.nested(self._argument_list)
            return CallLink(dot, self.pos - 1, None, name, arguments)
        if self.at(_LESS_THAN, 1):
            self.advance()
            type_arguments = self.parse_type_arguments()
            if self.at(_SUPER) and self.at(_OPEN_PAREN, 1):
                keyword = self.advance()
                arguments = self.nested(self._argument_list)
                return ConstructorCall(
                    root.first,
                    self.pos - 1,
                    keyword,
                    _joined(root, links),
                    arguments,
                    type_arguments,
                )
            name = self.expect_name()
            arguments = self.nested(self._argument_list)
            return CallLink(dot, self.pos - 1, type_arguments, name, arguments)
        if self.at("new", 1):
            self.advance()
            creation = self._creation()
            if not isinstance(creation, ClassCreation):
                raise self.fail()
            return NewLink(dot, creation.last, creation)
        return self._dot_keyword(dot, root, links)

    def _dot_keyword(self, dot: int, root: Node, links: list[Node]) -> Node:
        word = self.peek(1).text
        if self.peek(1).kind != "keyword" or word not in (
            _THIS,
            _CLASS,
            _SUPER,
        ):
            raise self.fail()
        if word == _SUPER and self.at(_OPEN_PAREN, 2):
            self.advance()
            keyword = self.advance()
            arguments = self.nested(self._argument_list)
            qualifier = _joined(root, links)
            return ConstructorCall(
                root.first, self.pos - 1, keyword, qualifier, arguments
            )
        if not (
            isinstance(root, _TYPE_ROOTS)
            and all(isinstance(link, FieldLink) for link in links)
        ):
            raise self.fail()
        self.advance()
        return KeywordLink(dot, self.advance(), word)

    def _index_link(self) -> Node:
        first = self.advance()
        index = self.nested(self.parse_expression)
        return IndexLink(first, self.expect(_CLOSE_BRACKET), index)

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
                raise self.fail()  # JLS 15.10.1: an array creator has no diamond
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


def _joined(root: Node, links: list[Node]) -> Node:
    if not links:
        return root
    return MemberChain(root.first, links[-1].last, root, tuple(links))
