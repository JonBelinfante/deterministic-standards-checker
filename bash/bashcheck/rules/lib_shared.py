# python-kind: library
"""LIB: what the modules of the family's rules share.

The two reserved libraries, `runtime.sh` and `interactive.sh`, are
judged the same way: the file is compared with its reference text, and
an import of it is one fixed line, once.
"""
from __future__ import annotations

__all__ = ["_at", "import_findings", "text_difference"]

from bashcheck.blocks import canonical_lines, numbered_code_lines
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding
from bashcheck.sources import SourceFile


def _at(node: Node, message: str) -> Finding:
    """A finding at the start of a node.

    Args:
        node: The syntax node.
        message: The finding message.

    Returns:
        The finding.
    """
    return Finding(node.line, node.col, message)


def text_difference(
    source: SourceFile, block: str, file: str
) -> Finding | None:
    """Find where a reserved library differs from its reference text.

    Comments and blank lines are not compared.

    Args:
        source: The file being judged.
        block: The name of the canonical block.
        file: The file name, for the message.

    Returns:
        The finding at the first line of code that differs, or None.
    """
    have = numbered_code_lines(source, 1, len(source.lines))
    want = canonical_lines(block)
    for index, expected in enumerate(want):
        if index >= len(have) or have[index][1] != expected:
            line = have[index][0] if index < len(have) else len(source.lines)
            return Finding(
                line,
                1,
                f"`{file}` differs from the standard's text; "
                f"expected: {expected}",
            )
    if len(have) > len(want):
        return Finding(
            have[len(want)][0],
            1,
            f"`{file}` has code the standard's text does not have",
        )
    return None


def import_findings(
    imports: list[Node], expected: list[str], file: str
) -> list[Finding]:
    """Each import of a reserved library must be the one line, once.

    Args:
        imports: The imports of the library.
        expected: The words of the one correct line.
        file: The file name, for the message.

    Returns:
        The findings.
    """
    findings = []
    for position, node in enumerate(imports):
        if (
            [word.text for word in node.words_] != expected
            or node.redirs
            or node.assigns
        ):
            findings.append(
                _at(
                    node,
                    f"{file} is imported only as `source "
                    f'"${{SCRIPT_DIR}}{file}"`',
                )
            )
        elif position > 0:
            findings.append(_at(node, f"{file} is imported once"))
    return findings
