# python-kind: library
"""Spacing inside the header of a C-style `for ((init; cond; step))` loop.

The standard says only that the spaces just inside `((` and `))` follow
WSP-005. This module also wants `for ((i = 0; i < 3; i++))`: one space
either side of an operator and after `;` and `,`, none before them, none
inside brackets. It works out the first place a header differs from that
form and which rule names it. The canonical form comes from `wanted_gap`
and was checked against `shfmt`.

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

from bashcheck.sources import SourceFile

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
UNARY_AFTER = {None, "op", "(", ";", ",", "?", ":"}

Token = tuple[
    str, str, int, int
]  # kind, text, start, end (offsets inside the header)


def tokenise(header: str) -> list[Token]:
    """operand | op | ( | ) | ; | , | unary | postfix, from a header in which expansions are already masked as `X`."""
    tokens: list[Token] = []
    index = 0
    while index < len(header):
        char = header[index]
        if char in " \t":
            index += 1
            continue
        if _is_operand_char(char):
            stop = _operand_end(header, index)
            tokens.append(("operand", header[index:stop], index, stop))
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
        tokens.append(
            (
                _operator_kind(text, _starts_expression(tokens)),
                text,
                index,
                index + len(text),
            )
        )
        index += len(text)
    return tokens


def _is_operand_char(char: str) -> bool:
    return char.isalnum() or char in "_X$#@"


def _operand_end(header: str, start: int) -> int:
    stop = start
    while stop < len(header) and _is_operand_char(header[stop]):
        stop += 1
    return stop


def _starts_expression(tokens: list) -> bool:
    """Whether the next token begins an expression: it is the first, or
    follows an operator, an opening `(`, `;`, `,`, `?` or `:`."""
    if not tokens:
        return True
    return tokens[-1][0] in ("op", "unary", "prefix") or tokens[-1][1] in (
        "(",
        ";",
        ",",
        "?",
        ":",
    )


def _operator_kind(text: str, start_like: bool) -> str:
    """`prefix` or `postfix` for `++` and `--`, `unary` for a sign at the
    start of an expression, the text itself for `(`, `)`, `;` and `,`,
    and `op` for anything else."""
    if text in ("++", "--"):
        return "prefix" if start_like else "postfix"
    if text in ("+", "-", "!", "~") and start_like:
        return "unary"
    return text if text in ("(", ")", ";", ",") else "op"


def wanted_gap(left: Token | None, right: Token | None) -> str:
    """The whitespace the canonical form puts between two tokens (None is the edge of the header)."""
    if left is None or right is None:
        return _edge_gap(left, right)
    if left[0] == ";" and right[0] == ";":
        return " "  # an empty part is written `(( ; ; ))`
    if left[0] in ("(", "unary", "prefix") or right[0] in (
        ")",
        ";",
        ",",
        "postfix",
    ):
        return ""
    return " "


def _edge_gap(left: Token | None, right: Token | None) -> str:
    """The gap at an edge of the header: none, except a space next to a `;` that opens or closes it."""
    if left is None:
        return " " if right is not None and right[0] == ";" else ""
    return " " if left[0] == ";" else ""


def first_difference(first: str, second: str) -> int:
    length = min(len(first), len(second))
    return next(
        (index for index in range(length) if first[index] != second[index]),
        length,
    )


class _Gap:
    """A line whose spacing differs from its printed form: both texts, and the text either side of the first difference."""

    def __init__(self, orig: str, printed: str) -> None:
        self.orig, self.printed = orig, printed
        self.at = first_difference(orig, printed)
        self.left = printed[: min(self.at, len(printed))].rstrip(" ")
        self.right = printed[min(self.at, len(printed)) :].lstrip(" ")
        self.orig_rest = orig[min(self.at, len(orig)) :]


def _line_continuation(gap: _Gap) -> bool:
    return gap.orig_rest.lstrip(" ") == "\\" and gap.right == "\\"


def _before_comment(gap: _Gap) -> bool:
    return gap.right.startswith("#") and gap.left != ""


def _inside_array_literal(gap: _Gap) -> bool:
    return "=(" in gap.printed and gap.at >= gap.printed.index("=(") + 1


def _inside_brackets(gap: _Gap) -> bool:
    return gap.left.endswith(("[[", "((")) or gap.right.startswith(
        ("]]", "))")
    )


def _inside_substitution(gap: _Gap) -> bool:
    return gap.left.endswith("$(") or (
        gap.right.startswith(")")
        and gap.left.count("$(") > gap.left.count(")")
    )


def _in_case_pattern(gap: _Gap) -> bool:
    case = CASE_PATTERN.match(gap.printed)
    return bool(case) and gap.at <= len(case.group(0))


def _around_assignment(gap: _Gap) -> bool:
    return gap.left.endswith(("=", "+=")) and not gap.right.startswith("=")


def _around_operator(gap: _Gap) -> bool:
    return gap.left.endswith(OPERATOR_PREFIXES) or gap.right.startswith(
        OPERATOR_PREFIXES
    )


def _extra_space(gap: _Gap) -> bool:
    return (
        "  " in gap.orig_rest
        and gap.at < len(gap.orig)
        and gap.orig[gap.at] == " "
        and (gap.at >= len(gap.printed) or gap.printed[gap.at] != " ")
    )


# The first test that holds names the rule, in this order (the first
# fault in a header is the only one reported).
_RULE_TESTS = (
    ("WSP-007", _line_continuation),
    ("WSP-004", _before_comment),
    ("FMT-007", _inside_array_literal),
    ("WSP-005", lambda gap: bool(FUNCTION_HEAD.match(gap.printed))),
    ("WSP-005", _inside_brackets),
    ("WSP-005", _inside_substitution),
    ("FMT-008", lambda gap: gap.right.startswith(";")),
    ("FMT-008", _in_case_pattern),
    ("WSP-006", _around_assignment),
    ("WSP-006", _around_operator),
    ("WSP-003", _extra_space),
    ("FMT-008", lambda gap: len(gap.orig) < len(gap.printed)),
)


def inner_rule(orig: str, printed: str) -> tuple[str, int]:
    """(rule, 0-based index of the first difference) for a line whose spacing differs from the printed form."""
    gap = _Gap(orig, printed)
    for rule, applies in _RULE_TESTS:
        if applies(gap):
            return rule, gap.at
    return "WSP-003", gap.at


DETAILS = {
    "WSP-003": "use a single space between words; do not pad or align",
    "WSP-005": "wrong spacing inside brackets",
    "WSP-006": "one space either side of this operator",
    "FMT-008": "put one space after `;` and either side of an operator",
    "WSP-004": "an inline comment has one space before `#`",
    "FMT-007": "wrong spacing in an array",
    "WSP-007": "a continuation backslash needs exactly one space before it",
}


def canonical_header(header: str, tokens: list[Token]) -> str:
    """The header as the printer writes it: tokens with the wanted gap between them."""
    sequence = [None] + tokens + [None]
    out = [wanted_gap(None, tokens[0])]
    for left, right in zip(sequence[1:], sequence[2:]):
        out.append(header[left[2] : left[3]])
        out.append(wanted_gap(left, right))
    return "".join(out)


def header_faults(source: SourceFile) -> list[tuple[str, int, str]]:
    """(rule short ID, offset in the text, detail) for the first fault in each C-style for header on one line."""
    found = []
    for node in source.outline.walk():
        fault = _header_fault(source, node)
        if fault is not None:
            found.append(fault)
    return found


def _is_judged_header(node) -> bool:
    """A C-style `for` header on one line, with its `do` on the same line
    (a misplaced `do` is reported by LAY-003 and nothing else on such a
    header)."""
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
    """The header text with every expansion inside it replaced by `X`."""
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
    """(rule short ID, offset, detail) for the first fault in one `for` header, or None."""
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
