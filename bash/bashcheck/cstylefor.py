# python-kind: library
"""Spacing inside the header of a C-style `for` loop.

The header is `((init; cond; step))`. The standard says only that the
spaces just inside `((` and `))` follow WSP-005. This module also wants
`for ((i = 0; i < 3; i++))`: one space either side of an operator and
after `;` and `,`, none before them, none inside brackets. It works out
the first place a header differs from that form and which rule names it.
The canonical form comes from `wanted_gap` and was checked against
`shfmt`.

The first fault in a header is the only one reported, as for the other
spacing rules.
"""
from __future__ import annotations

__all__ = [
    "OPERATORS",
    "SINGLE",
    "Token",
    "UNARY_AFTER",
    "canonical_header",
    "header_faults",
    "tokenise",
    "wanted_gap",
]

from typing import NamedTuple

from bashcheck.sources import SourceFile
from bashcheck.spacing import DETAILS, inner_rule

_SPACE = " "
_SEMICOLON = ";"
_OPEN = "("
_CLOSE = ")"
_COMMA = ","
_OP = "op"
_UNARY = "unary"
_PREFIX = "prefix"
_POSTFIX = "postfix"


OPERATORS = [
    "<<=",
    ">>=",
    "**",
    "<<",
    ">>",
    "<=",
    ">=",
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
    "%=",
    "&=",
    "|=",
    "^=",
]
SINGLE = set("+-*/%<>=!~&|^?:,;()")
UNARY_AFTER = {None, _OP, _OPEN, _SEMICOLON, _COMMA, "?", ":"}


class Token(NamedTuple):
    """One token of a `for` header.

    Attributes:
        kind: operand, op, (, ), ;, `,`, unary, prefix or postfix.
        text: The text of the token.
        start: Where it starts inside the header.
        end: Where it ends.
    """

    kind: str
    text: str
    start: int
    end: int


def tokenise(header: str) -> list[Token]:
    """Split a header into tokens.

    Args:
        header: The header, in which expansions are already masked as
            `X`.

    Returns:
        The tokens.
    """
    tokens: list[Token] = []
    index = 0
    while index < len(header):
        char = header[index]
        if char in " \t":
            index += 1
            continue
        if _is_operand_char(char):
            stop = _operand_end(header, index)
            tokens.append(Token("operand", header[index:stop], index, stop))
            index = stop
            continue
        text = next(
            (
                operator
                for operator in OPERATORS
                if header.startswith(operator, index)
            ),
            char,
        )
        kind = _operator_kind(text, start_like=_starts_expression(tokens))
        tokens.append(Token(kind, text, index, index + len(text)))
        index += len(text)
    return tokens


def _is_operand_char(char: str) -> bool:
    """Say whether a character belongs to an operand.

    Args:
        char: The character.

    Returns:
        True if it does.
    """
    return char.isalnum() or char in "_X$#@"


def _operand_end(header: str, start: int) -> int:
    """Find where an operand ends.

    Args:
        header: The header, with expansions masked as `X`.
        start: Where to start.

    Returns:
        The offset after it.
    """
    stop = start
    while stop < len(header) and _is_operand_char(header[stop]):
        stop += 1
    return stop


def _starts_expression(tokens: list[Token]) -> bool:
    """Say whether the next token begins an expression.

    It does if it is the first, or follows an operator, an opening `(`,
    `;`, `,`, `?` or `:`.

    Args:
        tokens: The tokens so far.

    Returns:
        True if it does.
    """
    if not tokens:
        return True
    return tokens[-1][0] in (_OP, _UNARY, _PREFIX) or tokens[-1][1] in (
        _OPEN,
        _SEMICOLON,
        _COMMA,
        "?",
        ":",
    )


def _operator_kind(text: str, *, start_like: bool) -> str:
    """Say what kind of token an operator is.

    Args:
        text: The text of the operator.
        start_like: Whether it begins an expression.

    Returns:
        `prefix` or `postfix` for `++` and `--`, `unary` for a sign at
        the start of an expression, the text itself for `(`, `)`, `;`
        and `,`, and `op` for anything else.
    """
    if text in ("++", "--"):
        return _PREFIX if start_like else _POSTFIX
    if text in ("+", "-", "!", "~") and start_like:
        return _UNARY
    return text if text in (_OPEN, _CLOSE, _SEMICOLON, _COMMA) else _OP


