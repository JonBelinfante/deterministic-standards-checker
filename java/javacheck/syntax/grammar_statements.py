# python-kind: library
"""The grammar of statements and blocks.

The last mixin of the statements, on the control grammar, the simple
grammar and the local grammar below it. It gives `parse_block()` (at
`{`) and `parse_block_statement()` (one statement or local declaration,
with its end), which the pattern grammar calls from lambdas and
switches, and `parse_statement()` (a statement that is not a
declaration, as after `if (...)`). It also reads a label, `synchronized`
and a `switch` statement.

One part belongs to a later part of the grammar, and the parser that
composes the mixins provides it: `parse_type_declaration(modifiers)`, at
`class`, `interface`, `enum` or the word `record` of a local type, with
the modifiers already read (a Modifiers or None). It returns the
declaration.

Nesting (Java decision 008): a block adds a level. A statement that is
the body of a label or `synchronized` and is not a block adds one, and
so do the brackets of a header (see `grammar_control`).
"""

__all__ = ["StatementGrammar"]

from javacheck.syntax.grammar_control import ControlGrammar
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_stmts import (
    Block,
    ExpressionStatement,
    LabeledStatement,
    SwitchStatement,
    SynchronizedStatement,
)

_OPEN_BRACE = "{"
_SEMICOLON = ";"
_IDENT_KIND = "ident"
_KEYWORD_KIND = "keyword"
_COLON = ":"


class StatementGrammar(ControlGrammar):
    """The productions for blocks and statements."""

    # Blocks and the two entry points

    def parse_block(self) -> Node:
        """Read `{`, statements and `}`.

        Returns:
            The Block.
        """
        return self.nested(self._block)

    def _block(self) -> Block:
        first = self.expect(_OPEN_BRACE)
        found: list[Node] = []
        while not self.at("}"):
            found.append(self.parse_block_statement())
        return Block(first, self.expect("}"), tuple(found))

    def parse_block_statement(self) -> Node:
        """Read a statement or a local declaration, with its end.

        Returns:
            The statement.
        """
        found = self._declaration()
        return found if found is not None else self.parse_statement()

    def parse_statement(self) -> Node:
        """Read a statement that is not a declaration.

        Returns:
            The statement.
        """
        token = self.peek()
        if token.kind in (_KEYWORD_KIND, "sep") and token.text in _STATEMENTS:
            return _STATEMENTS[token.text](self)
        if token.kind == _IDENT_KIND:
            if self._yield_ahead():
                return self._yield()
            if self.at(_COLON, 1):
                return self._labeled()
        return self._expression_statement()

    def _labeled(self) -> Node:
        label = self.advance()
        self.advance()
        body = self._body()
        return LabeledStatement(label, body.last, label, body)

    def _switch_statement(self) -> Node:
        found = self.parse_switch(SwitchStatement)
        for case in found.cases:
            if case.is_arrow and not self._is_statement_body(case.body[0]):
                raise self.fail()
        return found

    def _is_statement_body(self, body: Node) -> bool:
        # Say whether the body of an arrow is a block, a throw or a call
        # or the like.
        if isinstance(body, ExpressionStatement):
            return self._is_statement_expression(body.expression)
        return True

    def _synchronized(self) -> Node:
        first = self.advance()
        lock = self._parenthesised()
        body = self.parse_block()
        return SynchronizedStatement(first, body.last, lock, body)


_STATEMENTS = {
    _OPEN_BRACE: StatementGrammar.parse_block,
    _SEMICOLON: StatementGrammar._empty,
    "if": StatementGrammar._if,
    "while": StatementGrammar._while,
    "do": StatementGrammar._do,
    "for": StatementGrammar._for,
    "try": StatementGrammar._try,
    "switch": StatementGrammar._switch_statement,
    "return": StatementGrammar._return,
    "break": StatementGrammar._jump,
    "continue": StatementGrammar._jump,
    "throw": StatementGrammar._throw,
    "assert": StatementGrammar._assert,
    "synchronized": StatementGrammar._synchronized,
}
