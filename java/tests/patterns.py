# python-kind: test
"""The pattern grammar with stand-ins for the statements."""

from javacheck.syntax import tree
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_patterns import PatternGrammar
from javacheck.syntax.lexer import lex


class Grammar(PatternGrammar):
    """The pattern grammar, with stand-ins for the statement grammar."""

    def parse_block(self):
        """Parse block.

        Returns:
            The result.
        """
        first = self.expect("{")
        found = []
        while not self.at("}"):
            found.append(self.parse_block_statement())
        return tree.Block(first, self.expect("}"), tuple(found))

    def parse_block_statement(self):
        """Parse block statement.

        Returns:
            The result.
        """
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
        """Parse class body.

        Returns:
            The result.
        """
        self.expect("{")
        self.expect("}")
        return ()


def grammar(text):
    """Give the grammar.

    Args:
        text: The text.

    Returns:
        The result.
    """
    lexed = lex(text)
    assert lexed.error is None, text
    return Grammar(lexed.tokens)


def read(text, method="parse_expression"):
    """Read the value.

    Args:
        text: The text.
        method: The method.

    Returns:
        The result.
    """
    parser = grammar(text)
    found = getattr(parser, method)()
    assert parser.pos == len(parser.tokens), (text, parser.pos)
    return found


def refused(test, text, method="parse_expression", kind="syntax"):
    """Give the refused.

    Args:
        test: The test.
        text: The text.
        method: The method.
        kind: The kind.
    """
    parser = grammar(text)
    with test.assertRaises(RefusalError) as caught:
        getattr(parser, method)()
        if parser.pos != len(parser.tokens):
            raise RefusalError("syntax")
    test.assertEqual(caught.exception.kind, kind)
