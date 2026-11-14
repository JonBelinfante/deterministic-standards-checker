"""Library imports (LIB-001, LIB-002): the one way an executable pulls in the functions of another file.

An import is `source "PATH"`, and PATH is one of three forms, each ending in `name.sh`:
  './dir/name.sh'            relative to the current directory (single quotes, as it has no expansion, QUO-004; it must start
                             `./` or `../`: a bare name is searched in PATH)
  "${SCRIPT_DIR}dir/name.sh" relative to the script (SCRIPT_DIR ends in `/`, or is empty when the script was started by its bare name)
  "${LIB_DIR}/dir/name.sh"   relative to a directory the environment names (an imported value whose name ends `_DIR`)
The checker never follows an import (PRD F9); it judges only how the line is written, and treats `name::function` as a call
into that library. Whether the imported file really is a library is for its own header to say (HDR-002).
"""
from __future__ import annotations

import re
from typing import Optional

from .commands import command_name
from .outline import Node, Outline
from .statements import words_of

# Parts joined by `/`: each is `.`, `..` or a lower-case folder name; the last is NAM-005's file name.
FOLDERS = r"(?:(?:\.\.?|[a-z0-9][a-z0-9_-]*)/)*"
FILE = r"([a-z][a-z0-9-]*)\.sh"
FROM_CURRENT_DIRECTORY = re.compile(r"^'\.\.?/" + FOLDERS + FILE + "'$")
FROM_SCRIPT_DIRECTORY = re.compile(r'^"\$\{SCRIPT_DIR\}' + FOLDERS + FILE + '"$')
FROM_ENVIRONMENT_DIRECTORY = re.compile(r'^"\$\{(?!SCRIPT_DIR\})([A-Z][A-Z0-9_]*_DIR)\}/' + FOLDERS + FILE + '"$')
SCRIPT_DIR_DECLARATION = ["readonly", 'SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"']
CONFIG_ARGUMENT = '"${CONFIG_FILE}"'
DIRECTORY_IMPORT = re.compile(r'^([A-Z][A-Z0-9_]*_DIR)="\$\{\1:-[^}]*\}"$')


def is_import_attempt(node: Node) -> bool:
    """Any `source` or `.` command except the one configuration-file line (CFG-008): LIB-001 judges how it is written."""
    return (node.kind == "simple" and command_name(node) in ("source", ".") and len(node.words_) > 1
            and node.words_[1].text != CONFIG_ARGUMENT)


def import_attempts(tree: Outline) -> list[Node]:
    """Every import attempt anywhere in the file, in source order."""
    return [n for n in tree.walk() if is_import_attempt(n)]


def _argument_match(node: Node):
    """The match of the permitted forms against the argument, or None."""
    if not (is_import_attempt(node) and command_name(node) == "source" and len(node.words_) == 2
            and not node.redirs and not node.assigns):
        return None
    text = node.words_[1].text
    for form in (FROM_CURRENT_DIRECTORY, FROM_SCRIPT_DIRECTORY, FROM_ENVIRONMENT_DIRECTORY):
        match = form.match(text)
        if match:
            return match
    return None


def is_import(node: Node) -> bool:
    """A correct import: `source` (not `.`), one argument of a permitted form, no redirect."""
    return _argument_match(node) is not None


def import_directory_variable(node: Node) -> Optional[str]:
    """The environment variable an import is relative to (`LIB_DIR`), or None for the other two forms."""
    match = _argument_match(node)
    return match.group(1) if match is not None and match.re is FROM_ENVIRONMENT_DIRECTORY else None


def uses_script_dir(node: Node) -> bool:
    return is_import_attempt(node) and "${SCRIPT_DIR}" in node.words_[1].text


def imported_directory_variables(tree: Outline) -> set[str]:
    """The `_DIR` names the environment block imports, as `readonly NAME="${NAME:-default}"`."""
    found = set()
    for node in tree.script.body:
        words = words_of(node)
        if node.kind == "simple" and len(words) == 2 and words[0] == "readonly":
            match = DIRECTORY_IMPORT.match(words[1])
            if match:
                found.add(match.group(1))
    return found


def library_stems(tree: Outline) -> set[str]:
    """The prefix each imported library gives its functions: its file name without `.sh`, hyphens written as underscores."""
    stems = set()
    for node in tree.script.body:
        match = _argument_match(node)
        if match is not None:
            stems.add(match.group(match.re.groups).replace("-", "_"))
    return stems


def is_library_call(name: str, stems: set[str]) -> bool:
    """`stem::function` where stem belongs to an imported library: a call into that library, not an external command."""
    stem, separator, rest = name.partition("::")
    return bool(separator) and bool(rest) and stem in stems


def declares_script_dir(node: Node) -> bool:
    return node.kind == "simple" and words_of(node)[:1] == ["readonly"] and any(
        w.startswith("SCRIPT_DIR=") for w in words_of(node)[1:])
