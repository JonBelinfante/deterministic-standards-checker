# python-kind: library
"""Which commands a script runs that are not part of Bash.

This is approved definition 17. An external command is the command word
of a simple command, anywhere in the file, that is not a Bash 5.0
builtin, a function defined in the file or a call into an imported
library (`stem::function`, LIB-001; in a library, a call into another
library, which LIB-003 asks it to declare). It looks through wrappers
(`sudo`, `env`, ...). Names that only appear as arguments (`find -exec
rm`, `command -v tool`) are not counted.
"""
from __future__ import annotations

__all__ = ["defined_functions", "external_commands"]


from bashcheck.commands import calls, effective_command, is_lookup
from bashcheck.libraries import (
    INTERACTIVE_FUNCTIONS,
    RUNTIME_FUNCTIONS,
    imports_interactive,
    imports_runtime,
    is_library_call,
    is_library_tree,
    library_function_name,
    library_stems,
)
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.tables import BUILTINS


def defined_functions(tree: Outline) -> set[str]:
    """Name the functions defined in a file.

    Args:
        tree: The outline of the file.

    Returns:
        The names.
    """
    return {node.name for node in tree.walk() if node.kind == "function"}


def external_commands(tree: Outline) -> list[tuple[Node, str, list[Word]]]:
    """Find the external commands of a file.

    Args:
        tree: The outline of the file.

    Returns:
        (statement, command name, arguments) for each, in source order.
    """
    return tree.memo("external_commands", lambda: _external_commands(tree))


def _external_commands(tree: Outline) -> list[tuple[Node, str, list[Word]]]:
    """Work out the external commands of a file.

    Args:
        tree: The outline of the file.

    Returns:
        (statement, command name, arguments) for each, in source order.
    """
    functions = defined_functions(tree) | (
        set(RUNTIME_FUNCTIONS) if imports_runtime(tree) else set()
    )
    if imports_interactive(tree):
        functions |= set(INTERACTIVE_FUNCTIONS)
    stems = library_stems(tree)
    in_library = is_library_tree(tree)
    found = []
    for node in calls(tree):
        name, args = effective_command(node)
        if _is_external(node, name, functions, stems, in_library=in_library):
            found.append((node, name, args))
    return found


def _is_external(
    node: Node, name: str, functions: set[str], stems, *, in_library: bool
) -> bool:
    """Say whether a command is external.

    It is not if it is empty, a builtin, a function of the script, a
    library function or a lookup.

    Args:
        node: The simple command.
        name: The name to look at.
        functions: The names of the functions the file may call.
        stems: The stems of the imported libraries.
        in_library: Whether the file is a library.

    Returns:
        True if it is external.
    """
    if not name or name in BUILTINS or name in functions:
        return False
    library_call = is_library_call(name, stems) or (
        in_library
        and (library_function_name(name) or name in RUNTIME_FUNCTIONS)
    )
    return not library_call and not is_lookup(node)
