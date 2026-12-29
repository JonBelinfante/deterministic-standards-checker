# python-kind: test
"""The statement grammar with stand-ins for the declarations."""

from javacheck.syntax import tree
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_statements import StatementGrammar
from javacheck.syntax.lexer import lex


class Grammar(StatementGrammar):
    """The statement grammar, with stand-ins for the declarations."""

    def parse_class_body(self):
        """Parse class body.

        Returns:
            The result.
        """
        self.skip_braces()
        return ()

    def skip_braces(self):
        """Give the skip braces."""
        self.expect("{")
        depth = 1
        while depth:
            depth += 1 if self.at("{") else -1 if self.at("}") else 0
            self.advance()

    def parse_type_declaration(self, modifiers):
        """Parse type declaration.

        Args:
            modifiers: The modifiers.

        Returns:
            The result.
        """
        first = modifiers.first if modifiers is not None else self.pos
        self.advance()
        name = self.expect_name()
        if self.at("<"):
            self.parse_type_parameters()
        if self.accept("("):
            while not self.accept(")"):
                self.advance()
        self.skip_braces()
        return tree.ClassDecl(
            first, self.pos - 1, modifiers, name, (), (), None, (), ()
        )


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


def read(text, method="parse_block_statement"):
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


def refused(test, text, method="parse_block_statement", kind="syntax"):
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
