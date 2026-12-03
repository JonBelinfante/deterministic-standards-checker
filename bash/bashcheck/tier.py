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
from bashcheck.outline import Node
from bashcheck.sources import SourceFile


def _declared_name(node: Node) -> str:
    """`NAME` in `readonly NAME=value` or `declare -a NAME=()`."""
    for word in node.words_[1:]:
        text = word.text
        if text.startswith("-"):
            continue
        return text.split("=", 1)[0]
    return ""


def is_template(source: SourceFile, node: Node) -> bool:
    """True if a top-level statement is part of the template, so it is not the script's own code."""
    if node.kind == "function":
        return node.name in TEMPLATE_FUNCTIONS
    if node.kind == "if":
        return is_version_guard(node)
    if node.kind != "simple":
        return False
    return _is_template_command(source, node, first_word(node))


def _is_template_command(source: SourceFile, node: Node, word: str) -> bool:
    """True if a top-level simple command, by its first word, is part of the template."""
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


def _template_words() -> dict:
    """A top-level command that is the template's when it is exactly these words, by its first word."""
    return {
        "source": RUNTIME_IMPORT,
        "main": ["main", '"$@"'],
        "trap_signals": ["trap_signals"],
    }


def _template_lines(source: SourceFile) -> set[int]:
    """The numbers of the lines that belong to the template's statements."""
    template: set[int] = set()
    for node in top_level(source):
        if is_template(source, node):
            template.update(range(node.line, node.end_line + 1))
    return template


def own_code_lines(source: SourceFile) -> int:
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


def medium_triggers(source: SourceFile) -> list[tuple[Node, str]]:
    """TIR-002: the places that make a script at least medium, with what
    they are: `mktemp`, `trap`, an import of `runtime.sh`, or an option
    that takes a value."""
    tree = source.outline
    found = []
    for node in calls(tree):
        name = effective_command(node)[0]
        if name in ("mktemp", "trap"):
            found.append((node, f"`{name}`"))
    found += [
        (node, "an import of `runtime.sh`") for node in runtime_imports(tree)
    ]
    main = functions(source).get("main")
    if main is not None:
        found += [
            (option.branch, "an option that takes a value")
            for option in option_branches(main)
            if option.takes_value
        ]
    return found


def forces_medium(source: SourceFile) -> bool:
    return bool(medium_triggers(source))


# The functions each tier defines (STX-004).
TIER_FUNCTIONS = {
    "small": ("log", "die", "usage", "main"),
    "medium": (
        "log",
        "die",
        "usage",
        "main",
        "on_error",
        "start_run_log",
        "end_run_log",
        "cleanup",
        "on_signal",
        "trap_signals",
    ),
    "large": (
        "log",
        "die",
        "usage",
        "main",
        "on_error",
        "start_run_log",
        "end_run_log",
        "cleanup",
        "on_signal",
        "trap_signals",
        "require_commands",
    ),
}


def missing_functions(source: SourceFile, tier: str) -> list[str]:
    """The template functions the tier needs that the file does not define."""
    defined = set(functions(source))
    if source.outline is not None and imports_runtime(source.outline):
        defined |= set(RUNTIME_FUNCTIONS)  # supplied by the import
    return [name for name in TIER_FUNCTIONS[tier] if name not in defined]


def tier_of(source: SourceFile, max_small: int, max_medium: int) -> str | None:
    """small, medium or large; None for a library or a file that does not parse."""
    if source.outline is None or header_of(source).kind == "library":
        return None
    lines = own_code_lines(source)
    if lines > max_medium:
        return "large"
    if lines > max_small or forces_medium(source):
        return "medium"
    return "small"
