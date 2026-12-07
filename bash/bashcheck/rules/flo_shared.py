# python-kind: library
"""FLO: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = ["GLOB", "_FOR", "_SIMPLE", "_UNTIL", "_WHILE"]

import re


_FOR = "for"

_SIMPLE = "simple"

_UNTIL = "until"

_WHILE = "while"

GLOB = re.compile(r"[*?\[]")
