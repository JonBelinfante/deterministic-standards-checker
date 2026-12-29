# python-kind: test
"""The pattern grammar with stand-ins for the statements."""

from javacheck.syntax import tree_stmts
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_patterns import PatternGrammar
from javacheck.syntax.lexer import lex


class Grammar(PatternGrammar):
    """The pattern grammar, with stand-ins for the statement grammar."""

    def parse_block(self):
        """Read a block of the statements this stand-in knows.

        Returns:
            The block node.
        """
        first = self.expect("{")
        found = []
        while not self.at("}"):
            found.append(self.parse_block_statement())
        return tree_stmts.Block(first, self.expect("}"), tuple(found))

    def parse_block_statement(self):
        """Read a throw, a yield, a break or an expression statement.

        Returns:
            The statement node.
        """
        first = self.pos
        if self.at("throw"):
            self.advance()
            value = self.parse_expression()
            return tree_stmts.ThrowStatement(first, self.expect(";"), value)
        if self.at("yield") or self.at("break"):
            self.advance()
            return tree_stmts.EmptyStatement(first, self.expect(";"))
        value = self.parse_expression()
        return tree_stmts.ExpressionStatement(first, self.expect(";"), value)

    def parse_class_body(self):
        """Read an empty class body, which is all the tests need.

        Returns:
            No members.
        """
        self.expect("{")
        self.expect("}")
        return ()


def grammar(text):
    """Lex a text and give the pattern grammar over its tokens.

    Args:
        text: Java source that must lex without an error.

    Returns:
        The grammar, ready to parse.
    """
    lexed = lex(text)
    if lexed.error is not None:
        raise AssertionError(text)
    return Grammar(lexed.tokens)


PRODUCTIONS = {
    "parse_expression": Grammar.parse_expression,
    "parse_pattern": Grammar.parse_pattern,
}


def read(text, method="parse_expression"):
    """Read a text with one production, to its last token.

    Args:
        text: Java source that must lex without an error.
        method: The name of the production, a key of `PRODUCTIONS`.

    Returns:
        The node read.
    """
    parser = grammar(text)
    found = PRODUCTIONS[method](parser)
    if parser.pos != len(parser.tokens):
        raise AssertionError((text, parser.pos))
    return found


def refused(text, method="parse_expression", kind="syntax"):
    """Check that a production refuses a text, and with which kind.

    Args:
        text: Java source that the production must refuse.
        method: The name of the production, a key of `PRODUCTIONS`.
        kind: The kind of refusal expected.
    """
    parser = grammar(text)
    try:
        PRODUCTIONS[method](parser)
        if parser.pos != len(parser.tokens):
            raise RefusalError("syntax")
    except RefusalError as caught:
        found = caught.kind
    else:
        raise AssertionError(f"not refused: {text!r}")
    if found != kind:
        raise AssertionError(f"{text!r} refused as {found!r}, not {kind!r}")
