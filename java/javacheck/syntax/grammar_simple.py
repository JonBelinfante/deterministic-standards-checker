# python-kind: library
"""The grammar of the simple statements.

A mixin on the local grammar: the empty statement, an expression
statement, `return`, `throw`, `break`, `continue`, `assert` and
`yield`. `yield` is a statement when an operand follows it, and a name
otherwise.
"""

__all__ = ["SimpleGrammar"]

from javacheck.syntax.grammar_locals import LocalGrammar
from javacheck.syntax.tokens import Token
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_exprs import (
    Assignment,
    CallLink,
    ClassCreation,
    ConstructorCall,
    MemberChain,
    NewLink,
    PostfixExpression,
    PrefixExpression,
    UnqualifiedCall,
)
from javacheck.syntax.tree_stmts import (
    AssertStatement,
    BreakStatement,
    ContinueStatement,
    EmptyStatement,
    ExpressionStatement,
    ReturnStatement,
    ThrowStatement,
    YieldStatement,
)

_SEMICOLON = ";"
_COLON = ":"
_KEYWORD_KIND = "keyword"
_OPEN_PAREN = "("
_IDENT_KIND = "ident"
_YIELD_WORDS = frozenset(
    ("new", "switch", "this", "super", "true", "false", "null")
)
_YIELD_OPERATORS = frozenset(("!", "~", "+", "-"))
_OPERAND_KINDS = frozenset(
    (_IDENT_KIND, "int", "float", "char", "string", "textblock")
)
_STATEMENT_CALLS = (UnqualifiedCall, ConstructorCall, ClassCreation)


class SimpleGrammar(LocalGrammar):
    """The productions for the simple statements."""

    def _empty(self) -> Node:
        index = self.advance()
        return EmptyStatement(index, index)

    def _expression_statement(self) -> Node:
        value = self._statement_expression()
        return ExpressionStatement(value.first, self.expect(_SEMICOLON), value)

    def _statement_expression(self) -> Node:
        # Read an expression that may stand alone: a call, assignment or
        # the like.
        value = self.parse_expression()
        if not self._is_statement_expression(value):
            raise self.fail()
        return value

    def _is_statement_expression(self, value: Node) -> bool:
        if isinstance(
            value, (Assignment, PostfixExpression, *_STATEMENT_CALLS)
        ):
            return True
        if isinstance(value, PrefixExpression):
            return self.tokens[value.operator].text in ("++", "--")
        return isinstance(value, MemberChain) and isinstance(
            value.links[-1], (CallLink, NewLink)
        )

    def _return(self) -> Node:
        first = self.advance()
        value = None if self.at(_SEMICOLON) else self.parse_expression()
        return ReturnStatement(first, self.expect(_SEMICOLON), value)

    def _throw(self) -> Node:
        first = self.advance()
        value = self.parse_expression()
        return ThrowStatement(first, self.expect(_SEMICOLON), value)

    def _jump(self) -> Node:
        kind = BreakStatement if self.at("break") else ContinueStatement
        first = self.advance()
        label = self.advance() if self.at_name() else None
        return kind(first, self.expect(_SEMICOLON), label)

    def _assert(self) -> Node:
        first = self.advance()
        condition = self.parse_expression()
        message = self.parse_expression() if self.accept(_COLON) else None
        return AssertStatement(
            first, self.expect(_SEMICOLON), condition, message
        )

    def _yield(self) -> Node:
        first = self.advance()
        value = self.parse_expression()
        return YieldStatement(first, self.expect(_SEMICOLON), value)

    def _yield_ahead(self) -> bool:
        # Say whether `yield` here starts a statement and is not a name.
        if not self.at_name("yield"):
            return False
        return _is_yield_operand(
            self.peek(1), ends_statement=self.at(_SEMICOLON, 2)
        )


def _is_yield_operand(token: Token, *, ends_statement: bool) -> bool:
    # Say whether a token can start the operand of `yield`.
    if token.kind == _KEYWORD_KIND:
        return token.text in _YIELD_WORDS
    if token.kind == "sep":
        return token.text == _OPEN_PAREN
    if token.text in ("++", "--"):
        return not ends_statement
    return token.kind in _OPERAND_KINDS or (
        token.kind == "op" and token.text in _YIELD_OPERATORS
    )
