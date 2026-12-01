# python-kind: library
"""The comment rules (CMT).

They judge commented-out code, the form of a note that is left for
later, the encoding line and the spacing of a comment.
"""

__all__ = [
    "CommentSpacing",
    "NoCodingLine",
    "NoCommentedOutCode",
    "RULES",
    "TodoForm",
]

import ast
import warnings

from pythoncheck.rules import base
from pythoncheck.sources import Source

COMMENT = "COMMENT"

PARSE_FAULTS = (SyntaxError, ValueError, RecursionError, MemoryError)
CODE_STATEMENTS = (ast.Assign, ast.AugAssign)
HEADERS = (ast.FunctionDef, ast.ClassDef, ast.If, ast.For, ast.While)
MARKERS = ("TODO", "FIXME", "XXX")
CODING_WORD = "coding"


def parse_text(text: str) -> list[object]:
    """Parse a piece of text as statements, or give none.

    Warnings are discarded, and nothing is run.

    Args:
        text: The text.

    Returns:
        A piece of text as statements, or give none.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return ast.parse(text).body
        except PARSE_FAULTS:
            return []


def is_code(text: str) -> bool:
    """Say whether the text ofs a comment parse as code of the kinds.

    The kinds are an assignment, a call `name(...)`, and the header of a
    `def`, `class`, `if`, `for` or `while` that ends in a colon.

    Args:
        text: The text.

    Returns:
        True when the text ofs a comment parse as code of the kinds that
        count.
    """
    body = parse_text(text)
    if len(body) == 1 and is_statement_of_code(body[0]):
        return True
    if text.endswith(":"):
        header = parse_text(text + "\n    pass")
        return len(header) == 1 and isinstance(header[0], HEADERS)
    return False


def is_statement_of_code(statement: ast.AST) -> bool:
    """Say whether a statement is an assignment or a call of a name.

    Args:
        statement: The statement.

    Returns:
        True when a statement is an assignment or a call of a name.
    """
    if isinstance(statement, CODE_STATEMENTS):
        return True
    if isinstance(statement, ast.AnnAssign):
        return statement.value is not None
    if isinstance(statement, ast.Expr):
        call = statement.value
        return isinstance(call, ast.Call) and isinstance(
            call.func, (ast.Name, ast.Attribute)
        )
    return False


def comment_text(token: object) -> str:
    """Give the text of a comment without its hashes and spaces.

    Args:
        token: The token.

    Returns:
        The text of a comment without its hashes and spaces.
    """
    return token.text.lstrip("#").strip()


class NoCommentedOutCode(base.TokenRule):
    """CMT-001: no commented-out code."""

    rule_id = "PYT-CMT-001"

    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report each comment whose text is code.

        Args:
            found: The tokens of the file.
            source: The file being judged.

        Returns:
            Each comment whose text is code.
        """
        return base.Outcome(True, tuple(
            base.at_token(token, "a comment that is code")
            for token in found
            if token.kind == COMMENT and is_code(comment_text(token))
        ))


def ticket_form(text: str) -> bool:
    """Say whether the text is `NAME-123`.

    Args:
        text: The text.

    Returns:
        True when the text is `NAME-123`: capitals and digits, a hyphen,
        digits.
    """
    name, _, number = text.partition("-")
    return (
        bool(name)
        and name[0].isalpha()
        and all(
            char.isascii() and char.isalnum() and not char.islower()
            for char in name
        )
        and number.isascii()
        and number.isdigit()
    )


def leading_word(text: str) -> str:
    """Give the letters and digits that a text starts with.

    Args:
        text: The text.

    Returns:
        The letters and digits that a text starts with.
    """
    size = 0
    while size < len(text) and text[size].isalnum():
        size += 1
    return text[:size]


def todo_fault(text: str) -> str:
    """Say what is wrong with a note for later, or give nothing.

    Args:
        text: The text.

    Returns:
        What is wrong, or an empty string when nothing is.
    """
    word = leading_word(text)
    if word.upper() not in MARKERS:
        return ""
    if word not in MARKERS:
        return "the marker is not in capitals"
    return note_fault(text[len(word):])


def note_fault(rest: str) -> str:
    """Say what is wrong with a note after its marker.

    Args:
        rest: The text after the marker.

    Returns:
        What is wrong, or an empty string when nothing is.
    """
    ticket, closed, tail = rest[1:].partition(")")
    if not rest.startswith("(") or not closed or not ticket_form(ticket):
        return "the note does not name a ticket"
    if not tail.startswith(": ") or not tail[2:].strip():
        return "the note has no `: ` and text after the ticket"
    return ""


class TodoForm(base.TokenRule):
    """CMT-002: a note for later names a ticket and never a person."""

    rule_id = "PYT-CMT-002"

    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report a note that is not of the form `TODO(ABC-123): text`.

        The notes are the comments that start with TODO, FIXME or XXX.

        Args:
            found: The tokens of the file.
            source: The file being judged.

        Returns:
            A note that is not of the form `TODO(ABC-123): text`.
        """
        findings = []
        for token in found:
            fault = todo_fault(comment_text(token)) if (
                token.kind == COMMENT) else ""
            if fault:
                findings.append(base.at_token(token, fault))
        return base.Outcome(True, tuple(findings))


def is_coding_line(token: object) -> bool:
    """Say whether a comment is a declaration of the encoding.

    The Emacs form `-*- coding` counts on any line. The form that Python
    reads, `coding:` or `coding=`, counts on the first two lines.

    Args:
        token: The token.

    Returns:
        True when a comment is a declaration of the encoding of the
        file.
    """
    text = comment_text(token)
    if text.startswith("-*-") and CODING_WORD in text:
        return True
    reads = token.start[0] <= 2
    return reads and any(CODING_WORD + mark in text for mark in ":=")


class NoCodingLine(base.TokenRule):
    """CMT-003: no line that declares the encoding."""

    rule_id = "PYT-CMT-003"

    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report each comment that declares the encoding.

        Args:
            found: The tokens of the file.
            source: The file being judged.

        Returns:
            Each comment that declares the encoding.
        """
        return base.Outcome(True, tuple(
            base.at_token(token, "a line that declares the encoding")
            for token in found
            if token.kind == COMMENT and is_coding_line(token)
        ))


def spacing_fault(token: object, source: Source) -> str:
    """Say what is wrong with the spacing of a comment.

    Args:
        token: The token.
        source: The file being judged.

    Returns:
        What is wrong, or an empty string when nothing is.
    """
    text = token.text
    line, column = token.start
    if line == 1 and text.startswith("#!"):
        return ""
    if text != "#" and not text.startswith("# "):
        return "a comment does not start with `# `"
    before = source.lines[line - 1][:column]
    if before.strip() and not before.endswith("  "):
        return "an inline comment has fewer than two spaces before it"
    return ""


class CommentSpacing(base.TokenRule):
    """CMT-004: a comment starts with `# `.

    An inline comment has two spaces before the hash.
    """

    rule_id = "PYT-CMT-004"

    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report each comment with the wrong spacing.

        Args:
            found: The tokens of the file.
            source: The file being judged.

        Returns:
            Each comment with the wrong spacing.
        """
        findings = []
        for token in found:
            fault = spacing_fault(token, source) if (
                token.kind == COMMENT) else ""
            if fault:
                findings.append(base.at_token(token, fault))
        return base.Outcome(True, tuple(findings))


RULES = (NoCommentedOutCode, TodoForm, NoCodingLine, CommentSpacing)
