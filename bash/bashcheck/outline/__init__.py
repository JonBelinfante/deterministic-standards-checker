# python-kind: library
"""The outline: a block tree of a Bash file.

It is built with the standard library only.

    from bashcheck import outline
    tree = outline.parse(text)  # raises outline.ParseError if the
                                # file is not well formed
"""

from __future__ import annotations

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

from bashcheck.outline.document import Outline, Source
from bashcheck.outline.dumping import dump
from bashcheck.outline.nodes import Branch, CaseBranch, Node
from bashcheck.outline.parser import parse
from bashcheck.outline.pieces import Comment, ParseError, Part, Redirect, Word
