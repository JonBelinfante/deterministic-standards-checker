# python-kind: library
"""The grammar of primary expressions: names, literals and calls.

A mixin on the link grammar. It reads a literal, a name, a bracket, a
creator, a call and the type forms that start a method reference or
`.class`; the links after a primary are in `grammar_links`, and the
creators in `grammar_creators`. The operators are in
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
from javacheck.syntax.grammar_links import LinkGrammar
from javacheck.syntax.grammar_types import PRIMITIVES
from javacheck.syntax.tokens import Token
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_exprs import (
    ConstructorCall,
    Literal,
    NameExpression,
    Parenthesized,
    SuperExpression,
    ThisExpression,
    UnqualifiedCall,
)
from javacheck.syntax.tree_types import ClassType, PrimitiveType

_OPEN_PAREN = "("
_LESS_THAN = "<"
_AT = "@"
_THIS = "this"
_SUPER = "super"
_DOUBLE_COLON = "::"
_CLOSE_PAREN = ")"
_OPEN_BRACKET = "["
_CLOSE_BRACKET = "]"
_DOT = "."
_CLASS = "class"

_LITERAL_KINDS = frozenset(("int", "float", "char", "string", "textblock"))
_LITERAL_WORDS = frozenset(("true", "false", "null"))


class PrimaryGrammar(LinkGrammar):
    """The productions for primaries."""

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
        if token.kind == "sep" and token.text == _OPEN_PAREN:
            # A later grammar overrides this production.
            return self._parenthesised()
        reader = _reader_of(token)
        if reader is None:
            raise self.fail()
        return reader(self)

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


_SYMBOL_PRIMARIES = {
    _LESS_THAN: PrimaryGrammar._generic_constructor_call,
    _AT: PrimaryGrammar._annotated_type,
}
_KEYWORD_PRIMARIES = {
    "new": PrimaryGrammar._creation,
    _THIS: PrimaryGrammar._this_or_super,
    _SUPER: PrimaryGrammar._this_or_super,
    "switch": PrimaryGrammar._switch,
    "void": PrimaryGrammar._type_primary,
    **dict.fromkeys(PRIMITIVES, PrimaryGrammar._type_primary),
}


def _reader_of(token: Token) -> Callable[[PrimaryGrammar], Node] | None:
    # Give the production that a symbol or a keyword starts, or None.
    if token.kind in ("sep", "op"):
        return _SYMBOL_PRIMARIES.get(token.text)
    if token.kind == "keyword":
        return _KEYWORD_PRIMARIES.get(token.text)
    return None
