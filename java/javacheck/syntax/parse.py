# python-kind: library
"""The one entry point of the syntax module: bytes in, a result out.

A file is in one of four states (Java decision 005):

- "parsed": valid UTF-8 and an ordinary Java 21 compilation unit. The
  result holds the tokens, the comments and the tree.
- "newer": it uses one of the forms of STRUCT-002. `newer_at` is the raw
  offset of the first token of the first form.
- "not-parsed": the lexer or the grammar refused it, a limit was
  reached, or it is a `module` declaration.
- "not-utf8": the bytes are not valid UTF-8, so there is no text.

`parse` never raises for any bytes. Its one deliberate exception is
whatever the `poll` function raises, which is how the five-second limit
stops a run. A refusal of the grammar is turned into the named error
here, and so is a `RecursionError`, so no input can raise (Java
decision 008).
"""

__all__ = ["Parsed", "parse"]

from collections.abc import Callable
from dataclasses import dataclass

from javacheck.syntax import newer
from javacheck.syntax.cursor import Refusal
from javacheck.syntax.decode import Decoded, decode
from javacheck.syntax.errors import ParseError
from javacheck.syntax.grammar_declarations import DeclarationGrammar
from javacheck.syntax.kind import read_kind
from javacheck.syntax.lexer import lex
from javacheck.syntax.tokens import Comment, Lexed, Token
from javacheck.syntax.tree import CompilationUnit

PARSED = "parsed"
NEWER = "newer"
NOT_PARSED = "not-parsed"
NOT_UTF8 = "not-utf8"


class Grammar(DeclarationGrammar):
    """The whole grammar, on a cursor."""


@dataclass(frozen=True)
class Parsed:
    """Everything the rules need to know about the syntax of a file.

    Attributes:
        state: "parsed", "newer", "not-parsed" or "not-utf8".
        decoded: The text of the file and the faults of its bytes.
        profile: The kind the file declares, or None.
        error: Why the file is not "parsed": the named error, or None.
        tokens: The tokens, only when the state is "parsed".
        comments: The comments, only when the state is "parsed".
        unit: The compilation unit, only when the state is "parsed".
        newer_at: The raw offset of the first token of the first newer
            form, only when the state is "newer".
    """

    state: str
    decoded: Decoded
    profile: str | None
    error: ParseError | None
    tokens: tuple[Token, ...] = ()
    comments: tuple[Comment, ...] = ()
    unit: CompilationUnit | None = None
    newer_at: int | None = None


def _read_tree(
    tokens: tuple[Token, ...],
    comments: tuple[Comment, ...],
    poll: Callable[[str], None] | None,
) -> CompilationUnit | Refusal:
    """Parse the tokens, giving the refusal when the grammar refuses."""
    grammar = Grammar(tokens, poll)
    try:
        return grammar.parse_compilation_unit(comments)
    except Refusal as refusal:
        return refusal
    except RecursionError:
        return Refusal("nesting")


def _failed(decoded: Decoded, profile: str | None, kind: str, at: int | None) -> Parsed:
    state = NEWER if kind == "newer" else NOT_PARSED
    return Parsed(state, decoded, profile, ParseError(kind), newer_at=at)


def _after_lexer(decoded: Decoded, profile: str | None, lexed: Lexed) -> Parsed:
    """Say what a lexical error is: a string template, or a plain error."""
    at = lexed.error_at
    if lexed.error == "lexical" and at is not None and newer.template_at(decoded.text, at):
        return _failed(decoded, profile, "newer", at)
    return _failed(decoded, profile, lexed.error or "lexical", None)


def _after_refusal(
    decoded: Decoded, profile: str | None, lexed: Lexed, refusal: Refusal
) -> Parsed:
    """Name the error of a refusal; a syntax error may hold a newer form."""
    if refusal.kind == "newer" and refusal.at is not None:
        return _failed(decoded, profile, "newer", lexed.tokens[refusal.at].start)
    if refusal.kind == "syntax":
        found = newer.find_in_tokens(lexed.tokens)
        if found is not None:
            return _failed(decoded, profile, "newer", found)
    return _failed(decoded, profile, refusal.kind, None)


def parse(data: bytes, poll: Callable[[str], None] | None = None) -> Parsed:
    """Read the syntax of a file.

    Args:
        data: The bytes of the file.
        poll: Called now and then as `poll("parsing")`, for the time
            limit. It may raise, and that is not caught.

    Returns:
        The state of the file, its kind and what the state gives.
    """
    decoded = decode(data)
    if not decoded.valid:
        return Parsed(NOT_UTF8, decoded, None, ParseError("encoding"))
    profile = read_kind(decoded.text)
    lexed = lex(decoded.text)
    if lexed.error is not None:
        return _after_lexer(decoded, profile, lexed)
    found = _read_tree(lexed.tokens, lexed.comments, poll)
    if isinstance(found, Refusal):
        return _after_refusal(decoded, profile, lexed, found)
    return Parsed(PARSED, decoded, profile, None, lexed.tokens, lexed.comments, found)
