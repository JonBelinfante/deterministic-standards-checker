# python-kind: test
"""The pattern grammar with stand-ins for the statements, and ways to read it."""

from javacheck.syntax import tree
from javacheck.syntax.cursor import Refusal
from javacheck.syntax.grammar_patterns import PatternGrammar
from javacheck.syntax.lexer import lex


class Grammar(PatternGrammar):
    """The pattern grammar, with small stand-ins for the statement grammar."""

    def parse_block(self):
        first = self.expect("{")
        found = []
        while not self.at("}"):
            found.append(self.parse_block_statement())
        return tree.Block(first, self.expect("}"), tuple(found))

    def parse_block_statement(self):
        first = self.pos
        if self.at("throw"):
            self.advance()
            value = self.parse_expression()
            return tree.ThrowStatement(first, self.expect(";"), value)
        if self.at("yield") or self.at("break"):
            self.advance()
            return tree.EmptyStatement(first, self.expect(";"))
        value = self.parse_expression()
        return tree.ExpressionStatement(first, self.expect(";"), value)

    def parse_class_body(self):
        self.expect("{")
        self.expect("}")
        return ()


def grammar(text):
    lexed = lex(text)
    assert lexed.error is None, text
    return Grammar(lexed.tokens)


def read(text, method="parse_expression"):
    g = grammar(text)
    found = getattr(g, method)()
    assert g.pos == len(g.tokens), (text, g.pos)
    return found


def refused(test, text, method="parse_expression", kind="syntax"):
    g = grammar(text)
    with test.assertRaises(Refusal) as caught:
        getattr(g, method)()
        if g.pos != len(g.tokens):
            raise Refusal("syntax")
    test.assertEqual(caught.exception.kind, kind)
