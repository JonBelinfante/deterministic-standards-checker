# python-kind: library
"""The grammar of conditions, loops and `try`.

A mixin on the simple grammar. The body of `if`, `else`, `while`, `do`,
`for` and a label that is not a block adds a level (Java decision 008),
and so do the brackets of a header, so a long run of bodies without
braces is refused at the limit. `if`, any number of `else if` and the
last `else` are read by one loop and add nothing.
"""

__all__ = ["ControlGrammar"]

from collections.abc import Callable

from javacheck.syntax.grammar_simple import SimpleGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_exprs import FieldLink, MemberChain, NameExpression
from javacheck.syntax.tree_stmts import (
    CatchClause,
    DoStatement,
    ExpressionStatement,
    ForEachStatement,
    ForStatement,
    IfBranch,
    IfChain,
    LocalVariableStatement,
    Resource,
    TryStatement,
    WhileStatement,
)

_OPEN_BRACE = "{"
_SEMICOLON = ";"
_IF = "if"
_OPEN_PAREN = "("
_CLOSE_PAREN = ")"
_COLON = ":"


class ControlGrammar(SimpleGrammar):
    """The productions for conditions, loops and `try`."""

    def _body(self) -> Node:
        # Read the statement under `if`, `while`, a label and the like.
        if self.at(_OPEN_BRACE):
            return self.parse_block()
        return self.nested(self.parse_statement)

    def _parenthesised(self) -> Node:
        # Read `(`, an expression and `)` in a level of its own.
        return self.nested(self._condition)

    def _condition(self) -> Node:
        self.expect(_OPEN_PAREN)
        found = self.parse_expression()
        self.expect(_CLOSE_PAREN)
        return found

    def _if(self) -> Node:
        branches = [self._branch()]
        otherwise = None
        while self.accept("else"):
            if not self.at(_IF):
                otherwise = self._body()
                break
            branches.append(self._branch())
        last = otherwise.last if otherwise is not None else branches[-1].last
        return IfChain(branches[0].first, last, tuple(branches), otherwise)

    def _branch(self) -> IfBranch:
        first = self.expect(_IF)
        condition = self._parenthesised()
        body = self._body()
        return IfBranch(first, body.last, condition, body)

    def _while(self) -> Node:
        first = self.advance()
        condition = self._parenthesised()
        body = self._body()
        return WhileStatement(first, body.last, condition, body)

    def _do(self) -> Node:
        first = self.advance()
        body = self._body()
        self.expect("while")
        condition = self._parenthesised()
        return DoStatement(first, self.expect(_SEMICOLON), body, condition)

    def _for(self) -> Node:
        first = self.advance()
        header = self.nested(self._for_header)
        return header(first, self._body())

    def _each_colon(self) -> bool:
        # Say whether the name next is followed by brackets and a colon.
        ahead = 1
        while self.at("[", ahead) and self.at("]", ahead + 1):
            ahead += 2
        return self.at(_COLON, ahead)

    def _for_header(self) -> Callable[[int, Node], Node]:
        # Read `(` to `)`; give the function that adds the first token
        # and body.
        self.expect(_OPEN_PAREN)
        start = self.pos
        modifiers = self._modifiers()
        found = self._variable_type(modifiers)
        if found is not None and self.at_name() and self._each_colon():
            name = self.advance()
            self.parse_dimensions()
            self.advance()
            iterable = self.parse_expression()
            self.expect(_CLOSE_PAREN)
            return lambda first, body: ForEachStatement(
                first, body.last, modifiers, found, name, iterable, body
            )
        if found is not None:
            declared = self._declarators()
            init: tuple[Node, ...] = (
                LocalVariableStatement(
                    start, self.pos - 1, modifiers, found, declared
                ),
            )
        else:
            init = tuple(
                ExpressionStatement(item.first, item.last, item)
                for item in self._expressions(_SEMICOLON)
            )
        self.expect(_SEMICOLON)
        condition = None if self.at(_SEMICOLON) else self.parse_expression()
        self.expect(_SEMICOLON)
        update = self._expressions(_CLOSE_PAREN)
        self.expect(_CLOSE_PAREN)
        return lambda first, body: ForStatement(
            first, body.last, init, condition, update, body
        )

    def _expressions(self, end: str) -> tuple[Node, ...]:
        # Read statement expressions separated by commas, or none before
        # `end`.
        if self.at(end):
            return ()
        found = [self._statement_expression()]
        while self.accept(","):
            found.append(self._statement_expression())
        return tuple(found)

    def _try(self) -> Node:
        first = self.advance()
        resources = (
            self.nested(self._resources) if self.at(_OPEN_PAREN) else ()
        )
        body = self.parse_block()
        catches = []
        while self.at("catch"):
            catches.append(self.nested(self._catch))
        final = self.parse_block() if self.accept("finally") else None
        if not (resources or catches or final is not None):
            raise self.fail()
        last = _last_of(body, catches, final)
        return TryStatement(
            first, last, resources, body, tuple(catches), final
        )

    def _resources(self) -> tuple[Resource, ...]:
        self.expect(_OPEN_PAREN)
        found = [self._resource()]
        while self.accept(_SEMICOLON) and not self.at(_CLOSE_PAREN):
            found.append(self._resource())
        self.expect(_CLOSE_PAREN)
        return tuple(found)

    def _resource(self) -> Resource:
        start = self.pos
        modifiers = self._modifiers()
        found = self._variable_type(modifiers)
        if found is None:
            value = self.parse_expression()
            if not _is_variable(value):
                raise self.fail()
            return Resource(start, value.last, None, None, None, value)
        name = self.expect_name()
        self.expect("=")
        value = self.parse_expression()
        return Resource(start, value.last, modifiers, found, name, value)

    def _catch(self) -> CatchClause:
        first = self.expect("catch")
        self.expect(_OPEN_PAREN)
        modifiers = self._modifiers()
        types = [self.parse_class_type()]
        while self.accept("|"):
            types.append(self.parse_class_type())
        name = self.expect_name()
        self.expect(_CLOSE_PAREN)
        body = self.parse_block()
        return CatchClause(
            first, body.last, modifiers, tuple(types), name, body
        )


def _is_variable(value: Node) -> bool:
    # Say whether an expression is a name or a field access, as a
    # resource may be.
    if isinstance(value, NameExpression):
        return True
    return isinstance(value, MemberChain) and all(
        isinstance(link, FieldLink) for link in value.links
    )


def _last_of(
    body: Node, catches: list[CatchClause], final: Node | None
) -> int:
    # Give the last token of a try: the end of `finally`, the last catch
    # or the body.
    if final is not None:
        return final.last
    return catches[-1].last if catches else body.last
