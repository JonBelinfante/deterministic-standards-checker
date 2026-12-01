# python-kind: library
"""Find the three forms newer than Python 3.12 from the tokens.

Python 3.13 and 3.14 accept forms that 3.12 rejects. The checker finds
them from the tokens, before the parser runs, so that a file with one
gets the same result on every interpreter (Python decision 005).
"""

__all__ = ["FORMS", "NewerForm", "find"]

from dataclasses import dataclass

from pythoncheck.syntax import tokens

NAME = "NAME"
OP = "OP"

FORMS = (
    "type-parameter default", "template string", "except without brackets"
)

TEMPLATE_PREFIXES = frozenset(
    {"t", "T", "tr", "tR", "Tr", "TR", "rt", "rT", "Rt", "RT"}
)
IGNORED = frozenset({"NL", "COMMENT"})
STATEMENT_START = frozenset({"NEWLINE", "INDENT", "DEDENT"})
OPENING = frozenset("([{")
CLOSING = frozenset(")]}")


@dataclass(frozen=True)
class NewerForm:
    """A form that is newer than Python 3.12.

    Attributes:
        line: The line where the form starts, counted from 1.
        column: The character column where it starts, counted from 0.
        form: One of FORMS.
    """

    line: int
    column: int
    form: str


def find(found: tuple[tokens.Token, ...]) -> tuple[NewerForm, ...]:
    """Find every newer form in a list of tokens.

    Args:
        found: The tokens of a file.

    Returns:
        The forms, in the order of their positions.
    """
    kept = [item for item in found if item.kind not in IGNORED]
    forms = []
    for index, token in enumerate(kept):
        form = classify(kept, index, token)
        if form:
            forms.append(NewerForm(token.start[0], token.start[1], form))
    return tuple(forms)


def classify(
    kept: list[object], index: int, token: tokens.Token
) -> str | None:
    """Say which newer form, if any, starts at a token.

    Args:
        kept: The kept.
        index: The place to start from.
        token: The token.

    Returns:
        The name of the form, or None when no form starts here.
    """
    if is_template(kept, index, token):
        return FORMS[1]
    if token.kind == NAME and token.text == "except":
        return FORMS[2] if has_bare_comma(kept, index + 1) else None
    if token.kind == NAME and token.text in ("def", "class", "type"):
        return FORMS[0] if has_default(kept, index) else None
    return None


def is_template(kept: list[object], index: int, token: tokens.Token) -> bool:
    """A template string has its own token on 3.14.

    On 3.12 and 3.13 it is a prefix name that touches a string.

    Args:
        kept: The kept.
        index: The place to start from.
        token: The token.

    Returns:
        True when it is, and False when it is not.
    """
    if token.kind == "TSTRING_START":
        return True
    if token.kind != NAME or token.text not in TEMPLATE_PREFIXES:
        return False
    following = kept[index + 1] if index + 1 < len(kept) else None
    return (
        following is not None
        and following.kind == "STRING"
        and following.start == token.end
    )


def depth_change(token: tokens.Token) -> int:
    """Say how a token changes the bracket depth.

    -1 for a closing one and 0 otherwise.

    Args:
        token: The token.

    Returns:
        1 for an opening bracket, -1 for a closing one, else 0.
    """
    if token.kind != OP:
        return 0
    if token.text in OPENING:
        return 1
    return -1 if token.text in CLOSING else 0


def next_mark(kept: list[object], start: int) -> str:
    """Give the first colon or comma outside brackets.

    Give an empty string when there is none.

    The scan stops at the end of the line.

    Args:
        kept: The kept.
        start: The place to start from.

    Returns:
        The first colon or comma outside brackets, or an empty string.
    """
    depth = 0
    for token in kept[start:]:
        if token.kind == "NEWLINE":
            return ""
        depth += depth_change(token)
        if depth == 0 and token.kind == OP and token.text in (":", ","):
            return token.text
    return ""


def has_bare_comma(kept: list[object], start: int) -> bool:
    """Say whether there is a comma outside brackets before the colon.

    Args:
        kept: The kept.
        start: The place to start from.

    Returns:
        True when there is a comma outside brackets before the colon of
        an except.
    """
    return next_mark(kept, start) == ","


def starts_statement(kept: list[object], index: int) -> bool:
    """Say whether the token ats the index start a statement.

    Args:
        kept: The kept.
        index: The place to start from.

    Returns:
        True when the token ats the index start a statement.
    """
    if index == 0:
        return True
    before = kept[index - 1]
    return before.kind in STATEMENT_START or before.text == ";"


def has_parameters(kept: list[object], index: int) -> bool:
    """Say whether the keyword is followed by a name.

    Args:
        kept: The kept.
        index: The place to start from.

    Returns:
        True when the keyword is followed by a name and an opening
        square bracket.
    """
    if index + 2 >= len(kept):
        return False
    return kept[index + 1].kind == NAME and kept[index + 2].text == "["


def default_inside(kept: list[object], start: int) -> bool:
    """Say whether there is an equals sign at the top level.

    Args:
        kept: The kept.
        start: The place to start from.

    Returns:
        True when there is an equals sign at the top level of a bracket
        that starts at the index.
    """
    depth = 0
    for token in kept[start:]:
        depth += depth_change(token)
        if depth == 0:
            return False
        if depth == 1 and token.kind == OP and token.text == "=":
            return True
    return False


def has_default(kept: list[object], index: int) -> bool:
    """Say whether a def.

    Args:
        kept: The kept.
        index: The place to start from.

    Returns:
        True when a def, classes or type statement have a type parameter
        default.
    """
    if kept[index].text == "type" and not starts_statement(kept, index):
        return False
    return has_parameters(kept, index) and default_inside(kept, index + 2)
