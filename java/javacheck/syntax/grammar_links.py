# python-kind: library
"""The grammar of the links after a primary: dots, calls and indexes.

A mixin on the creator grammar. A primary and the dots, calls and
indexes after it are one `MemberChain`, read in a loop. `parse_chain`
calls `self.parse_primary()` and `self.parse_method_reference(target)`,
which later parts of the grammar provide.
"""

__all__ = ["LinkGrammar"]

from javacheck.syntax.grammar_creators import CreatorGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_exprs import (
    CallLink,
    ClassCreation,
    ConstructorCall,
    FieldLink,
    IndexLink,
    KeywordLink,
    MemberChain,
    NameExpression,
    NewLink,
)
from javacheck.syntax.tree_types import ArrayType, ClassType, PrimitiveType

_OPEN_PAREN = "("
_LESS_THAN = "<"
_SUPER = "super"
_DOUBLE_COLON = "::"
_CLOSE_BRACKET = "]"
_OPEN_BRACKET = "["
_DOT = "."
_CLASS = "class"
_THIS = "this"

_TYPE_ROOTS = (NameExpression, ClassType, ArrayType, PrimitiveType)


class LinkGrammar(CreatorGrammar):
    """The productions for a primary and the links after it."""

    def parse_chain(self) -> Node:
        """Read a primary and the links after it.

        Returns:
            The primary alone, or a MemberChain. A method reference or a
            qualified `super(...)` ends the chain and is returned.
        """
        root = self.parse_primary()
        links: list[Node] = []
        while self.at(_DOT) or self.at(_OPEN_BRACKET):
            link = (
                self._dot_link(root, links)
                if self.at(_DOT)
                else self._index_link()
            )
            if isinstance(link, ConstructorCall):
                return link
            links.append(link)
        if self.at(_DOUBLE_COLON):
            return self.parse_method_reference(_joined(root, links))
        return _joined(root, links)

    def _dot_link(self, root: Node, links: list[Node]) -> Node:
        dot = self.pos
        if self.at_name(None, 1):
            return self._named_link(dot)
        if self.at(_LESS_THAN, 1):
            return self._generic_link(dot, root, links)
        if self.at("new", 1):
            return self._new_link(dot)
        return self._dot_keyword(dot, root, links)

    def _named_link(self, dot: int) -> Node:
        # Read a field or a call after the dot at `dot`.
        self.advance()
        name = self.advance()
        if not self.at(_OPEN_PAREN):
            return FieldLink(dot, name, name)
        arguments = self.nested(self._argument_list)
        return CallLink(dot, self.pos - 1, None, name, arguments)

    def _generic_link(self, dot: int, root: Node, links: list[Node]) -> Node:
        # Read a call with type arguments, or `.<T>super(...)`.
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

    def _new_link(self, dot: int) -> Node:
        # Read `.new T(...)`, the creation of an inner class.
        self.advance()
        creation = self._creation()
        if not isinstance(creation, ClassCreation):
            raise self.fail()
        return NewLink(dot, creation.last, creation)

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


def _joined(root: Node, links: list[Node]) -> Node:
    if not links:
        return root
    return MemberChain(root.first, links[-1].last, root, tuple(links))
