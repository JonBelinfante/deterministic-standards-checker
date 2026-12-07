# python-kind: library
"""The environment block, which brings environment values in (CFG-002).

It is the `readonly NAME="${NAME:-default}"` lines.
"""
from __future__ import annotations

__all__ = ["IMPORT", "imports"]

import re

from bashcheck.outline.nodes import Node
from bashcheck.sources import SourceFile
from bashcheck.statements import words_of

IMPORT = re.compile(
    r"""
    ^([A-Za-z_][A-Za-z0-9_]*)       # the name that is set
    ="\$\{([A-Za-z_][A-Za-z0-9_]*)    # the environment variable read
    :-(.*)\}"$                       # the default
    """,
    re.S | re.VERBOSE,
)


def imports(source: SourceFile) -> list[tuple[Node, str, str]]:
    """Find the environment imports at the top level.

    Args:
        source: The file being judged.

    Returns:
        (statement, name, default text) for each `readonly
        NAME="${NAME:-default}"`.
    """
    found = []
    for node in source.outline.script.body:
        if (
            node.kind != "simple"
            or words_of(node)[:1] != ["readonly"]
            or len(node.words_) != 2
        ):
            continue
        matched = IMPORT.match(node.words_[1].text)
        if matched is None:
            continue
        name, variable, default = matched.groups()
        if name == variable:
            found.append((node, name, default))
    return found
