# python-kind: library
"""Canonical blocks: does a function or a top-level statement match the
reference text in the standard?

Comparison ignores comments, blank lines and the spaces at the start and
end of a line, so a block that is the right text in the wrong layout
still matches (the layout rules report the layout).
"""
from __future__ import annotations

__all__ = [
    "CONFIG_LOAD",
    "TEMPLATE_CONSTANTS",
    "TEMPLATE_FUNCTIONS",
    "canonical_lines",
    "code_lines",
    "function_is_canonical",
    "functions",
    "in_version_guard",
    "is_config_load",
    "is_version_guard",
    "matches",
    "numbered_code_lines",
    "top_level",
]


from bashcheck.canonical import BLOCKS
from bashcheck.outline import Node
from bashcheck.sources import SourceFile

TEMPLATE_FUNCTIONS = (
    "log",
    "die",
    "on_error",
    "start_run_log",
    "end_run_log",
    "cleanup",
    "on_signal",
    "trap_signals",
    "require_commands",
    "require_integer",
    "usage",
)
TEMPLATE_CONSTANTS = (
    "SCRIPT_NAME",
    "RUN_LOG",
    "RUN_LOG_DIR",
    "INTEGER_PATTERN",
    "CLEANUP_PATHS",
)


def numbered_code_lines(
    source: SourceFile, first: int, last: int
) -> list[tuple[int, str]]:
    """(line number, text) of the lines first..last (1-based) with comments and blank lines removed, each trimmed."""
    tree = source.outline
    trailing = {}
    own = set()
    if tree is not None:
        for comment in tree.comments:
            if comment.own_line:
                own.add(comment.line)
            else:
                trailing[comment.line] = comment.col
    out = []
    for number in range(first, last + 1):
        if number in own:
            continue
        text = source.lines[number - 1]
        if number in trailing:
            text = text.encode("utf-8")[: trailing[number] - 1].decode(
                "utf-8", errors="ignore"
            )
        text = text.strip()
        if text:
            out.append((number, text))
    return out


def code_lines(source: SourceFile, first: int, last: int) -> list[str]:
    """The lines first..last (1-based) with comments and blank lines removed and each line trimmed."""
    return [text for _, text in numbered_code_lines(source, first, last)]


def canonical_lines(name: str) -> list[str]:
    return [line.strip() for line in BLOCKS[name].split("\n") if line.strip()]


def matches(source: SourceFile, node: Node, block: str) -> bool:
    """True if the statement is the canonical block of this name (`log`, `trap-err`, ...)."""
    return code_lines(source, node.line, node.end_line) == canonical_lines(
        block
    )


def top_level(source: SourceFile) -> list[Node]:
    tree = source.outline
    return list(tree.script.body) if tree is not None else []


def functions(source: SourceFile) -> dict[str, Node]:
    """The functions defined at the top level, by name (the first definition wins)."""
    found: dict[str, Node] = {}
    for node in top_level(source):
        if node.kind == "function" and node.name not in found:
            found[node.name] = node
    return found


def function_is_canonical(
    source: SourceFile, name: str, block: str | None = None
) -> bool | None:
    """None if there is no top-level function of this name; else whether its text is the canonical block."""
    node = functions(source).get(name)
    if node is None:
        return None
    return matches(source, node, block or name)


CONFIG_LOAD = '[[ -z "${CONFIG_FILE}" ]] || source "${CONFIG_FILE}"'


def is_version_guard(node: Node) -> bool:
    """True if the statement is an `if` whose first condition uses
    `BASH_VERSINFO` (the version guard). A comment that mentions the
    name does not count: only the words of the condition are looked at.
    """
    return node.kind == "if" and any(
        "BASH_VERSINFO" in word.text
        for command in node.branches[0].cond
        for inner in command.walk()
        for word in inner.words()
    )


def is_config_load(source: SourceFile, node: Node) -> bool:
    """True if the statement is the canonical line that reads the configuration file (comments are ignored)."""
    return (
        " ".join(code_lines(source, node.line, node.end_line)) == CONFIG_LOAD
    )


def in_version_guard(node: Node) -> bool:
    """True if the node is inside the top-level `if` that is the version guard."""
    top = node
    while top.parent is not None and top.parent.kind != "script":
        top = top.parent
    return is_version_guard(top)
