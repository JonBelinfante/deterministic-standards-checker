# python-kind: library
"""Whether a piece of text reads as Java statements or declarations.

CMT-001 asks of a comment whether its text, after the marker, parses
as one or more statements or declarations. The text is lexed and read
with the grammar of the file, as block statements, as the members of a
class, or as a compilation unit (a `package`, `import` and type
declarations). Nothing is run, and a refusal of any kind is only "no".
"""

__all__ = ["reads_as_code"]

from collections.abc import Callable

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_declarations import DeclarationGrammar
from javacheck.syntax.lexer import lex
from javacheck.syntax.tokens import Token

_ENDS = frozenset((";", "{", "}"))
type _Read = Callable[[tuple[Token, ...]], None]


class _Reader(DeclarationGrammar):
    """The whole grammar, on the tokens of a piece of text."""


def _statements(tokens: tuple[Token, ...]) -> None:
    reader = _Reader(tokens)
    while reader.pos < len(tokens):
        reader.parse_block_statement()


def _members(tokens: tuple[Token, ...]) -> None:
    reader = _Reader(tokens)
    while reader.pos < len(tokens):
        reader.parse_member(None, "class")


def _unit(tokens: tuple[Token, ...]) -> None:
    _Reader(tokens).parse_compilation_unit()


def _reads(read: _Read, tokens: tuple[Token, ...]) -> bool:
    try:
        read(tokens)
    except (RefusalError, RecursionError):
        return False
    return True


def reads_as_code(text: str) -> bool:
    """Say whether a text is statements or declarations of Java.

    Args:
        text: The text of a comment without its markers.

    Returns:
        True when it has tokens, ends in `;`, `{` or `}`, and reads as
        block statements, as class members or as a compilation unit.
    """
    lexed = lex(text)
    tokens = lexed.tokens
    if lexed.error is not None or not tokens:
        return False
    last = tokens[-1]
    if last.kind != "sep" or last.text not in _ENDS:
        return False
    return any(_reads(read, tokens) for read in (_statements, _members, _unit))
