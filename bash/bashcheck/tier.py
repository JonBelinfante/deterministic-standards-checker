# python-kind: library
"""A script's tier, worked out from its content (TIR-001, TIR-002).

Own code is the non-blank, non-comment lines of the script that are not
template: the template is the version guard, the `set`, `shopt` and
`export` lines, the template constants, the state declarations, the
canonical functions (found by name), the two traps and `main "$@"`. A
library has no tier, nor does a file that does not parse.
"""
from __future__ import annotations

__all__ = [
    "TIER_FUNCTIONS",
    "forces_medium",
    "is_template",
    "medium_triggers",
    "missing_functions",
    "own_code_lines",
    "tier_of",
]


from bashcheck.blocks import (
    TEMPLATE_CONSTANTS,
    TEMPLATE_FUNCTIONS,
    functions,
    is_version_guard,
    top_level,
)
from bashcheck.commands import calls, effective_command, first_word
from bashcheck.header import header_of
from bashcheck.libraries import (
    RUNTIME_FUNCTIONS,
    RUNTIME_IMPORT,
    imports_runtime,
    runtime_imports,
)
from bashcheck.options import option_branches
from bashcheck.outline.nodes import Node
from bashcheck.sources import SourceFile


_MAIN = "main"
_TRAP_SIGNALS = "trap_signals"


def _declared_name(node: Node) -> str:
    """Name what a declaration declares.

    It is `NAME` in `readonly NAME=value` or `declare -a NAME=()`.

    Args:
        node: The declaration.

    Returns:
        The name, or an empty string.
    """
    for word in node.words_[1:]:
        text = word.text
        if text.startswith("-"):
            continue
        return text.split("=", 1)[0]
    return ""


def is_template(source: SourceFile, node: Node) -> bool:
    """Say whether a top-level statement is part of the template.

    Args:
        source: The file being judged.
        node: A top-level statement.

    Returns:
        True if it is, so it is not the script's own code.
    """
    if node.kind == "function":
        return node.name in TEMPLATE_FUNCTIONS
    if node.kind == "if":
        return is_version_guard(node)
    if node.kind != "simple":
        return False
    return _is_template_command(source, node, first_word(node))


def _is_template_command(source: SourceFile, node: Node, word: str) -> bool:
    """Say whether a top-level simple command is in the template.

    Args:
        source: The file being judged.
        node: A top-level statement.
        word: The first word of the command.

    Returns:
        True if it is, judged by its first word.
    """
    if word in ("set", "shopt", "trap"):
        return True
    if word == "export":
        return _declared_name(node) == "LC_COLLATE"
    if word in ("readonly", "declare"):
        name = _declared_name(node)
        return name in TEMPLATE_CONSTANTS or (
            name == "SCRIPT_DIR" and imports_runtime(source.outline)
        )
    exact = _template_words().get(word)
    return exact is not None and [item.text for item in node.words_] == exact


def _template_words() -> dict[str, list[str]]:
    """Give the commands that are template when spelled exactly.

    Returns:
        The words of each, by its first word.
    """
    return {
        "source": RUNTIME_IMPORT,
        _MAIN: [_MAIN, '"$@"'],
        _TRAP_SIGNALS: [_TRAP_SIGNALS],
    }


def _template_lines(source: SourceFile) -> set[int]:
    """Find the lines of the template's statements.

    Args:
        source: The file being judged.

    Returns:
        The line numbers.
    """
    template: set[int] = set()
    for node in top_level(source):
        if is_template(source, node):
            template.update(range(node.line, node.end_line + 1))
    return template


def own_code_lines(source: SourceFile) -> int:
    """Count the lines of the script's own code.

    Args:
        source: The file being judged.

    Returns:
        The count, or 0 if the file does not parse.
    """
    tree = source.outline
    if tree is None:
        return 0
    template = _template_lines(source)
    comments = {comment.line for comment in tree.comments if comment.own_line}
    return sum(
        1
        for number, text in source.real_lines
        if text.strip() and number not in comments and number not in template
    )


def medium_triggers(source: SourceFile) -> list[tuple[int, int, str]]:
    """Find the places that make a script at least medium (TIR-002).

    They are `mktemp`, `trap`, an import of `runtime.sh`, an option that
    takes a value, or the header line `# Interactive: yes`.

    Args:
        source: The file being judged.

    Returns:
        (line, column, what it is) for each.
    """
    tree = source.outline
    found = []
    for node in calls(tree):
        name = effective_command(node)[0]
        if name in ("mktemp", "trap"):
            found.append((node.line, node.col, f"`{name}`"))
    found += [
        (node.line, node.col, "an import of `runtime.sh`")
        for node in runtime_imports(tree)
    ]
    main = functions(source).get(_MAIN)
    if main is not None:
        found += [
            (
                option.branch.line,
                option.branch.col,
                "an option that takes a value",
            )
            for option in option_branches(main)
            if option.takes_value
        ]
    interactive = header_of(source).interactive
    if interactive is not None:
        found.append((interactive.line, 1, "`# Interactive: yes`"))
    return found


def forces_medium(source: SourceFile) -> bool:
    """Say whether a script is at least medium whatever its size.

    Args:
        source: The file being judged.

    Returns:
        True if it is.
    """
    return bool(medium_triggers(source))


# The functions each tier defines (STX-004).
_SMALL_FUNCTIONS = ("log", "die", "usage", _MAIN)
_MEDIUM_FUNCTIONS = (
    *_SMALL_FUNCTIONS,
    "on_error",
    "start_run_log",
    "end_run_log",
    "cleanup",
    "on_signal",
    _TRAP_SIGNALS,
)
TIER_FUNCTIONS = {
    "small": _SMALL_FUNCTIONS,
    "medium": _MEDIUM_FUNCTIONS,
    "large": (*_MEDIUM_FUNCTIONS, "require_commands"),
}


def missing_functions(source: SourceFile, tier: str) -> list[str]:
    """Find the template functions of a tier that the file lacks.

    Args:
        source: The file being judged.
        tier: small, medium or large.

    Returns:
        The names.
    """
    defined = set(functions(source))
    if source.outline is not None and imports_runtime(source.outline):
        defined |= set(RUNTIME_FUNCTIONS)  # supplied by the import
    return [name for name in TIER_FUNCTIONS[tier] if name not in defined]


def tier_of(source: SourceFile, max_small: int, max_medium: int) -> str | None:
    """Work out the tier of a script.

    Args:
        source: The file being judged.
        max_small: The most own lines of a small script.
        max_medium: The most own lines of a medium script.

    Returns:
        small, medium or large; None for a library or a file that does
        not parse.
    """
    if source.outline is None or header_of(source).kind == "library":
        return None
    lines = own_code_lines(source)
    if lines > max_medium:
        return "large"
    if lines > max_small or forces_medium(source):
        return "medium"
    return "small"
