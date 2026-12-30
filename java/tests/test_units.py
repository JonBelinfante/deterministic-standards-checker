# python-kind: test
"""The whole grammar, and ways to read a file or a member with it."""

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_declarations import DeclarationGrammar
from javacheck.syntax.lexer import lex


def grammar(text, limit=None):
    """Lex a text and give the grammar over its tokens.

    Args:
        text: Java source that must lex without an error.
        limit: The nesting limit for the grammar, or None for its own.

    Returns:
        The grammar, ready to parse.
    """
    lexed = lex(text)
    if lexed.error is not None:
        raise AssertionError(text)
    if limit is None:
        return DeclarationGrammar(lexed.tokens)
    return DeclarationGrammar(lexed.tokens, limit=limit)


def unit(text):
    """Read a whole file.

    Args:
        text: Java source that must lex without an error.

    Returns:
        The compilation unit.
    """
    lexed = lex(text)
    if lexed.error is not None:
        raise AssertionError(text)
    return DeclarationGrammar(lexed.tokens).parse_compilation_unit(
        lexed.comments
    )


def only(text):
    """Read a file that holds one type, and give the type.

    Args:
        text: Java source with exactly one top-level type.

    Returns:
        The one type declaration.
    """
    (found,) = unit(text).types
    return found


def member(text, kind="class", owner="A"):
    """Read one member as it stands in the body of a type named A.

    Args:
        text: The member, which must be read to the last token.
        kind: The kind of type that holds the member.
        owner: The name of the type that holds it.

    Returns:
        The member node.
    """
    parser = grammar(f"{owner} {text}")
    parser.advance()
    found = parser.parse_member(0, kind)
    if parser.pos != len(parser.tokens):
        raise AssertionError((text, parser.pos))
    return found


def refused(text, kind="syntax"):
    """Check that a file is refused, and with which kind of refusal.

    Args:
        text: Java source that the grammar must refuse.
        kind: The kind of refusal expected.
    """
    try:
        unit(text)
    except RefusalError as caught:
        found = caught.kind
    else:
        raise AssertionError(f"not refused: {text!r}")
    if found != kind:
        raise AssertionError(f"{text!r} refused as {found!r}, not {kind!r}")


def refused_member(text, kind="class"):
    """Check that a member is refused as a syntax error.

    Args:
        text: The member that the grammar must refuse.
        kind: The kind of type that holds the member.
    """
    parser = grammar(f"A {text}")
    parser.advance()
    try:
        parser.parse_member(0, kind)
        if parser.pos != len(parser.tokens):
            raise RefusalError("syntax")
    except RefusalError as caught:
        found = caught.kind
    else:
        raise AssertionError(f"not refused: {text!r}")
    if found != "syntax":
        raise AssertionError(f"{text!r} refused as {found!r}, not 'syntax'")
