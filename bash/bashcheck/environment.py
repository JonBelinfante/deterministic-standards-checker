# python-kind: library
"""The environment block: the `readonly NAME="${NAME:-default}"` lines that bring environment values in (CFG-002)."""
from __future__ import annotations

__all__ = ["IMPORT", "imports"]

import re

from bashcheck.outline import Node
from bashcheck.sources import SourceFile
from bashcheck.statements import words_of

IMPORT = re.compile(
    r'^([A-Za-z_][A-Za-z0-9_]*)="\$\{([A-Za-z_][A-Za-z0-9_]*):-(.*)\}"$', re.S
)


def imports(source: SourceFile) -> list[tuple[Node, str, str]]:
    """(statement, name, default text) for each `readonly NAME="${NAME:-default}"` at the top level."""
    found = []
    for node in source.outline.script.body:
        if (
            node.kind == "simple"
            and words_of(node)[:1] == ["readonly"]
            and len(node.words_) == 2
        ):
            matched = IMPORT.match(node.words_[1].text)
            if matched and matched.group(1) == matched.group(2):
                found.append((node, matched.group(1), matched.group(3)))
    return found
