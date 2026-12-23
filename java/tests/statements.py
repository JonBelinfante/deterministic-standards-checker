# python-kind: test
"""The statement grammar with stand-ins for the declarations, and ways to read it."""

from javacheck.syntax import tree
from javacheck.syntax.cursor import Refusal
from javacheck.syntax.grammar_statements import StatementGrammar
from javacheck.syntax.lexer import lex


class Grammar(StatementGrammar):
    """The statement grammar, with small stand-ins for the declaration grammar."""

    def parse_class_body(self):
        self.skip_braces()
        return ()

    def skip_braces(self):
        self.expect("{")
        depth = 1
        while depth:
            depth += 1 if self.at("{") else -1 if self.at("}") else 0
            self.advance()

    def parse_type_declaration(self, modifiers):
        first = modifiers.first if modifiers is not None else self.pos
        self.advance()
        name = self.expect_name()
        if self.at("<"):
            self.parse_type_parameters()
        if self.accept("("):
            while not self.accept(")"):
                self.advance()
        self.skip_braces()
        return tree.ClassDecl(first, self.pos - 1, modifiers, name, (), (), None, (), ())


def grammar(text):
    lexed = lex(text)
    assert lexed.error is None, text
    return Grammar(lexed.tokens)


def read(text, method="parse_block_statement"):
    g = grammar(text)
    found = getattr(g, method)()
    assert g.pos == len(g.tokens), (text, g.pos)
    return found


def refused(test, text, method="parse_block_statement", kind="syntax"):
    g = grammar(text)
    with test.assertRaises(Refusal) as caught:
        getattr(g, method)()
        if g.pos != len(g.tokens):
            raise Refusal("syntax")
    test.assertEqual(caught.exception.kind, kind)
