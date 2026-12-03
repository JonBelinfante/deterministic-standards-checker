# python-kind: library
"""What the parser knows about the shape of Bash: its reserved words, operators and the token."""
from __future__ import annotations

__all__ = [
    "ASSIGN",
    "CLOSERS",
    "OPS",
    "REDIR_OPS",
    "RESERVED",
    "SPECIAL_PARAMS",
    "Tok",
]

import re

from bashcheck.outline.nodes import Word

RESERVED = {
    "if",
    "then",
    "elif",
    "else",
    "fi",
    "while",
    "until",
    "do",
    "done",
    "for",
    "select",
    "case",
    "esac",
    "in",
    "function",
    "{",
    "}",
    "[[",
    "!",
}
CLOSERS = {"then", "elif", "else", "fi", "do", "done", "esac", "}"}
REDIR_OPS = {
    "<<<",
    "<<-",
    "<<",
    "<&",
    ">&",
    "&>>",
    "&>",
    ">>",
    ">|",
    "<>",
    ">",
    "<",
}
OPS = sorted(
    REDIR_OPS | {"&&", "||", "|&", "|", ";;&", ";;", ";&", ";", "&", "(", ")"},
    key=lambda operator: -len(operator),
)
SPECIAL_PARAMS = set("@*#?-$!0123456789")
ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\[[^\]]*\])?\+?=")


class Tok:
    """One token: a word, an operator, a newline or the end of the text."""

    __slots__ = ("kind", "value", "start", "end", "fd", "word")

    def __init__(
        self,
        kind: str,
        value: str,
        start: int,
        end: int,
        *,
        fd: str | None = None,
        word: Word | None = None,
    ) -> None:
        self.kind, self.value, self.start, self.end, self.fd, self.word = (
            kind,
            value,
            start,
            end,
            fd,
            word,
        )
