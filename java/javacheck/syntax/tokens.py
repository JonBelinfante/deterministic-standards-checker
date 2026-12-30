# python-kind: library
"""The tokens and comments the lexer gives, and the fixed words of Java.

A token keeps the translated text, so that the parser compares names
and operators as the language does, and two raw offsets, so that a
position and the original bytes are always found again (Java decision
013). Nothing here reads Unicode data.
"""

__all__ = [
    "COMMENT_KINDS",
    "KEYWORDS",
    "OPERATORS",
    "SEPARATORS",
    "TOKEN_KINDS",
    "Comment",
    "Lexed",
    "Token",
]

from dataclasses import dataclass

TOKEN_KINDS = (
    "ident",
    "keyword",
    "int",
    "float",
    "char",
    "string",
    "textblock",
    "op",
    "sep",
)
COMMENT_KINDS = ("line", "block", "javadoc")

# The reserved words, "_", and the three literal words (JLS 3.8 to
# 3.10). The contextual words (var, record, sealed, permits, yield and
# the like) are ordinary identifiers here: the parser decides.
KEYWORDS = frozenset(
    (
        "abstract",
        "assert",
        "boolean",
        "break",
        "byte",
        "case",
        "catch",
        "char",
        "class",
        "const",
        "continue",
        "default",
        "do",
        "double",
        "else",
        "enum",
        "extends",
        "final",
        "finally",
        "float",
        "for",
        "goto",
        "if",
        "implements",
        "import",
        "instanceof",
        "int",
        "interface",
        "long",
        "native",
        "new",
        "package",
        "private",
        "protected",
        "public",
        "return",
        "short",
        "static",
        "strictfp",
        "super",
        "switch",
        "synchronized",
        "this",
        "throw",
        "throws",
        "transient",
        "try",
        "void",
        "volatile",
        "while",
        "_",
        "true",
        "false",
        "null",
    )
)

# JLS 3.11 and 3.12, longest first. ">" is not here: the lexer handles
# every operator that starts with it.
SEPARATORS = ("...", "::", "(", ")", "{", "}", "[", "]", ";", ",", ".", "@")
OPERATORS = (
    "<<=",
    "->",
    "<<",
    "<=",
    "==",
    "!=",
    "&&",
    "||",
    "++",
    "--",
    "+=",
    "-=",
    "*=",
    "/=",
    "&=",
    "|=",
    "^=",
    "%=",
    "=",
    "<",
    "!",
    "~",
    "?",
    ":",
    "+",
    "-",
    "*",
    "/",
    "&",
    "|",
    "^",
    "%",
)


@dataclass(frozen=True)
class Token:
    """One token.

    Attributes:
        kind: One of TOKEN_KINDS.
        text: The token after the translation of Unicode escapes.
        start: The raw offset of its first character.
        end: The raw offset after its last character.
        adjacent: For a single ">" only: True when the next token starts
            at once, with no white space or comment between. The parser
            reads ">>" and ">>>" from adjacent ">" tokens.
    """

    kind: str
    text: str
    start: int
    end: int
    adjacent: bool = False


@dataclass(frozen=True)
class Comment:
    """One comment, kept in a list apart from the tokens.

    Attributes:
        kind: "line" (also "///"), "block", or "javadoc" (a "/**"
            comment that is not "/**/").
        text: The raw text of the comment, with its markers.
        start: The raw offset of the first character.
        end: The raw offset after the last character.
    """

    kind: str
    text: str
    start: int
    end: int


@dataclass(frozen=True)
class Lexed:
    """The result of the lexer, in which an error is a state.

    Attributes:
        tokens: The tokens read, in order; those before an error.
        comments: The comments read, in order.
        error: A key of `errors.KINDS`: "escape", "control", "lexical"
            or "literal"; or None.
        error_at: The raw offset of the error, or None.
    """

    tokens: tuple[Token, ...]
    comments: tuple[Comment, ...]
    error: str | None
    error_at: int | None
