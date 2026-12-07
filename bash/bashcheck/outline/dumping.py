# python-kind: library
"""A readable dump of an outline tree."""
from __future__ import annotations

__all__ = ["dump"]

from bashcheck.outline.nodes import Node


def dump(node: Node, indent: int = 0) -> str:
    """Describe a tree for humans and for golden tests.

    Args:
        node: The root of the tree.
        indent: How many levels in it is.

    Returns:
        The lines of the description.
    """
    pad = "  " * indent
    head = f"{pad}{node.kind} {node.line}:{node.col}-{node.end_line}"
    if node.kind == "function":
        head += f" {node.name}"
    elif node.kind == "simple":
        head += " " + " ".join(
            word.text for word in node.assigns + node.words_
        )
    lines = [head]
    if node.kind == "if":
        lines += _dump_if(node, pad, indent)
    elif node.kind == "case":
        lines += _dump_case(node, pad, indent)
    else:
        lines += [dump(child, indent + 1) for child in node.children()]
    return "\n".join(lines)


def _dump_if(node: Node, pad: str, indent: int) -> list[str]:
    lines = []
    for branch in node.branches:
        lines.append(f"{pad}  {branch.kw} {branch.line}:{branch.col}")
        lines += [
            dump(child, indent + 2) for child in branch.cond + branch.body
        ]
    if node.else_body is not None:
        lines.append(f"{pad}  else {node.else_pos[0]}:{node.else_pos[1]}")
        lines += [dump(child, indent + 2) for child in node.else_body]
    return lines


def _dump_case(node: Node, pad: str, indent: int) -> list[str]:
    lines = []
    for branch in node.branches:
        lines.append(
            f"{pad}  branch {branch.line}:{branch.col} "
            + " | ".join(pattern.text for pattern in branch.patterns)
        )
        lines += [dump(child, indent + 2) for child in branch.body]
    return lines
