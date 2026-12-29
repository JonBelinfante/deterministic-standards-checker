# python-kind: library
"""The grammar of lambdas, method references, switches and patterns.

A mixin on the expression grammar. It gives the four hooks that the
expression grammar calls: `parse_lambda()` (at the first token of a
lambda), `parse_method_reference(target)` (at `::`),
`parse_switch_expression()` (at `switch`) and `parse_pattern()` (after
`instanceof`, at the first token of the pattern, which may be `final`).

Two parts belong to later parts of the grammar, and the parser that
composes the mixins provides them:

- `parse_block()`: at `{`, a block of statements.
- `parse_block_statement()`: one statement or local declaration, up
  and with its end. A switch calls it for a `throw` after `->` and for
  every statement after `:`.

`parse_switch(kind)` is the switch of both the expression and the
statement: the statement grammar calls it with `SwitchStatement`.

A case body adds a level of its own, so a switch inside a switch costs
two levels: a switch takes about fifteen Python frames, and a hundred of
them would pass the recursion limit of the interpreter (Java decision
008).

A lambda is not read in a case label or a guard before `->`, where
`case a ? b : c -> x` ends the label at `->`. The flag that says so is
cleared inside any bracket and any nested level, so a lambda in the
argument of a call in a guard is read.
"""

__all__ = ["PatternGrammar"]

from collections.abc import Callable

from javacheck.syntax.grammar_expressions import ExpressionGrammar
from javacheck.syntax.tree import (
    DefaultLabel,
    ExpressionStatement,
    Lambda,
    Literal,
    MethodReference,
    Modifiers,
    Node,
    Parameter,
    PrimitiveType,
    RecordPattern,
    SwitchCase,
    SwitchExpression,
    SwitchStatement,
    TypePattern,
)

_DEFAULT = "default"
_CLOSE_BRACE = "}"
_OPEN_PAREN = "("
_OPEN_BRACE = "{"
_CLOSE_PAREN = ")"
_COMMA = ","

_PATTERNS = (TypePattern, RecordPattern)
_CASE_ENDS = ("case", _DEFAULT, _CLOSE_BRACE)


class PatternGrammar(ExpressionGrammar):
    """The productions for lambdas, switches and patterns."""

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

    # Lambdas and method references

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

    # Patterns

    def parse_pattern(self) -> Node:
        """Read a type pattern or a record pattern.

        Returns:
            The TypePattern or RecordPattern. The type is a reference
            type.
        """
        return self._pattern(top=True)

    def _pattern(self, *, top: bool) -> Node:
        start = self.pos
        modifiers = self._modifiers()
        found = self.parse_reference_type() if top else self.parse_type()
        if self.at(_OPEN_PAREN):
            if modifiers is not None or isinstance(found, PrimitiveType):
                raise self.fail()
            return self.nested(lambda: self._components(start, found))
        name = self.expect_name()
        return TypePattern(start, name, modifiers, found, name)

    def _components(self, start: int, found: Node) -> RecordPattern:
        self.expect(_OPEN_PAREN)
        patterns: list[Node] = []
        if not self.at(_CLOSE_PAREN):
            patterns.append(self._pattern(top=False))
            while self.accept(_COMMA):
                patterns.append(self._pattern(top=False))
        return RecordPattern(
            start, self.expect(_CLOSE_PAREN), found, tuple(patterns)
        )

    def _pattern_ahead(self) -> bool:
        # Say whether a pattern, and not a constant, starts a case
        # label.
        if self.at("final") or self.at("@"):
            return True
        start = self.pos
        found = self._attempt("label-type", self.parse_reference_type)
        ahead = found is not None and (self.at_name() or self.at(_OPEN_PAREN))
        self.pos = start
        return ahead

    # Switches

    def parse_switch_expression(self) -> Node:
        """Read a switch that has a value, up to the last `}`.

        Returns:
            The SwitchExpression.
        """
        return self.parse_switch(SwitchExpression)

    def parse_switch(
        self, kind: type[SwitchExpression] | type[SwitchStatement]
    ) -> Node:
        """Read `switch`, its selector and its cases.

        Args:
            kind: SwitchExpression or SwitchStatement.

        Returns:
            A node of that kind.
        """
        first = self.expect("switch")
        self.expect(_OPEN_PAREN)
        selector = self.nested(self._selector)
        cases = self.nested(self._cases)
        return kind(first, self.pos - 1, selector, cases)

    def _selector(self) -> Node:
        found = self.parse_expression()
        self.expect(_CLOSE_PAREN)
        return found

    def _cases(self) -> tuple[SwitchCase, ...]:
        # Read `{`, the cases and `}`; arrows and colons are not mixed.
        self.expect(_OPEN_BRACE)
        found: list[SwitchCase] = []
        while not self.at(_CLOSE_BRACE):
            found.append(self._case())
            if found[-1].is_arrow != found[0].is_arrow:
                raise self.fail()
        self.expect(_CLOSE_BRACE)
        return tuple(found)

    def _case(self) -> SwitchCase:
        first = self.pos
        labels: tuple[Node, ...] = ()
        guard = None
        is_default = self.accept(_DEFAULT) is not None
        if not is_default:
            self.expect("case")
            labels = self._labels()
            guard = self._guard(labels)
        if self.at("->"):
            self.advance()
            body = self.nested(self._arrow_body)
            return SwitchCase(
                first, body[-1].last, labels, guard, True, body, is_default
            )
        self.expect(":")
        body = self.nested(self._statements)
        last = body[-1].last if body else self.pos - 1
        return SwitchCase(first, last, labels, guard, False, body, is_default)

    def _labels(self) -> tuple[Node, ...]:
        found = [self._label()]
        while self.accept(_COMMA):
            if self.at(_DEFAULT) and _is_null(found[-1]):
                found.append(DefaultLabel(self.pos, self.advance()))
                break
            found.append(self._label())
        if len(found) > 1 and any(
            isinstance(item, _PATTERNS) for item in found
        ):
            raise self.fail()
        return tuple(found)

    def _label(self) -> Node:
        if self._pattern_ahead():
            return self.parse_pattern()
        return self._without_lambda(self.parse_conditional)

    def _guard(self, labels: tuple[Node, ...]) -> Node | None:
        if not self.at_name("when"):
            return None
        if not isinstance(labels[0], _PATTERNS):
            raise self.fail()
        self.advance()
        return self._without_lambda(self.parse_expression)

    def _arrow_body(self) -> tuple[Node, ...]:
        # Read what follows `->`: a block, a throw or an expression.
        if self.at(_OPEN_BRACE):
            return (self.parse_block(),)
        if self.at("throw"):
            return (self.parse_block_statement(),)
        value = self.parse_expression()
        return (ExpressionStatement(value.first, self.expect(";"), value),)

    def _statements(self) -> tuple[Node, ...]:
        found: list[Node] = []
        while not any(self.at(word) for word in _CASE_ENDS):
            found.append(self.parse_block_statement())
        return tuple(found)


def _is_null(label: Node) -> bool:
    return isinstance(label, Literal) and label.kind == "null"
