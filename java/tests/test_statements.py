# python-kind: test
"""The statement grammar with stand-ins for the declarations."""

from javacheck.syntax import tree_decls
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_statements import StatementGrammar
from javacheck.syntax.lexer import lex


class Grammar(StatementGrammar):
    """The statement grammar, with stand-ins for the declarations."""

    def parse_class_body(self):
        """Skip a class body, which is all the tests need of it.

        Returns:
            No members.
        """
        self.skip_braces()
        return ()

    def skip_braces(self):
        """Skip a pair of braces and everything between them."""
        self.expect("{")
        depth = 1
        while depth:
            depth += 1 if self.at("{") else -1 if self.at("}") else 0
            self.advance()

    def parse_type_declaration(self, modifiers):
        """Read a class declaration with a skipped body.

        Args:
            modifiers: The modifiers node already read, or None.

        Returns:
            The class node, with no members.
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
        return tree_decls.ClassDecl(
            first, self.pos - 1, modifiers, name, (), (), None, (), ()
        )


def grammar(text):
    """Lex a text and give the statement grammar over its tokens.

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
    "parse_block_statement": Grammar.parse_block_statement,
    "parse_statement": Grammar.parse_statement,
}


def read(text, method="parse_block_statement"):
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


def refused(text, method="parse_block_statement", kind="syntax"):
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
