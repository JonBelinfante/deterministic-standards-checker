# python-kind: library
"""The names of kinds, keywords and operators that the parser writes more
than once."""

from __future__ import annotations

__all__ = [
    "AND_THEN",
    "BACKGROUND",
    "BODY",
    "CASE",
    "CASE_END",
    "CLOSE",
    "COL",
    "DO",
    "DONE",
    "DOUBLE_QUOTED",
    "ELIF",
    "END_OF_FILE",
    "FI",
    "FOR",
    "FUNCTION",
    "GROUP",
    "IF",
    "LINE",
    "LITERAL",
    "NEWLINE",
    "OP",
    "OPEN",
    "OR_ELSE",
    "PARAM",
    "PARTS",
    "QUOTE",
    "SELECT",
    "TEXT",
    "WORD",
]

IF = "if"
ELIF = "elif"
FI = "fi"
DO = "do"
DONE = "done"
OP = "op"
OPEN = "("
WORD = "word"
CASE_END = ";;"
CLOSE = ")"
DOUBLE_QUOTED = "dq"
PARAM = "param"
BODY = "body"
NEWLINE = "\n"
LITERAL = "lit"
LINE = "line"
COL = "col"
TEXT = "text"
PARTS = "parts"
FUNCTION = "function"
GROUP = "group"
FOR = "for"
SELECT = "select"
CASE = "case"
AND_THEN = "&&"
OR_ELSE = "||"
BACKGROUND = "&"
END_OF_FILE = "eof"
QUOTE = "'"
