# python-kind: library
"""The grammar of local declarations.

A mixin on the pattern grammar. It reads a local variable, with its
modifiers, its type and its declarators, and tells a local type from a
statement. `parse_type_declaration(modifiers)`, at `class`, `interface`,
`enum` or the word `record` of a local type, belongs to a later part of
the grammar, and the parser that composes the mixins provides it. So do
`parse_variable_initializer()` and the productions of statements.

A name followed by a name is a declaration whatever the first name holds
(`a<b> c;`), so the type is read by speculation and kept in the memo.
`record` starts a declaration only when a name and `(` or `<` follow.
"""

__all__ = ["LocalGrammar"]

from javacheck.syntax.grammar_patterns import PatternGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_stmts import (
    LocalClassStatement,
    LocalVariableStatement,
)
from javacheck.syntax.tree_types import Modifiers, VariableDeclarator

_SEMICOLON = ";"
_FINAL = "final"
_IDENT_KIND = "ident"
_OPEN_PAREN = "("
_KEYWORD_KIND = "keyword"

_PRIMITIVES = (
    "boolean",
    "byte",
    "char",
    "double",
    "float",
    "int",
    "long",
    "short",
)
_DECLARATION_WORDS = frozenset(
    (
        _FINAL,
        "abstract",
        "static",
        "strictfp",
        "class",
        "interface",
        "enum",
        *_PRIMITIVES,
    )
)
_LOCAL_WORDS = frozenset((_FINAL, "abstract", "static", "strictfp"))
_TYPE_WORDS = ("class", "interface", "enum")


class LocalGrammar(PatternGrammar):
    """The productions for local declarations."""

    def _declaration(self) -> Node | None:
        # Read a local variable or a local type, or give None at a
        # statement.
        if not self._declaration_may_start():
            return None
        start = self.pos
        modifiers = self._local_modifiers()
        if self._type_declaration_ahead():
            found = self.parse_type_declaration(modifiers)
            return LocalClassStatement(start, found.last, found)
        self._check_variable_modifiers(modifiers)
        declared = self._variable_type(modifiers)
        if declared is None:
            return None
        names = self._declarators()
        return LocalVariableStatement(
            start, self.expect(_SEMICOLON), modifiers, declared, names
        )

    def _declaration_may_start(self) -> bool:
        token = self.peek()
        if token.kind == _IDENT_KIND:
            return not self._yield_ahead()
        return token.text in _DECLARATION_WORDS or self.at("@")

    def _check_variable_modifiers(self, modifiers: Modifiers | None) -> None:
        # Refuse a word that a variable cannot have: only `final` may
        # stand.
        if modifiers is not None and any(
            self.tokens[word].text != _FINAL for word in modifiers.words
        ):
            raise self.fail()

    def _type_declaration_ahead(self) -> bool:
        if (
            self.peek().kind == _KEYWORD_KIND
            and self.peek().text in _TYPE_WORDS
        ):
            return True
        return (
            self.at_name("record")
            and self.at_name(None, 1)
            and (self.at(_OPEN_PAREN, 2) or self.at("<", 2))
        )

    def _local_modifiers(self) -> Modifiers | None:
        # Read annotations and the words that a local declaration may
        # have.
        start = self.pos
        annotations = []
        words = []
        order = []
        while True:
            if self.at("@") and self.at_name(None, 1):
                annotations.append(self.parse_annotation())
                order.append(annotations[-1].first)
            elif (
                self.peek().kind == _KEYWORD_KIND
                and self.peek().text in _LOCAL_WORDS
            ):
                words.append(self.advance())
                order.append(words[-1])
            else:
                break
        if not order:
            return None
        return Modifiers(
            start, self.pos - 1, tuple(annotations), tuple(words), tuple(order)
        )

    def _variable_type(self, modifiers: Modifiers | None) -> Node | None:
        # Read the type of a variable declaration, or give None.
        #
        # With modifiers a type must follow. Without, a type that is
        # followed by a name is a declaration, and anything else is not.
        if modifiers is not None:
            return self.parse_type()
        return self._attempt("local-type", self._type_before_name)

    def _type_before_name(self) -> Node:
        found = self.parse_type()
        if not self.at_name():
            raise self.fail()
        return found

    def _declarators(self) -> tuple[VariableDeclarator, ...]:
        found = [self._declarator()]
        while self.accept(","):
            found.append(self._declarator())
        return tuple(found)

    def _declarator(self) -> VariableDeclarator:
        name = self.expect_name()
        dimensions, _ = self.parse_dimensions()
        initializer = (
            self.parse_variable_initializer() if self.accept("=") else None
        )
        return VariableDeclarator(
            name, self.pos - 1, name, dimensions, initializer
        )