def wanted_gap(left: Token | None, right: Token | None) -> str:
    """Give the whitespace that belongs between two tokens.

    Args:
        left: The token before, or None at the edge.
        right: The token after, or None at the edge.

    Returns:
        The whitespace of the canonical form.
    """
    if left is None or right is None:
        return _edge_gap(left, right)
    if left[0] == _SEMICOLON and right[0] == _SEMICOLON:
        return _SPACE  # an empty part is written `(( ; ; ))`
    if left[0] in (_OPEN, _UNARY, _PREFIX) or right[0] in (
        _CLOSE,
        _SEMICOLON,
        _COMMA,
        _POSTFIX,
    ):
        return ""
    return _SPACE


def _edge_gap(left: Token | None, right: Token | None) -> str:
    """Give the gap at an edge of the header.

    There is none, except a space next to a `;` that opens or closes it.

    Args:
        left: The token before, or None at the edge.
        right: The token after, or None at the edge.

    Returns:
        The gap.
    """
    if left is None:
        return _SPACE if right is not None and right[0] == _SEMICOLON else ""
    return _SPACE if left[0] == _SEMICOLON else ""


def canonical_header(header: str, tokens: list[Token]) -> str:
    """Write a header as the printer writes it.

    Args:
        header: The text inside the header.
        tokens: Its tokens.

    Returns:
        The tokens with the wanted gap between them.
    """
    out = [wanted_gap(None, tokens[0])]
    for index, left in enumerate(tokens):
        right = tokens[index + 1] if index + 1 < len(tokens) else None
        out.append(header[left.start : left.end])
        out.append(wanted_gap(left, right))
    return "".join(out)


def header_faults(source: SourceFile) -> list[tuple[str, int, str]]:
    """Find the faults of the C-style `for` headers.

    Args:
        source: The file being judged.

    Returns:
        (rule short ID, offset in the text, detail) for the first fault
        in each such header on one line.
    """
    found = []
    for node in source.outline.walk():
        fault = _header_fault(source, node)
        if fault is not None:
            found.append(fault)
    return found


def _is_judged_header(node) -> bool:
    """Say whether a `for` header is one that is judged.

    It is a C-style header on one line, with its `do` on the same line
    (a misplaced `do` is reported by LAY-003 and nothing else on such a
    header).

    Args:
        node: The statement.

    Returns:
        True if it is.
    """
    one_line = (
        node.kind == "for"
        and bool(node.arith)
        and bool(node.arith_parts)
        and "\n" not in node.arith
    )
    return one_line and not (
        node.do_pos is not None and node.do_pos[0] != node.line
    )


def _masked_header(node, start: int) -> str:
    """Give the header with every expansion replaced by `X`.

    Args:
        node: The statement.
        start: The offset in the file where the header starts.

    Returns:
        The text.
    """
    header = list(node.arith)
    for part in node.arith_parts:
        if part.kind != "lit":
            for position in range(
                part.file_start - start,
                min(part.file_end - start, len(header)),
            ):
                header[position] = "X"
    return "".join(header)


def _header_fault(source: SourceFile, node) -> tuple[str, int, str] | None:
    """Find the first fault in one `for` header.

    Args:
        source: The file being judged.
        node: The statement.

    Returns:
        (rule short ID, offset, detail), or None.
    """
    if not _is_judged_header(node):
        return None
    start = node.arith_parts[0].file_start
    tokens = tokenise(_masked_header(node, start))
    if not tokens:
        return None
    line, column = source.position(start)
    text = source.lines[line - 1]
    first = (
        column - 1
        if text.isascii()
        else len(
            text.encode("utf-8")[: column - 1].decode("utf-8", errors="ignore")
        )
    )
    interior = node.arith
    printed = (
        text[:first]
        + canonical_header(interior, tokens)
        + text[first + len(interior) :]
    )
    if printed == text:
        return None
    rule, index = inner_rule(text, printed)
    return rule, source.line_starts[line - 1] + index, DETAILS[rule]
