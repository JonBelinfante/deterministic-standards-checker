# python-kind: test
"""The whole grammar, and ways to read a file or a member with it."""

from javacheck.syntax.cursor import Refusal
from javacheck.syntax.grammar_declarations import DeclarationGrammar
from javacheck.syntax.lexer import lex


def grammar(text, limit=None):
    lexed = lex(text)
    assert lexed.error is None, text
    if limit is None:
        return DeclarationGrammar(lexed.tokens)
    return DeclarationGrammar(lexed.tokens, limit=limit)


def unit(text):
    """Read a whole file."""
    lexed = lex(text)
    assert lexed.error is None, text
    return DeclarationGrammar(lexed.tokens).parse_compilation_unit(lexed.comments)


def only(text):
    """Read a file that holds one type, and give the type."""
    (found,) = unit(text).types
    return found


def member(text, kind="class", owner="A"):
    """Read one member as it stands in the body of a type named A."""
    g = grammar(f"{owner} {text}")
    g.advance()
    found = g.parse_member(0, kind)
    assert g.pos == len(g.tokens), (text, g.pos)
    return found


def refused(test, text, kind="syntax"):
    with test.assertRaises(Refusal) as caught:
        unit(text)
    test.assertEqual(caught.exception.kind, kind)


def refused_member(test, text, kind="class"):
    g = grammar(f"A {text}")
    g.advance()
    with test.assertRaises(Refusal) as caught:
        g.parse_member(0, kind)
        if g.pos != len(g.tokens):
            raise Refusal("syntax")
    test.assertEqual(caught.exception.kind, "syntax")
