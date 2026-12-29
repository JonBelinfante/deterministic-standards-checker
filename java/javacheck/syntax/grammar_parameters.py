# python-kind: library
"""The grammar of modifiers and of the parameters of a method.

A mixin on the statement grammar: the annotations and words before a
declaration, and the formal parameters of a method or constructor,
with the receiver parameter and the varargs.
"""

__all__ = ["ParameterGrammar"]

from javacheck.syntax.grammar_statements import StatementGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_types import ClassType, Modifiers, Parameter

_THREE_WORDS = 3

_CLASS = "class"
_INTERFACE = "interface"
_KEYWORD_KIND = "keyword"
_AT = "@"
_OPEN_PAREN = "("

_MODIFIER_WORDS = frozenset(
    (
        "public",
        "protected",
        "private",
        "static",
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


class ParameterGrammar(StatementGrammar):
    """The productions for modifiers and the parameters of a method."""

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
