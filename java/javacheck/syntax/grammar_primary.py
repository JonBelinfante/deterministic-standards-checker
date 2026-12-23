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
from typing import TypeVar

from javacheck.syntax.cursor import Refusal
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

_T = TypeVar("_T")
_LITERAL_KINDS = frozenset(("int", "float", "char", "string", "textblock"))
_LITERAL_WORDS = frozenset(("true", "false", "null"))
_SYMBOL_PRIMARIES = {"(": "_parenthesised", "<": "_generic_constructor_call", "@": "_annotated_type"}
_KEYWORD_PRIMARIES = {
    "new": "_creation",
    "this": "_this_or_super",
    "super": "_this_or_super",
    "switch": "_switch",
    "void": "_type_primary",
    **{word: "_type_primary" for word in PRIMITIVES},
}
_TYPE_ROOTS = (NameExpression, ClassType, ArrayType, PrimitiveType)


class PrimaryGrammar(TypeGrammar):
    """The productions for primaries, links, creators and initialisers."""

    def parse_chain(self) -> Node:
        """Read a primary and the links after it.

        Returns:
            The primary alone, or a MemberChain. A method reference or a
            qualified `super(...)` ends the chain and is returned.
        """
        root = self.parse_primary()
        links: list[Node] = []
        while True:
            if self.at("::"):
                return self.parse_method_reference(_joined(root, links))  # type: ignore[attr-defined, no-any-return]
            if self.at("."):
                link = self._dot_link(root, links)
            elif self.at("["):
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
            Refusal: No primary starts here.
        """
        token = self.peek()
        if token.kind in _LITERAL_KINDS or token.text in _LITERAL_WORDS:
            return self._literal()
        if token.kind == "ident":
            return self._name()
        if token.kind in ("sep", "op") and token.text in _SYMBOL_PRIMARIES:
            return getattr(self, _SYMBOL_PRIMARIES[token.text])()  # type: ignore[no-any-return]
        if token.kind == "keyword" and token.text in _KEYWORD_PRIMARIES:
            return getattr(self, _KEYWORD_PRIMARIES[token.text])()  # type: ignore[no-any-return]
        raise self.fail()

    def _parenthesised(self) -> Node:
        first = self.advance()
        inner = self.nested(self.parse_expression)  # type: ignore[attr-defined]
        return Parenthesized(first, self.expect(")"), inner)

    def _generic_constructor_call(self) -> Node:
        """Read `<T>this(...)` or `<T>super(...)`, an explicit call with type arguments."""
        type_arguments = self.parse_type_arguments()
        if not (self.at("this") or self.at("super")) or not self.at("(", 1):
            raise self.fail()
        index = self.advance()
        arguments = self.nested(self._argument_list)
        return ConstructorCall(index, self.pos - 1, index, None, arguments, type_arguments)

    def _literal(self) -> Node:
        token = self.peek()
        index = self.advance()
        kind = token.kind if token.kind in _LITERAL_KINDS else token.text
        return Literal(index, index, kind)

    def _switch(self) -> Node:
        return self.parse_switch_expression()  # type: ignore[attr-defined, no-any-return]

    def _this_or_super(self) -> Node:
        word = self.peek().text
        index = self.advance()
        if self.at("("):
            arguments = self.nested(self._argument_list)
            return ConstructorCall(index, self.pos - 1, index, None, arguments)
        if word == "this":
            return ThisExpression(index, index)
        if self.at(".") or self.at("::"):
            return SuperExpression(index, index)
        raise self.fail()

    def _name(self) -> Node:
        if self._type_like_ahead():
            found = self._attempt("type-target", self._type_then_tail)
            if found is not None:
                return found
        index = self.advance()
        if self.at("("):
            arguments = self.nested(self._argument_list)
            return UnqualifiedCall(index, self.pos - 1, index, arguments)
        return NameExpression(index, index, index)

    def _type_like_ahead(self) -> bool:
        """Say whether a name is followed by `<` or by `[` `]`."""
        ahead = 0
        while self.at(".", ahead + 1) and self.at_name(None, ahead + 2):
            ahead += 2
        return self.at("<", ahead + 1) or (
            self.at("[", ahead + 1) and self.at("]", ahead + 2)
        )

    def _attempt(self, name: str, production: Callable[[], _T]) -> _T | None:
        """Try a production; a refusal of any kind leaves the cursor."""
        start = self.pos
        try:
            return self.speculate(name, production)
        except Refusal:
            self.pos = start
            return None

    def _type_then_tail(self) -> Node:
        found = self.parse_type()
        if self.at("::"):
            return found
        if self.at(".") and self.at("class", 1) and not isinstance(found, ClassType):
            return found
        raise self.fail()

    def _annotated_type(self) -> Node:
        """Read an annotated type that is the target of a method reference."""
        found = self.parse_type()
        if self.at("::"):
            return found
        raise self.fail()

    def _type_primary(self) -> Node:
        if self.at("void"):
            index = self.advance()
            found: Node = PrimitiveType(index, index, (), index)
            if self.at(".") and self.at("class", 1):
                return found
            raise self.fail()
        found = self.parse_type()
        if self.at("::") or (self.at(".") and self.at("class", 1)):
            return found
        raise self.fail()

    def _dot_link(self, root: Node, links: list[Node]) -> Node:
        dot = self.pos
        if self.at_name(None, 1):
            self.advance()
            name = self.advance()
            if not self.at("("):
                return FieldLink(dot, name, name)
            arguments = self.nested(self._argument_list)
            return CallLink(dot, self.pos - 1, None, name, arguments)
        if self.at("<", 1):
            self.advance()
            type_arguments = self.parse_type_arguments()
            if self.at("super") and self.at("(", 1):
                keyword = self.advance()
                arguments = self.nested(self._argument_list)
                return ConstructorCall(
                    root.first, self.pos - 1, keyword, _joined(root, links), arguments,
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
        if self.peek(1).kind != "keyword" or word not in ("this", "class", "super"):
            raise self.fail()
        if word == "super" and self.at("(", 2):
            self.advance()
            keyword = self.advance()
            arguments = self.nested(self._argument_list)
            qualifier = _joined(root, links)
            return ConstructorCall(
                root.first, self.pos - 1, keyword, qualifier, arguments
            )
        if not (isinstance(root, _TYPE_ROOTS) and all(
            isinstance(link, FieldLink) for link in links
        )):
            raise self.fail()
        self.advance()
        return KeywordLink(dot, self.advance(), word)

    def _index_link(self) -> Node:
        first = self.advance()
        index = self.nested(self.parse_expression)  # type: ignore[attr-defined]
        return IndexLink(first, self.expect("]"), index)

    def _argument_list(self) -> tuple[Node, ...]:
        """Read `(`, the arguments and `)`; it runs inside `nested`."""
        self.expect("(")
        found: list[Node] = []
        if not self.at(")"):
            found.append(self.parse_expression())  # type: ignore[attr-defined]
            while self.accept(","):
                found.append(self.parse_expression())  # type: ignore[attr-defined]
        self.expect(")")
        return tuple(found)

    def parse_arguments(self) -> tuple[Node, ...]:
        """Read the arguments of a call, in brackets.

        Returns:
            The arguments, none or more.
        """
        return self.nested(self._argument_list)

    def _creation(self) -> Node:
        first = self.advance()
        type_arguments = self.parse_type_arguments() if self.at("<") else None
        found = self.parse_type(True)
        array = self._array_creation(first, found, type_arguments)
        if array is not None:
            return array
        if isinstance(found, PrimitiveType) or not self.at("("):
            raise self.fail()
        arguments = self.nested(self._argument_list)
        body = self._anonymous_body()
        return ClassCreation(first, self.pos - 1, type_arguments, found, arguments, body)

    def _array_creation(
        self, first: int, found: Node, type_arguments: tuple[Node, ...] | None
    ) -> Node | None:
        """Read the rest of `new T[...]`, or give None when the type is not an array's."""
        starts_array = isinstance(found, ArrayType) or self.at("[") or self.at("@")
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
        if not self.at("{"):
            return None
        # Java decision 008: an anonymous body counts as three levels.
        return self.nested(  # type: ignore[no-any-return]
            lambda: self.nested(self.parse_class_body)  # type: ignore[attr-defined]
        )

    def _array_with_initializer(self, first: int, found: ArrayType) -> Node:
        if not self.at("{"):
            raise self.fail()
        initializer = self.parse_array_initializer()
        return ArrayCreation(
            first, initializer.last, found.element, (), found.dimensions, initializer
        )

    def _array_with_sizes(self, first: int, element: Node) -> Node:
        sizes: list[Node] = []
        while self.at("[") or self.at("@"):
            size = self.speculate("size", self._size)
            if size is None:
                break
            sizes.append(size)
        count, _ = self.parse_dimensions()
        if not sizes or self.at("[") or self.at("@"):
            raise self.fail()
        return ArrayCreation(
            first, self.pos - 1, element, tuple(sizes), len(sizes) + count, None
        )

    def _size(self) -> Node:
        """Read one annotated size of an array creation: `@A [1]`."""
        self.parse_annotations()
        self.expect("[")
        if self.at("]"):
            raise self.fail()
        size = self.nested(self.parse_expression)  # type: ignore[attr-defined]
        self.expect("]")
        return size  # type: ignore[no-any-return]

    def parse_array_initializer(self) -> ArrayInitializer:
        """Read the braces round the elements of an array.

        Returns:
            The initialiser. A trailing comma is allowed.
        """
        return self.nested(self._array_initializer)

    def _array_initializer(self) -> ArrayInitializer:
        first = self.expect("{")
        elements: list[Node] = []
        if self.at(",") and self.at("}", 1):
            self.advance()
        while not self.at("}"):
            elements.append(self.parse_variable_initializer())
            if not self.accept(","):
                break
        return ArrayInitializer(first, self.expect("}"), tuple(elements))

    def parse_variable_initializer(self) -> Node:
        """Read what follows `=` in a declaration, or an array element.

        Returns:
            An ArrayInitializer or an expression.
        """
        if self.at("{"):
            return self.parse_array_initializer()
        return self.parse_expression()  # type: ignore[attr-defined, no-any-return]


def _has_diamond(found: Node) -> bool:
    element = found.element if isinstance(found, ArrayType) else found
    return isinstance(element, ClassType) and any(
        segment.arguments == () for segment in element.segments
    )


def _joined(root: Node, links: list[Node]) -> Node:
    if not links:
        return root
    return MemberChain(root.first, links[-1].last, root, tuple(links))
