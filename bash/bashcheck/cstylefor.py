"""Spacing inside the header of a C-style `for ((init; cond; step))` loop.

The standard says only that the spaces just inside `((` and `))` follow WSP-005. This module also wants
`for ((i = 0; i < 3; i++))`: one space either side of an operator and after `;` and `,`, none before them, none inside
brackets. It works out the first place a header differs from that form and which rule names it. The canonical form comes
from `wanted_gap` and was checked against `shfmt`.

The first fault in a header is the only one reported, as for the other spacing rules.
"""
from __future__ import annotations

import re
from typing import Optional

from .sources import SourceFile

OPERATORS = ["<<=", ">>=", "**", "<<", ">>", "<=", ">=", "==", "!=", "&&", "||", "++", "--", "+=", "-=", "*=", "/=", "%=",
             "&=", "|=", "^="]
SINGLE = set("+-*/%<>=!~&|^?:,;()")
OPERATOR_PREFIXES = ("<<<", "<<-", "<<", ">>", "&&", "||", "|&", "|", ">", "<", "&")
FUNCTION_HEAD = re.compile(r"^[A-Za-z_][A-Za-z0-9_:.-]*\(\) \{")
CASE_PATTERN = re.compile(r"^[^\s()]+(?: *\| *[^\s()]+)* *\)")
UNARY_AFTER = {None, "op", "(", ";", ",", "?", ":"}

Token = tuple[str, str, int, int]  # kind, text, start, end (offsets inside the header)


def tokenise(header: str) -> list[Token]:
    """operand | op | ( | ) | ; | , | unary | postfix, from a header in which expansions are already masked as `X`."""
    tokens: list[Token] = []
    i = 0
    while i < len(header):
        c = header[i]
        if c in " \t":
            i += 1
            continue
        if c.isalnum() or c in "_X$#@":
            j = i
            while j < len(header) and (header[j].isalnum() or header[j] in "_X$#@"):
                j += 1
            tokens.append(("operand", header[i:j], i, j))
            i = j
            continue
        text = next((o for o in OPERATORS if header.startswith(o, i)), c)
        previous = tokens[-1][0] if tokens else None
        previous_text = tokens[-1][1] if tokens else None
        start_like = previous in (None, "op", "unary", "prefix") or previous_text in ("(", ";", ",", "?", ":")
        if text in ("++", "--"):
            kind = "prefix" if start_like else "postfix"
        elif text in ("+", "-", "!", "~") and start_like:
            kind = "unary"
        elif text in ("(", ")", ";", ","):
            kind = text
        else:
            kind = "op"
        tokens.append((kind, text, i, i + len(text)))
        i += len(text)
    return tokens


def wanted_gap(left: Optional[Token], right: Optional[Token]) -> str:
    """The whitespace the canonical form puts between two tokens (None is the edge of the header)."""
    if left is None:
        return " " if right is not None and right[0] == ";" else ""
    if right is None:
        return " " if left[0] == ";" else ""
    if left[0] == ";" and right[0] == ";":
        return " "  # an empty part is written `(( ; ; ))`
    if left[0] in ("(", "unary", "prefix") or right[0] in (")", ";", ",", "postfix"):
        return ""
    return " "


def first_difference(a: str, b: str) -> int:
    n = min(len(a), len(b))
    return next((i for i in range(n) if a[i] != b[i]), n)


class _Gap:
    """A line whose spacing differs from its printed form: both texts, and the text either side of the first difference."""

    def __init__(self, orig: str, printed: str) -> None:
        self.orig, self.printed = orig, printed
        self.at = first_difference(orig, printed)
        self.left = printed[:min(self.at, len(printed))].rstrip(" ")
        self.right = printed[min(self.at, len(printed)):].lstrip(" ")
        self.orig_rest = orig[min(self.at, len(orig)):]


def _line_continuation(g: _Gap) -> bool:
    return g.orig_rest.lstrip(" ") == "\\" and g.right == "\\"


def _before_comment(g: _Gap) -> bool:
    return g.right.startswith("#") and g.left != ""


def _inside_array_literal(g: _Gap) -> bool:
    return "=(" in g.printed and g.at >= g.printed.index("=(") + 1


def _inside_brackets(g: _Gap) -> bool:
    return g.left.endswith(("[[", "((")) or g.right.startswith(("]]", "))"))


def _inside_substitution(g: _Gap) -> bool:
    return g.left.endswith("$(") or (g.right.startswith(")") and g.left.count("$(") > g.left.count(")"))


def _in_case_pattern(g: _Gap) -> bool:
    case = CASE_PATTERN.match(g.printed)
    return bool(case) and g.at <= len(case.group(0))


def _around_assignment(g: _Gap) -> bool:
    return g.left.endswith(("=", "+=")) and not g.right.startswith("=")


def _around_operator(g: _Gap) -> bool:
    return g.left.endswith(OPERATOR_PREFIXES) or g.right.startswith(OPERATOR_PREFIXES)


def _extra_space(g: _Gap) -> bool:
    return ("  " in g.orig_rest and g.at < len(g.orig) and g.orig[g.at] == " "
            and (g.at >= len(g.printed) or g.printed[g.at] != " "))


# The first test that holds names the rule, in this order (the first fault in a header is the only one reported).
_RULE_TESTS = (
    ("WSP-007", _line_continuation),
    ("WSP-004", _before_comment),
    ("FMT-007", _inside_array_literal),
    ("WSP-005", lambda g: bool(FUNCTION_HEAD.match(g.printed))),
    ("WSP-005", _inside_brackets),
    ("WSP-005", _inside_substitution),
    ("FMT-008", lambda g: g.right.startswith(";")),
    ("FMT-008", _in_case_pattern),
    ("WSP-006", _around_assignment),
    ("WSP-006", _around_operator),
    ("WSP-003", _extra_space),
    ("FMT-008", lambda g: len(g.orig) < len(g.printed)),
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
        out.append(header[left[2]:left[3]])
        out.append(wanted_gap(left, right))
    return "".join(out)


def header_faults(source: SourceFile) -> list[tuple[str, int, str]]:
    """(rule short ID, offset in the text, detail) for the first fault in each C-style for header on one line."""
    found = []
    for node in source.outline.walk():
        # Each test is kept in its own variable: a compound condition made of `or` and `and` can compile so that the
        # `continue` below leaves no line event of its own, and the line measure cannot see it run.
        skip = node.kind != "for" or not node.arith or not node.arith_parts or "\n" in node.arith
        if skip:
            continue
        misplaced_do = node.do_pos is not None and node.do_pos[0] != node.line
        if misplaced_do:
            continue  # a misplaced `do` is reported by LAY-003 and nothing else on such a header
        start = node.arith_parts[0].file_start
        header = list(node.arith)
        for part in node.arith_parts:
            if part.kind != "lit":
                for k in range(part.file_start - start, min(part.file_end - start, len(header))):
                    header[k] = "X"
        tokens = tokenise("".join(header))
        if not tokens:
            continue
        line, column = source.position(start)
        text = source.lines[line - 1]
        first = column - 1 if text.isascii() else len(source.lines[line - 1].encode("utf-8")[: column - 1].decode("utf-8", errors="ignore"))
        interior = node.arith
        printed = text[:first] + canonical_header(interior, tokens) + text[first + len(interior):]
        if printed == text:
            continue
        rule, index = inner_rule(text, printed)
        found.append((rule, source.line_starts[line - 1] + index, DETAILS[rule]))
    return found
