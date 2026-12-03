# python-kind: library
"""What the parser knows about the shape of Bash: its reserved words, operators and the token."""
from __future__ import annotations

import re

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

    def __init__(self, kind, value, start, end, fd=None, word=None) -> None:
        self.kind, self.value, self.start, self.end, self.fd, self.word = (
            kind,
            value,
            start,
            end,
            fd,
            word,
        )
