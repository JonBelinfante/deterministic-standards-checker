# python-kind: library
"""Library imports: how an executable pulls in another file's functions.

These are LIB-001 and LIB-002. An import is `source "PATH"`, and PATH is
one of three forms, each ending in `name.sh`:

'./dir/name.sh':
    relative to the current directory (single quotes, as it has no
    expansion, QUO-004; it must start `./` or `../`: a bare name is
    searched in PATH)

"${SCRIPT_DIR}dir/name.sh":
    relative to the script (SCRIPT_DIR ends in `/`, or is empty when the
    script was started by its bare name)

"${LIB_DIR}/dir/name.sh":
    relative to a directory the environment names (an imported value
    whose name ends `_DIR`)

The checker never follows an import (PRD F9); it judges only how the
line is written, and treats `name::function` as a call into that
library. Whether the imported file really is a library is for its own
header to say (HDR-002).
"""
from __future__ import annotations

__all__ = [
    "CONFIG_ARGUMENT",
    "DEPENDS_LINE",
    "DIRECTORY_IMPORT",
    "FILE",
    "FOLDERS",
    "FROM_CURRENT_DIRECTORY",
    "FROM_ENVIRONMENT_DIRECTORY",
    "FROM_SCRIPT_DIRECTORY",
    "LIBRARY_KIND",
    "RUNTIME_FILE",
    "RUNTIME_FUNCTIONS",
    "RUNTIME_IMPORT",
    "RUNTIME_STATE",
    "SCRIPT_DIR_DECLARATION",
    "STEM",
    "declares_script_dir",
    "foreign_stem_calls",
    "import_attempts",
    "import_directory_variable",
    "imported_directory_variables",
    "imports_runtime",
    "is_import",
    "is_import_attempt",
    "is_library_call",
    "is_library_tree",
    "is_runtime_path",
    "library_function_name",
    "library_stems",
    "runtime_imports",
    "uses_script_dir",
]

import re

from bashcheck.commands import calls, command_name, effective_command
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.statements import words_of

# Parts joined by `/`: each is `.`, `..` or a lower-case folder name;
# the last is NAM-005's file name.
FOLDERS = r"(?:(?:\.\.?|[a-z0-9][a-z0-9_-]*)/)*"
FILE = r"([a-z][a-z0-9-]*)\.sh"
FROM_CURRENT_DIRECTORY = re.compile(r"^'\.\.?/" + FOLDERS + FILE + "'$")
FROM_SCRIPT_DIRECTORY = re.compile(
    r'^"\$\{SCRIPT_DIR\}' + FOLDERS + FILE + '"$'
)
FROM_ENVIRONMENT_DIRECTORY = re.compile(
    r'^"\$\{(?!SCRIPT_DIR\})([A-Z][A-Z0-9_]*_DIR)\}/' + FOLDERS + FILE + '"$'
)
_READONLY = "readonly"
_SOURCE = "source"
_SIMPLE = "simple"
_SEPARATOR = "::"
SCRIPT_DIR_DECLARATION = [_READONLY, 'SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"']
CONFIG_ARGUMENT = '"${CONFIG_FILE}"'
DIRECTORY_IMPORT = re.compile(
    r"""
    ^([A-Z][A-Z0-9_]*_DIR)    # the name, ending `_DIR`
    ="\$\{\1:-[^}]*\}"$       # its own value, with a default
    """,
    re.VERBOSE,
)


def is_import_attempt(node: Node) -> bool:
    """Say whether a command tries to import a file.

    It is any `source` or `.` command except the one configuration-file
    line (CFG-008): LIB-001 judges how it is written.

    Args:
        node: The node to look at.

    Returns:
        True for an attempt.
    """
    return (
        node.kind == _SIMPLE
        and command_name(node) in (_SOURCE, ".")
        and len(node.words_) > 1
        and node.words_[1].text != CONFIG_ARGUMENT
    )


def import_attempts(tree: Outline) -> list[Node]:
    """Find every import attempt in a file.

    Args:
        tree: The outline of the file.

    Returns:
        The commands, in source order.
    """
    return [node for node in tree.walk() if is_import_attempt(node)]


def _argument_match(node: Node):
    """Match the argument of an import against the permitted forms.

    Args:
        node: The node to look at.

    Returns:
        The match, or None.
    """
    if not (
        is_import_attempt(node)
        and command_name(node) == _SOURCE
        and len(node.words_) == 2
        and not node.redirs
        and not node.assigns
    ):
        return None
    text = node.words_[1].text
    for form in (
        FROM_CURRENT_DIRECTORY,
        FROM_SCRIPT_DIRECTORY,
        FROM_ENVIRONMENT_DIRECTORY,
    ):
        match = form.match(text)
        if match:
            return match
    return None


def is_import(node: Node) -> bool:
    """Say whether a command is a correct import.

    That is `source` (not `.`), one argument of a permitted form, no
    redirect.

    Args:
        node: The node to look at.

    Returns:
        True if it is.
    """
    return _argument_match(node) is not None


def import_directory_variable(node: Node) -> str | None:
    """Name the environment variable an import is relative to.

    Args:
        node: The node to look at.

    Returns:
        The name (`LIB_DIR`), or None for the other two forms.
    """
    match = _argument_match(node)
    return (
        match.group(1)
        if match is not None and match.re is FROM_ENVIRONMENT_DIRECTORY
        else None
    )


