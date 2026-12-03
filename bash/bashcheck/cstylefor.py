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
    "CASE_PATTERN",
    "DETAILS",
    "FUNCTION_HEAD",
    "OPERATORS",
    "OPERATOR_PREFIXES",
    "SINGLE",
    "Token",
    "UNARY_AFTER",
    "canonical_header",
    "first_difference",
    "header_faults",
    "inner_rule",
    "tokenise",
    "wanted_gap",
]

import re
from typing import NamedTuple

from bashcheck.sources import SourceFile

_SPACE = " "
_SEMICOLON = ";"
_OPEN = "("
_CLOSE = ")"
_COMMA = ","
_OP = "op"
_UNARY = "unary"
_PREFIX = "prefix"
_POSTFIX = "postfix"
_WSP_003 = "WSP-003"
_WSP_005 = "WSP-005"
_WSP_006 = "WSP-006"
_FMT_008 = "FMT-008"
_ARRAY = "=("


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
OPERATOR_PREFIXES = (
    "<<<",
    "<<-",
    "<<",
    ">>",
    "&&",
    "||",
    "|&",
    "|",
    ">",
    "<",
    "&",
)
FUNCTION_HEAD = re.compile(r"^[A-Za-z_][A-Za-z0-9_:.-]*\(\) \{")
CASE_PATTERN = re.compile(r"^[^\s()]+(?: *\| *[^\s()]+)* *\)")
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


def first_difference(first: str, second: str) -> int:
    """Find where two texts first differ.

    Args:
        first: One text.
        second: The other text.

    Returns:
        The index, or the length of the shorter text.
    """
    length = min(len(first), len(second))
    return next(
        (index for index in range(length) if first[index] != second[index]),
        length,
    )


class _Gap:
    """A line whose spacing differs from its printed form.

    Attributes:
        orig: The line as written.
        printed: The line as printed.
        at: The index of the first difference.
        left: The printed text before it.
        right: The printed text after it.
        orig_rest: The written text from it.
    """

    def __init__(self, orig: str, printed: str) -> None:
        self.orig, self.printed = orig, printed
        self.at = first_difference(orig, printed)
        self.left = printed[: min(self.at, len(printed))].rstrip(_SPACE)
        self.right = printed[min(self.at, len(printed)) :].lstrip(_SPACE)
        self.orig_rest = orig[min(self.at, len(orig)) :]


def _line_continuation(gap: _Gap) -> bool:
    """Say whether the gap is before a continuation backslash.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.orig_rest.lstrip(_SPACE) == "\\" and gap.right == "\\"


def _before_comment(gap: _Gap) -> bool:
    """Say whether the gap is before a comment.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.right.startswith("#") and gap.left != ""


def _inside_array_literal(gap: _Gap) -> bool:
    """Say whether the gap is inside an array literal.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return _ARRAY in gap.printed and gap.at >= gap.printed.index(_ARRAY) + 1


def _inside_brackets(gap: _Gap) -> bool:
    """Say whether the gap is just inside `[[` or `((`.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.left.endswith(("[[", "((")) or gap.right.startswith(
        ("]]", "))")
    )


def _inside_substitution(gap: _Gap) -> bool:
    """Say whether the gap is just inside `$(`.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.left.endswith("$(") or (
        gap.right.startswith(_CLOSE)
        and gap.left.count("$(") > gap.left.count(_CLOSE)
    )


def _in_case_pattern(gap: _Gap) -> bool:
    """Say whether the gap is in a `case` pattern.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    case = CASE_PATTERN.match(gap.printed)
    return bool(case) and gap.at <= len(case.group(0))


def _around_assignment(gap: _Gap) -> bool:
    """Say whether the gap is after an assignment sign.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.left.endswith(("=", "+=")) and not gap.right.startswith("=")


def _around_operator(gap: _Gap) -> bool:
    """Say whether the gap is next to a shell operator.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it is.
    """
    return gap.left.endswith(OPERATOR_PREFIXES) or gap.right.startswith(
        OPERATOR_PREFIXES
    )


def _extra_space(gap: _Gap) -> bool:
    """Say whether the written line has a space too many.

    Args:
        gap: The difference between the two lines.

    Returns:
        True if it has.
    """
    return (
        "  " in gap.orig_rest
        and gap.at < len(gap.orig)
        and gap.orig[gap.at] == _SPACE
        and (gap.at >= len(gap.printed) or gap.printed[gap.at] != _SPACE)
    )


# The first test that holds names the rule, in this order (the first
# fault in a header is the only one reported).
_RULE_TESTS = (
    ("WSP-007", _line_continuation),
    ("WSP-004", _before_comment),
    ("FMT-007", _inside_array_literal),
    (_WSP_005, lambda gap: bool(FUNCTION_HEAD.match(gap.printed))),
    (_WSP_005, _inside_brackets),
    (_WSP_005, _inside_substitution),
    (_FMT_008, lambda gap: gap.right.startswith(_SEMICOLON)),
    (_FMT_008, _in_case_pattern),
    (_WSP_006, _around_assignment),
    (_WSP_006, _around_operator),
    (_WSP_003, _extra_space),
    (_FMT_008, lambda gap: len(gap.orig) < len(gap.printed)),
)


def inner_rule(orig: str, printed: str) -> tuple[str, int]:
    """Name the rule for a line whose spacing differs.

    Args:
        orig: The line as written.
        printed: The line as printed.

    Returns:
        (rule, 0-based index of the first difference).
    """
    gap = _Gap(orig, printed)
    for rule, applies in _RULE_TESTS:
        if applies(gap):
            return rule, gap.at
    return _WSP_003, gap.at


DETAILS = {
    _WSP_003: "use a single space between words; do not pad or align",
    _WSP_005: "wrong spacing inside brackets",
    _WSP_006: "one space either side of this operator",
    _FMT_008: "put one space after `;` and either side of an operator",
    "WSP-004": "an inline comment has one space before `#`",
    "FMT-007": "wrong spacing in an array",
    "WSP-007": "a continuation backslash needs exactly one space before it",
}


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
