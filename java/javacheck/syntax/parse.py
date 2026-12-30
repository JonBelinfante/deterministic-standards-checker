# python-kind: library
"""The one entry point of the syntax module: bytes in, a result out.

A file is in one of five states (Java decision 005, amended by 020):

- "parsed": valid UTF-8 and an ordinary Java 21 compilation unit. The
  result holds the tokens, the comments and the tree.
- "newer": it uses one of the forms of STRUCT-002. `newer_at` is the raw
  offset of the first token of the first form.
- "module": a file named exactly `module-info.java` that reads as a
  modular compilation unit (JLS 7.3 and 7.7). The result holds the
  tokens, the comments and the modular unit.
- "not-parsed": the lexer or the grammar refused it, a limit was
  reached, or it is a `module` declaration that is not read as above:
  in another file name, or with a body that does not read. So is a
  `module-info.java` that holds no module declaration.
- "not-utf8": the bytes are not valid UTF-8, so there is no text.

`parse` never raises for any bytes. Its one deliberate exception is
whatever the `poll` function raises, which is how the five-second limit
stops a run. A refusal of the grammar is turned into the named error
here, and so is a `RecursionError`, so no input can raise (Java
decision 008).
"""

__all__ = ["MODULE_INFO", "Parsed", "parse"]

from collections.abc import Callable
from dataclasses import dataclass

from javacheck.syntax import newer
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.decode import Decoded, decode
from javacheck.syntax.errors import ParseError
from javacheck.syntax.grammar_modules import ModuleGrammar
from javacheck.syntax.kind import read_kind
from javacheck.syntax.lexer import lex
from javacheck.syntax.tokens import Comment, Lexed, Token
from javacheck.syntax.tree_decls import CompilationUnit
from javacheck.syntax.tree_modules import ModularUnit

_SECOND_LAST = -2
_SYNTAX = "syntax"


MODULE_INFO = "module-info.java"
MODULE = "module"
PARSED = "parsed"
NEWER = "newer"
NOT_PARSED = "not-parsed"
NOT_UTF8 = "not-utf8"


class Grammar(ModuleGrammar):
    """The whole grammar, on a cursor."""


@dataclass(frozen=True)
class Parsed:
    """Everything the rules need to know about the syntax of a file.

    Attributes:
        state: "parsed", "module", "newer", "not-parsed" or "not-utf8".
        decoded: The text of the file and the faults of its bytes.
        profile: The kind the file declares, or None.
        error: Why the file is not "parsed": the named error, or None.
        tokens: The tokens, only when the state is "parsed" or "module".
        comments: The comments, only when the state is "parsed" or
            "module".
        unit: The compilation unit, only when the state is "parsed".
        module: The modular unit, only when the state is "module".
        newer_at: The raw offset of the first token of the first newer
            form, only when the state is "newer".
        newer_reports: The raw offsets where STRUCT-002 reports each
            fault of a newer form (the name token of a compact source
            file, the processor of a template), in order, only when the
            state is "newer".
    """

    state: str
    decoded: Decoded
    profile: str | None
    error: ParseError | None
    tokens: tuple[Token, ...] = ()
    comments: tuple[Comment, ...] = ()
    unit: CompilationUnit | None = None
    module: ModularUnit | None = None
    newer_at: int | None = None
    newer_reports: tuple[int, ...] = ()


def _read_tree(
    tokens: tuple[Token, ...],
    comments: tuple[Comment, ...],
    poll: Callable[[str], None] | None,
) -> CompilationUnit | RefusalError:
    # Parse the tokens, giving the refusal when the grammar refuses.
    grammar = Grammar(tokens, poll)
    try:
        return grammar.parse_compilation_unit(comments)
    except RefusalError as refusal:
        return refusal
    except RecursionError:
        return RefusalError("nesting")


def _read_module(
    tokens: tuple[Token, ...],
    comments: tuple[Comment, ...],
    poll: Callable[[str], None] | None,
) -> ModularUnit | RefusalError | None:
    # Read the tokens as a modular unit. None means that no module
    # declaration begins the file, so it may be an ordinary unit.
    grammar = Grammar(tokens, poll)
    try:
        return grammar.parse_modular_unit(comments)
    except RefusalError as refusal:
        return None if refusal.kind == _SYNTAX else refusal
    except RecursionError:
        return RefusalError("nesting")


def _failed(
    decoded: Decoded,
    profile: str | None,
    kind: str,
    at: int | None,
    reports: tuple[int, ...] = (),
) -> Parsed:
    state = NEWER if kind == NEWER else NOT_PARSED
    marks = tuple(sorted(set(reports)))
    return Parsed(
        state,
        decoded,
        profile,
        ParseError(kind),
        newer_at=at,
        newer_reports=marks,
    )


