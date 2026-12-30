# python-kind: library
"""The grammar of lambdas and method references.

A mixin on the expression grammar. It gives two of the four hooks that
the expression grammar calls: `parse_lambda()` (at the first token of a
lambda) and `parse_method_reference(target)` (at `::`). It also holds
the modifiers of a parameter or a pattern.

Two parts belong to later parts of the grammar, and the parser that
composes the mixins provides them:

- `parse_block()`: at `{`, a block of statements.
- `parse_pattern()`: after `instanceof` or in a case label.

A lambda is not read in a case label or a guard before `->`, where
`case a ? b : c -> x` ends the label at `->`. The flag that says so is
cleared inside any bracket and any nested level, so a lambda in the
argument of a call in a guard is read.
"""

__all__ = ["LambdaGrammar"]

from collections.abc import Callable

from javacheck.syntax.grammar_expressions import ExpressionGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_exprs import Lambda, MethodReference
from javacheck.syntax.tree_types import Modifiers, Parameter

_CLOSE_PAREN = ")"
_OPEN_PAREN = "("
_OPEN_BRACE = "{"
_COMMA = ","


class LambdaGrammar(ExpressionGrammar):
    """The productions for lambdas and method references."""

    _plain = False
    _inherited = False

    def nested[T](self, production: Callable[[], T]) -> T:
        """Run a production one level deeper.

        A lambda may stand again at the new level.

        Args:
            production: What to parse inside the new level.

        Returns:
            What the production gives.
        """
        saved = (self._plain, self._inherited)
        self._inherited = self._plain
        self._plain = False
        try:
            return super().nested(production)
        finally:
            self._plain, self._inherited = saved

    def _lambda_ahead(self) -> bool:
        return not self._plain and super()._lambda_ahead()

    def _conditional_false(self) -> Node:
        if self._inherited:
            self._plain = True
            return self.parse_conditional()
        return super()._conditional_false()

    def _without_lambda(self, production: Callable[[], Node]) -> Node:
        # Run a production that does not start a lambda at its top
        # level.
        saved = self._plain
        self._plain = True
        try:
            return production()
        finally:
            self._plain = saved

    def parse_lambda(self) -> Node:
        """Read a lambda: its parameters, `->` and its body.

        Returns:
            The Lambda. A body that is not a block is an expression.
        """
        first = self.pos
        if self.at(_OPEN_PAREN):
            parameters = self.nested(self._parameters)
        else:
            name = self.expect_name()
            parameters = (Parameter(name, name, None, None, False, name, 0),)
        self.expect("->")
        body = self.nested(self._lambda_body)
        return Lambda(
            first,
            body.last,
            parameters,
            self.tokens[first].text == _OPEN_PAREN,
            body,
        )

    def _lambda_body(self) -> Node:
        if self.at(_OPEN_BRACE):
            return self.parse_block()
        return self.parse_expression()

    def _parameters(self) -> tuple[Parameter, ...]:
        # Read `(`, parameters of one style and `)`.
        self.expect(_OPEN_PAREN)
        found: list[Parameter] = []
        if not self.at(_CLOSE_PAREN):
            read = (
                self._plain_parameter
                if self._implicit_ahead()
                else self._parameter
            )
            found.append(read())
            while self.accept(_COMMA):
                found.append(read())
        self.expect(_CLOSE_PAREN)
        if any(item.is_varargs for item in found[:-1]):
            raise self.fail()
        return tuple(found)

    def _implicit_ahead(self) -> bool:
        return self.at_name() and (
            self.at(_COMMA, 1) or self.at(_CLOSE_PAREN, 1)
        )

    def _plain_parameter(self) -> Parameter:
        name = self.expect_name()
        return Parameter(name, name, None, None, False, name, 0)

    def _parameter(self) -> Parameter:
        start = self.pos
        modifiers = self._modifiers()
        found = self.parse_type()
        varargs = self.accept("...") is not None
        name = self.expect_name()
        dimensions, _ = self.parse_dimensions()
        return Parameter(
            start, self.pos - 1, modifiers, found, varargs, name, dimensions
        )

    def _modifiers(self) -> Modifiers | None:
        # Read annotations and `final`, as before a pattern or a
        # parameter.
        start = self.pos
        annotations = []
        words = []
        order = []
        while True:
            if self.at("@") and self.at_name(None, 1):
                annotation = self.parse_annotation()
                annotations.append(annotation)
                order.append(annotation.first)
            elif self.at("final"):
                words.append(self.advance())
                order.append(words[-1])
            else:
                break
        if not order:
            return None
        return Modifiers(
            start, self.pos - 1, tuple(annotations), tuple(words), tuple(order)
        )

    def parse_method_reference(self, target: Node) -> Node:
        """Read `::`, optional type arguments and a name or `new`.

        Args:
            target: The expression or type before the colons.

        Returns:
            The MethodReference.
        """
        self.expect("::")
        arguments = self.parse_type_arguments() if self.at("<") else None
        name = self.advance() if self.at("new") else self.expect_name()
        return MethodReference(target.first, name, target, arguments, name)