def uses_script_dir(node: Node) -> bool:
    """Say whether an import attempt uses `SCRIPT_DIR`.

    Args:
        node: The node to look at.

    Returns:
        True if it does.
    """
    return is_import_attempt(node) and "${SCRIPT_DIR}" in node.words_[1].text


def imported_directory_variables(tree: Outline) -> set[str]:
    """Find the `_DIR` names that the environment block imports.

    The form is `readonly NAME="${NAME:-default}"`.

    Args:
        tree: The outline of the file.

    Returns:
        The names.
    """
    found = set()
    for node in tree.script.body:
        words = words_of(node)
        if node.kind == _SIMPLE and len(words) == 2 and words[0] == _READONLY:
            match = DIRECTORY_IMPORT.match(words[1])
            if match:
                found.add(match.group(1))
    return found


def library_stems(tree: Outline) -> set[str]:
    """Find the prefix each imported library gives its functions.

    Args:
        tree: The outline of the file.

    Returns:
        The file names without `.sh`, hyphens written as underscores.
    """
    stems = set()
    for node in tree.script.body:
        match = _argument_match(node)
        if match is not None:
            stems.add(match.group(match.re.groups).replace("-", "_"))
    return stems


def is_library_call(name: str, stems: set[str]) -> bool:
    """Say whether a name calls into an imported library.

    `stem::function`, where stem belongs to an imported library, is not
    an external command.

    Args:
        name: The name to look at.
        stems: The stems of the imported libraries.

    Returns:
        True for such a call.
    """
    stem, separator, rest = name.partition(_SEPARATOR)
    return bool(separator) and bool(rest) and stem in stems


def declares_script_dir(node: Node) -> bool:
    """Say whether a command declares `SCRIPT_DIR` as read only.

    Args:
        node: The node to look at.

    Returns:
        True if it does.
    """
    return (
        node.kind == _SIMPLE
        and words_of(node)[:1] == [_READONLY]
        and any(text.startswith("SCRIPT_DIR=") for text in words_of(node)[1:])
    )


# A library's own dependencies on other libraries (decision 023). A
# library cannot import (STX-101), so it declares in its header, as `#
# Depends: stem stem`, the stems of the libraries whose functions it
# calls.
LIBRARY_KIND = re.compile(r"^#\s*script-kind:[ \t]*library[ \t]*$")
DEPENDS_LINE = re.compile(r"^#\s*Depends:[ \t]*(.*?)[ \t]*$")
STEM = re.compile(r"^[a-z][a-z0-9_]*$")


def is_library_tree(tree: Outline) -> bool:
    """Say whether the header declares a library.

    Args:
        tree: The outline of the file.

    Returns:
        True if it has `# script-kind: library`.
    """
    return any(
        LIBRARY_KIND.match(comment.text.strip()) for comment in tree.comments
    )


def library_function_name(name: str) -> bool:
    """Say whether a name has the form of a library function.

    Args:
        name: The name to look at.

    Returns:
        True for `stem::function`.
    """
    stem, separator, rest = name.partition(_SEPARATOR)
    return bool(separator) and bool(stem) and bool(rest)


def foreign_stem_calls(
    tree: Outline, own_stems: tuple[str, ...]
) -> list[tuple[Node, str]]:
    """Find the calls to functions of other libraries.

    Args:
        tree: The outline of the file.
        own_stems: The stems of the library itself.

    Returns:
        (statement, stem) for each `stem::function` call whose stem is
        not the library's own.
    """
    found = []
    for node in calls(tree):
        name = effective_command(node)[0]
        if (
            library_function_name(name)
            and name.partition(_SEPARATOR)[0] not in own_stems
        ):
            found.append((node, name.partition(_SEPARATOR)[0]))
    return found


# The standard's own functions, held once in the reserved library
# `runtime.sh` (decision 023). Only its name is special: it is a library
# like any other, and the checker compares it with its reference text
# (LIB-004).
RUNTIME_FILE = "runtime.sh"
RUNTIME_IMPORT = [_SOURCE, '"${SCRIPT_DIR}runtime.sh"']
RUNTIME_FUNCTIONS = (
    "cleanup",
    "die",
    "end_run_log",
    "log",
    "on_error",
    "on_signal",
    "require_commands",
    "require_integer",
    "start_run_log",
    "trap_signals",
)
RUNTIME_STATE = ("CLEANUP_PATHS", "INTEGER_PATTERN", "RUN_LOG", "RUN_LOG_DIR")


def is_runtime_path(path: str) -> bool:
    """Say whether a file is named `runtime.sh`, in whatever folder.

    Args:
        path: The path of the file.

    Returns:
        True if it is.
    """
    return path.rsplit("/", 1)[-1] == RUNTIME_FILE


def runtime_imports(tree: Outline) -> list[Node]:
    """Find the import lines that name `runtime.sh`.

    The form may be any: LIB-005 judges it.

    Args:
        tree: The outline of the file.

    Returns:
        The commands.
    """
    return [
        node
        for node in import_attempts(tree)
        if node.words_[1].text.strip("'\"").endswith(RUNTIME_FILE)
    ]


def imports_runtime(tree: Outline) -> bool:
    """Say whether a script imports `runtime.sh`.

    It then gets the runtime functions and state from that file.

    Args:
        tree: The outline of the file.

    Returns:
        True if it does.
    """
    return bool(runtime_imports(tree))
