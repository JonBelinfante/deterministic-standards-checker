# python-kind: test
"""The whole grammar, and ways to read a file or a member with it."""

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_declarations import DeclarationGrammar
from javacheck.syntax.lexer import lex


def grammar(text, limit=None):
    """Give the grammar.

    Args:
        text: The text.
        limit: The limit.

    Returns:
        The result.
    """
    lexed = lex(text)
    assert lexed.error is None, text
    if limit is None:
        return DeclarationGrammar(lexed.tokens)
    return DeclarationGrammar(lexed.tokens, limit=limit)


def unit(text):
    """Read a whole file.

    Args:
        text: The text.

    Returns:
        The result.
    """
    lexed = lex(text)
    assert lexed.error is None, text
    return DeclarationGrammar(lexed.tokens).parse_compilation_unit(
        lexed.comments
    )


def only(text):
    """Read a file that holds one type, and give the type.

    Args:
        text: The text.

    Returns:
        The result.
    """
    (found,) = unit(text).types
    return found


def member(text, kind="class", owner="A"):
    """Read one member as it stands in the body of a type named A.

    Args:
        text: The text.
        kind: The kind.
        owner: The owner.

    Returns:
        The result.
    """
    parser = grammar(f"{owner} {text}")
    parser.advance()
    found = parser.parse_member(0, kind)
    assert parser.pos == len(parser.tokens), (text, parser.pos)
    return found


def refused(test, text, kind="syntax"):
    """Give the refused.

    Args:
        test: The test.
        text: The text.
        kind: The kind.
    """
    with test.assertRaises(RefusalError) as caught:
        unit(text)
    test.assertEqual(caught.exception.kind, kind)


def refused_member(test, text, kind="class"):
    """Give the refused member.

    Args:
        test: The test.
        text: The text.
        kind: The kind.
    """
    parser = grammar(f"A {text}")
    parser.advance()
    with test.assertRaises(RefusalError) as caught:
        parser.parse_member(0, kind)
        if parser.pos != len(parser.tokens):
            raise RefusalError("syntax")
    test.assertEqual(caught.exception.kind, "syntax")
