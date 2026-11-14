"""Which commands a script runs that are not part of Bash (approved definition 17).

An external command is the command word of a simple command, anywhere in the file, that is not a Bash 5.0
builtin, a function defined in the file or a call into an imported library (`stem::function`, LIB-001; in a library, a
call into another library, which LIB-003 asks it to declare). It looks through wrappers (`sudo`, `env`, ...). Names that only appear
as arguments (`find -exec rm`, `command -v tool`) are not counted.
"""
from __future__ import annotations


from .commands import calls, effective_command, is_lookup
from .libraries import (RUNTIME_FUNCTIONS, imports_runtime, is_library_call, is_library_tree, library_function_name,
                        library_stems)
from .outline import Node, Outline, Word
from .tables import BUILTINS


def defined_functions(tree: Outline) -> set[str]:
    return {n.name for n in tree.walk() if n.kind == "function"}


def external_commands(tree: Outline) -> list[tuple[Node, str, list[Word]]]:
    """(statement, command name, arguments) for each external command, in source order."""
    functions = defined_functions(tree) | (set(RUNTIME_FUNCTIONS) if imports_runtime(tree) else set())
    stems = library_stems(tree)
    in_library = is_library_tree(tree)
    found = []
    for node in calls(tree):
        name, args = effective_command(node)
        library_call = is_library_call(name, stems) or (in_library and (library_function_name(name) or name in RUNTIME_FUNCTIONS))
        if not name or name in BUILTINS or name in functions or library_call:
            continue
        if is_lookup(node):
            continue
        found.append((node, name, args))
    return found