def _processor_of(lexed: Lexed, at: int) -> int:
    # Give the offset of the processor of a template, which is before
    # `.`.
    tokens = lexed.tokens
    if len(tokens) >= 2 and tokens[-1].text == ".":
        return tokens[_SECOND_LAST].start
    return at


def _after_lexer(
    decoded: Decoded, profile: str | None, lexed: Lexed
) -> Parsed:
    # Say what a lexical error is: a string template, or a plain error.
    at = lexed.error_at
    if (
        lexed.error == "lexical"
        and at is not None
        and newer.template_at(decoded.text, at)
    ):
        return _failed(
            decoded, profile, NEWER, at, (_processor_of(lexed, at),)
        )
    return _failed(decoded, profile, lexed.error or "lexical", None)


def _after_syntax(
    decoded: Decoded,
    profile: str | None,
    lexed: Lexed,
    poll: Callable[[str], None] | None,
) -> Parsed:
    # Read the file again with its `_` and primitive patterns as names.
    #
    # The file is newer when that reads, and not parsed when it does
    # not.
    found = newer.find_all_in_tokens(lexed.tokens)
    if not found:
        return _failed(decoded, profile, _SYNTAX, None)
    offsets = tuple(lexed.tokens[index].start for index in found)
    tokens = newer.as_java21(lexed.tokens, found)
    again = _read_tree(tokens, lexed.comments, poll)
    if not isinstance(again, RefusalError):
        return _failed(decoded, profile, NEWER, min(offsets), offsets)
    if again.kind == NEWER and again.at is not None:
        marks = again.reports or (again.at,)
        both = offsets + tuple(tokens[index].start for index in marks)
        return _failed(decoded, profile, NEWER, min(both), both)
    return _failed(decoded, profile, again.kind, None)


def _after_refusal(
    decoded: Decoded,
    profile: str | None,
    lexed: Lexed,
    refusal: RefusalError,
    poll: Callable[[str], None] | None,
) -> Parsed:
    # Name the error of a refusal; a syntax error may hold a newer form.
    if refusal.kind == NEWER and refusal.at is not None:
        tokens = lexed.tokens
        marks = refusal.reports or (refusal.at,)
        offsets = tuple(tokens[index].start for index in marks)
        return _failed(
            decoded, profile, NEWER, tokens[refusal.at].start, offsets
        )
    if refusal.kind == _SYNTAX:
        return _after_syntax(decoded, profile, lexed, poll)
    return _failed(decoded, profile, refusal.kind, None)


def _module_result(
    decoded: Decoded,
    profile: str | None,
    lexed: Lexed,
    poll: Callable[[str], None] | None,
) -> Parsed | None:
    # Read a `module-info.java`: its result, or None for an ordinary
    # unit.
    found = _read_module(lexed.tokens, lexed.comments, poll)
    if found is None:
        return None
    if isinstance(found, RefusalError):
        return _after_refusal(decoded, profile, lexed, found, poll)
    return Parsed(
        MODULE,
        decoded,
        profile,
        None,
        lexed.tokens,
        lexed.comments,
        module=found,
    )


def _after_lexing(
    decoded: Decoded,
    profile: str | None,
    lexed: Lexed,
    poll: Callable[[str], None] | None,
    path: str,
) -> Parsed:
    # Read the tokens as a modular unit when the name is that of one
    # and a module declaration begins the file, else as an ordinary
    # unit. An ordinary unit is not what a `module-info.java` holds, so
    # it is not parsed (Java decision 020).
    is_module_info = path.rpartition("/")[2] == MODULE_INFO
    modular = None
    if is_module_info:
        modular = _module_result(decoded, profile, lexed, poll)
    if modular is not None:
        return modular
    found = _read_tree(lexed.tokens, lexed.comments, poll)
    if isinstance(found, RefusalError):
        return _after_refusal(decoded, profile, lexed, found, poll)
    if is_module_info:
        return _failed(decoded, profile, MODULE, None)
    return Parsed(
        PARSED, decoded, profile, None, lexed.tokens, lexed.comments, found
    )


def parse(
    data: bytes,
    poll: Callable[[str], None] | None = None,
    path: str = "",
) -> Parsed:
    """Read the syntax of a file.

    Args:
        data: The bytes of the file.
        poll: Called now and then as `poll("parsing")`, for the time
            limit. It may raise, and that is not caught.
        path: The path of the file, with `/` separators. A file whose
            last part is exactly `module-info.java` is read as a modular
            unit when a module declaration begins it. The file system is
            not read.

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
    return _after_lexing(decoded, profile, lexed, poll, path)
