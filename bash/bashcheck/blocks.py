# python-kind: library
"""Match functions and statements against the canonical blocks.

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
from bashcheck.outline.nodes import Node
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
    """Give the code lines of a range, each with its line number.

    Args:
        source: The file being judged.
        first: The first line, counted from 1.
        last: The last line, counted from 1.

    Returns:
        (line number, text) of the lines with comments and blank lines
        removed, each trimmed.
    """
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
    """Give the code lines of a range.

    Args:
        source: The file being judged.
        first: The first line, counted from 1.
        last: The last line, counted from 1.

    Returns:
        The lines with comments and blank lines removed and each line
        trimmed.
    """
    return [text for _, text in numbered_code_lines(source, first, last)]


def canonical_lines(name: str) -> list[str]:
    """Give the lines of a canonical block.

    Args:
        name: The name of the function or block.

    Returns:
        The lines of the block, trimmed, without blank lines.
    """
    return [line.strip() for line in BLOCKS[name].split("\n") if line.strip()]


def matches(source: SourceFile, node: Node, block: str) -> bool:
    """Say whether a statement is a canonical block.

    Args:
        source: The file being judged.
        node: The node to look at.
        block: The name of the canonical block.

    Returns:
        True if the statement is the block of this name (`log`,
        `trap-err`, ...).
    """
    return code_lines(source, node.line, node.end_line) == canonical_lines(
        block
    )


def top_level(source: SourceFile) -> list[Node]:
    """Give the top-level statements of a file.

    Args:
        source: The file being judged.

    Returns:
        The statements, or an empty list if the file does not parse.
    """
    tree = source.outline
    return list(tree.script.body) if tree is not None else []


def functions(source: SourceFile) -> dict[str, Node]:
    """Find the functions defined at the top level.

    Args:
        source: The file being judged.

    Returns:
        The functions by name; the first definition of a name wins.
    """
    found: dict[str, Node] = {}
    for node in top_level(source):
        if node.kind == "function" and node.name not in found:
            found[node.name] = node
    return found


def function_is_canonical(
    source: SourceFile, name: str, block: str | None = None
) -> bool | None:
    """Compare a top-level function with a canonical block.

    Args:
        source: The file being judged.
        name: The name of the function or block.
        block: The name of the block, or None to use the name of the
            function.

    Returns:
        None if there is no top-level function of this name; else
        whether its text is the block.
    """
    node = functions(source).get(name)
    if node is None:
        return None
    return matches(source, node, block or name)


CONFIG_LOAD = '[[ -z "${CONFIG_FILE}" ]] || source "${CONFIG_FILE}"'


def is_version_guard(node: Node) -> bool:
    """Say whether a statement is the version guard.

    The version guard is an `if` whose first condition uses
    `BASH_VERSINFO`. A comment that mentions the name does not count:
    only the words of the condition are looked at.

    Args:
        node: The node to look at.

    Returns:
        True if the statement is the version guard.
    """
    if node.kind != "if":
        return False
    for command in node.branches[0].cond:
        for inner in command.walk():
            if any("BASH_VERSINFO" in word.text for word in inner.words()):
                return True
    return False


def is_config_load(source: SourceFile, node: Node) -> bool:
    """Say whether a statement loads the configuration file.

    Args:
        source: The file being judged.
        node: The node to look at.

    Returns:
        True if it is the canonical line that reads the file (comments
        are ignored).
    """
    return (
        " ".join(code_lines(source, node.line, node.end_line)) == CONFIG_LOAD
    )


def in_version_guard(node: Node) -> bool:
    """Say whether a node is inside the version guard.

    Args:
        node: The node to look at.

    Returns:
        True if the node is inside the top-level `if` that is the
        version guard.
    """
    top = node
    while top.parent is not None and top.parent.kind != "script":
        top = top.parent
    return is_version_guard(top)
