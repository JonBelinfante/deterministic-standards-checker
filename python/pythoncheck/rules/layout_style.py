# python-kind: library
"""The layout rules (LAY) about how a statement is written.

They judge one statement for each line, backslash continuation, quotes,
the tuple of one element and parentheses that do nothing.
"""

__all__ = [
    "NoBackslashContinuation",
    "NoRedundantParentheses",
    "OneStatementPerLine",
    "QuoteStyle",
    "RULES",
    "SingleElementTuple",
]

import ast
from collections.abc import Iterator
import itertools

from pythoncheck.rules import base
from pythoncheck.sources import Source

ENCODING = "utf-8"

COMPOUND = frozenset(
    {"if", "elif", "else", "for", "while", "with", "try", "except",
     "finally", "def", "class", "async"}
)
SKIPPED = frozenset({"NL", "COMMENT", "INDENT", "DEDENT", "ENDMARKER"})
OPENING = frozenset("([{")
CLOSING = frozenset(")]}")


def logical_lines(found: tuple[object, ...]) -> list[list[object]]:
    """Group the tokens by statement, leaving out the layout.

    Args:
        found: The tokens of the file.

    Returns:
        One list of tokens for each statement.
    """
    lines: list[list[object]] = [[]]
    for token in found:
        if token.kind == "NEWLINE":
            lines.append([])
        elif token.kind not in SKIPPED:
            lines[-1].append(token)
    return [line for line in lines if line]


def bracket_step(token: object) -> int:
    """Say how a token changes the bracket depth.

    Args:
        token: The token.

    Returns:
        1 for an opening bracket, -1 for a closing one, else 0.
    """
    if token.kind != "OP":
        return 0
    return (token.text in OPENING) - (token.text in CLOSING)


def top_level(line: list[object]) -> Iterator[tuple[int, object]]:
    """Visit the operators of a statement outside any bracket.

    Args:
        line: The line.

    Yields:
        Each token that is outside every bracket, with its index.
    """
    depth = 0
    for index, token in enumerate(line):
        depth += bracket_step(token)
        if depth == 0 and token.kind == "OP":
            yield index, token


def body_findings(line: list[object]) -> list[base.Finding]:
    """Find a body on the line of its header.

    Args:
        line: The line.

    Returns:
        A body on the line of its header.
    """
    if line[0].kind != "NAME" or line[0].text not in COMPOUND:
        return []
    colons = [i for i, token in top_level(line) if token.text == ":"]
    after = colons[0] + 1 if colons else len(line)
    if after < len(line) and line[after].text != ";":
        return [base.at_token(
            line[after], "a body on the line of its header")]
    return []


def statement_findings(line: list[object]) -> list[base.Finding]:
    """Find the semicolons and the body on the line of a header.

    Args:
        line: The line.

    Returns:
        The semicolons and the body on the line of a header.
    """
    found = [
        base.at_token(token, "a semicolon")
        for _, token in top_level(line)
        if token.text == ";"
    ]
    found += body_findings(line)
    found.sort(key=lambda item: (item.line, item.column))
    return found


class OneStatementPerLine(base.TokenRule):
    """LAY-009: one statement for each line."""

    rule_id = "PYT-LAY-009"

    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report each semicolon, and each body on its header's line.

        Args:
            found: The tokens of the file.
            source: The file being judged.

        Returns:
            Each semicolon, and each body on its header's line.
        """
        return base.Outcome(True, tuple(itertools.chain.from_iterable(
            statement_findings(line) for line in logical_lines(found)
        )))


def lines_inside_strings(found: tuple[object, ...]) -> set[object]:
    """Give the lines that end inside a string literal.

    Args:
        found: The tokens of the file.

    Returns:
        The lines that end inside a string literal.
    """
    inside: set[object] = set()
    for token in found:
        if token.kind == "STRING" and token.end[0] > token.start[0]:
            inside.update(range(token.start[0], token.end[0]))
    return inside


class NoBackslashContinuation(base.TokenRule):
    """LAY-010: no backslash line continuation."""

    rule_id = "PYT-LAY-010"

    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report each code line that ends with a backslash.

        A backslash at the end of a comment, or of a line inside a
        string, does not continue the code.

        Args:
            found: The tokens of the file.
            source: The file being judged.

        Returns:
            Each code line that ends with a backslash.
        """
        skipped = lines_inside_strings(found)
        skipped.update(
            item.start[0] for item in found if item.kind == "COMMENT"
        )
        return base.Outcome(True, tuple(
            base.Finding(number, len(line), "a backslash continues the line")
            for number, line in enumerate(source.lines, 1)
            if line.endswith("\\") and number not in skipped
        ))


def literal_texts(found: tuple[object, ...], source: Source) -> list[
    tuple[object, ...]
]:
    """List each string literal as its start and its text in the source.

    An f-string is one literal, from its first quote to its last.

    Args:
        found: The tokens of the file.
        source: The file being judged.

    Returns:
        Each string literal as its start and its text in the source.
    """
    result = []
    opened: list[object] = []
    for token in found:
        if token.kind == "STRING" and not opened:
            result.append((token.start, token.text))
        elif token.kind == "FSTRING_START":
            opened.append(token)
        elif token.kind == "FSTRING_END":
            first = opened.pop()
            if not opened:
                result.append((first.start, cut(source, first, token)))
    return result


def cut(source: Source, first: object, last: object) -> str:
    """Give the text of the source between two tokens.

    Args:
        source: The file being judged.
        first: The first one.
        last: The last.

    Returns:
        The text of the source between two tokens.
    """
    lines = list(source.lines[first.start[0] - 1:last.end[0]])
    lines[-1] = lines[-1][:last.end[1]]
    lines[0] = lines[0][first.start[1]:]
    return "\n".join(lines)


