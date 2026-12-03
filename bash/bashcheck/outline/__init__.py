# python-kind: library
"""The outline: a block tree of a Bash file, built with the standard
library only.

from bashcheck import outline tree = outline.parse(text)      # raises
outline.ParseError if the file is not well formed
"""
from bashcheck.outline.nodes import (
    Branch,
    CaseBranch,
    Comment,
    Node,
    Outline,
    ParseError,
    Part,
    Redirect,
    Source,
    Word,
    dump,
)
from bashcheck.outline.parser import parse

__all__ = [
    "Branch",
    "CaseBranch",
    "Comment",
    "Node",
    "Outline",
    "ParseError",
    "Part",
    "Redirect",
    "Source",
    "Word",
    "dump",
    "parse",
]