def quote_fault(text: str) -> str:
    """Say what is wrong with the quotes of a literal.

    Args:
        text: The text.

    Returns:
        What is wrong with the quotes, or an empty string.
    """
    body = text.lstrip("bBrRuUfFtT")
    if body.startswith('"'):
        return ""
    if body.startswith("'''"):
        return "a string with triple single quotes"
    content = body[1:-1]
    if '"' in content and "'" not in content:
        return ""
    return "a string with single quotes"


class QuoteStyle(base.TokenRule):
    """LAY-011: strings use double quotes."""

    rule_id = "PYT-LAY-011"

    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report each string with single quotes.

        A string that holds a double quote and no single quote may use
        single quotes.

        Args:
            found: The tokens of the file.
            source: The file being judged.

        Returns:
            Each string with single quotes.
        """
        findings = []
        for start, text in literal_texts(found, source):
            fault = quote_fault(text)
            if fault:
                findings.append(base.Finding(start[0], start[1] + 1, fault))
        return base.Outcome(True, tuple(findings))


def starts_with_bracket(source: Source, node: ast.AST) -> bool:
    """Say whether a bracket opens where a node starts.

    Args:
        source: The file being judged.
        node: The syntax node.

    Returns:
        True when the source haves an opening bracket where a node
        starts.
    """
    line = source.lines[node.lineno - 1].encode(ENCODING)
    return line[node.col_offset:node.col_offset + 1] == b"("


class SingleElementTuple(base.NodeRule):
    """LAY-012: a tuple of one element is written `(x,)`."""

    rule_id = "PYT-LAY-012"
    node_types = (ast.Tuple,)

    def check_node(
        self, node: ast.Tuple, parents: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report a tuple of one element that has no parentheses.

        Args:
            node: The syntax node.
            parents: The parents.
            source: The file being judged.

        Returns:
            A tuple of one element that has no parentheses.
        """
        if len(node.elts) != 1 or starts_with_bracket(source, node):
            return base.Outcome(True)
        return base.Outcome(True, (base.at_node(
            source, node, "a tuple of one element has no parentheses"),))


ELIF = b"elif"
KEYWORDS = {ast.Return: "return", ast.While: "while", ast.UnaryOp: "not"}
NEEDED = (ast.Yield, ast.YieldFrom)


def keyword_of(node: ast.AST, source: Source) -> str:
    """Name the keyword that a statement or operator starts with.

    Args:
        node: The syntax node.
        source: The file being judged.

    Returns:
        The keyword that a statement or operator starts with.
    """
    if isinstance(node, ast.If):
        line = source.lines[node.lineno - 1].encode(ENCODING)
        end = node.col_offset + len(ELIF)
        elif_ = line[node.col_offset:end] == ELIF
        return "elif" if elif_ else "if"
    return KEYWORDS[type(node)]


def judged_part(node: ast.AST) -> ast.AST | None:
    """Give the part of a node that its keyword takes.

    That is a value, a test or an operand. A `not` is judged only when
    its operand is a name, an attribute, a call, an item or a constant.

    Args:
        node: The syntax node.

    Returns:
        The part of a node that its keyword takes.
    """
    if isinstance(node, ast.Return):
        return node.value
    if isinstance(node, ast.UnaryOp):
        atomic = (ast.Name, ast.Attribute, ast.Call, ast.Subscript,
                  ast.Constant)
        ok = isinstance(node.op, ast.Not) and isinstance(node.operand, atomic)
        return node.operand if ok else None
    return node.test


def is_judged(node: ast.AST, part: ast.AST | None) -> bool:
    """Say whether there is a part to judge.

    Args:
        node: The syntax node.
        part: The part.

    Returns:
        True when there is a part to judge, and can it go without
        brackets.
    """
    if part is None or isinstance(part, NEEDED):
        return False
    return not (isinstance(node, ast.Return)
                and isinstance(part, ast.NamedExpr))


def wrapped(node: ast.AST, source: Source) -> bool:
    """Say whether brackets.

    Args:
        node: The syntax node.
        source: The file being judged.

    Returns:
        True when brackets that mean nothing wrap the part a keyword
        takes.
    """
    part = judged_part(node)
    if not is_judged(node, part):
        return False
    if part.lineno != node.lineno or part.end_lineno != node.lineno:
        return False
    start = node.col_offset + len(keyword_of(node, source))
    line = source.lines[node.lineno - 1].encode(ENCODING)
    between = line[start:part.col_offset].strip()
    after = line[part.end_col_offset:].lstrip()
    return bool(between) and set(between) == {ord("(")} and after[:1] == b")"


class NoRedundantParentheses(base.NodeRule):
    """LAY-013: no brackets that mean nothing in `return`, `if`."""

    rule_id = "PYT-LAY-013"
    node_types = (ast.Return, ast.If, ast.While, ast.UnaryOp)

    def check_node(
        self, node: ast.AST, parents: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report a keyword whose test or value is in brackets.

        Args:
            node: The syntax node.
            parents: The parents.
            source: The file being judged.

        Returns:
            A keyword whose test or value is in brackets.
        """
        if not wrapped(node, source):
            return base.Outcome(True)
        return base.Outcome(True, (base.at_node(
            source, node, "brackets that mean nothing"),))


RULES = (
    OneStatementPerLine,
    NoBackslashContinuation,
    QuoteStyle,
    SingleElementTuple,
    NoRedundantParentheses,
)
