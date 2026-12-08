# python-kind: library
"""List and rename one-letter names, function by function."""

__all__ = ["rename_text", "short_names", "stores_short_name"]

import ast
from collections.abc import Iterator
import keyword
import re

from tools.fixer import common

SHOWN = 60
# A name, perhaps after the `as` of an exception handler.
NAMED = re.compile(r"(\s+as\s+)?\b(\w+)")
type Edit = tuple[int, int, str, str]


def stores_short_name(node: ast.AST) -> bool:
    """Say whether a node binds a one-letter name other than `_`.

    Args:
        node: Any node.

    Returns:
        True for a store, an argument or an exception name.
    """
    name = common.bound_name(node)
    if not name or len(name) != 1 or name == "_":
        return False
    return not isinstance(node, ast.Name) or isinstance(node.ctx, ast.Store)


def short_names(text: str) -> list[str]:
    """List the one-letter names of a source, by function.

    Args:
        text: The source.

    Returns:
        A line for each name: the function, the name and its first use.
    """
    lines = text.split(common.NEWLINE)
    rows: list[str] = []
    for label, scope in common.scopes(ast.parse(text)):
        seen: dict[str, int] = {}
        for node in common.walk_scope(scope):
            if stores_short_name(node):
                seen.setdefault(common.bound_name(node), node.lineno)
        rows.extend(
            f"  {label} {name}: {lines[line - 1].strip()[:SHOWN]}"
            for name, line in sorted(seen.items()))
    return rows


def _problem(scope: ast.AST, new: str) -> bool:
    # Say whether a new name cannot be used in a scope.
    taken = {common.bound_name(node) for node in common.walk_scope(scope)}
    return new in taken or keyword.iskeyword(new) or not new.isidentifier()


def _usable(path: str, found: dict[str, ast.AST],
            wanted: dict[str, dict[str, str]],
            ) -> tuple[dict[str, dict[str, str]], list[str]]:
    # Split the renames asked for into usable ones and refusals.
    kept: dict[str, dict[str, str]] = {}
    skipped: list[str] = []
    for label, mapping in wanted.items():
        for old, new in mapping.items():
            chosen = kept.get(label, {}).values()
            refused = label not in found or new in chosen
            if refused or _problem(found[label], new):
                skipped.append(
                    f"SKIPPED {path}: cannot rename {old} to {new} in {label}")
            else:
                kept.setdefault(label, {})[old] = new
    return kept, skipped


def _positions(scope: ast.AST, mapping: dict[str, str]) -> Iterator[Edit]:
    # Give line, byte column, old and new for each use of a name.
    for node in common.walk_scope(scope):
        old = common.bound_name(node)
        if old not in mapping:
            continue
        if isinstance(node, ast.ExceptHandler):
            kind = node.type
            yield kind.end_lineno, kind.end_col_offset, old, mapping[old]
        else:
            yield node.lineno, node.col_offset, old, mapping[old]


def _edit_lines(text: str, edits: set[Edit]) -> str:
    # Replace each name where it stands, from the end backwards.
    lines = text.encode().split(b"\n")
    for line, column, name, new in sorted(edits, reverse=True):
        row = lines[line - 1]
        rest = row[column:].decode()
        hit = NAMED.match(rest)
        if hit is None or hit.group(2) != name:
            message = f"line {line}: {name} is not where the tree says"
            raise common.FixerError(message)
        changed = rest[: hit.start(2)] + new + rest[hit.end():]
        lines[line - 1] = row[:column] + changed.encode()
    return b"\n".join(lines).decode()


def _rename_tree(scope: ast.AST, mapping: dict[str, str]) -> None:
    # Make the same renames in the tree, to compare with.
    for node in common.walk_scope(scope):
        new = mapping.get(common.bound_name(node))
        if new is None:
            continue
        match node:
            case ast.Name():
                node.id = new
            case ast.arg():
                node.arg = new
            case ast.ExceptHandler():
                node.name = new
            case _:
                message = f"cannot rename in {type(node).__name__}"
                raise common.FixerError(message)


def rename_text(path: str, old: str, wanted: dict[str, dict[str, str]],
                ) -> tuple[str | None, list[str]]:
    """Rename names within functions.

    Args:
        path: The file, for the messages.
        old: Its text.
        wanted: For each function, the new name of each old name.

    Returns:
        The new text, or None when the result would mean something
        else, and the renames that were skipped.
    """
    tree = ast.parse(old)
    found = dict(common.scopes(tree))
    kept, skipped = _usable(path, found, wanted)
    edits: set[Edit] = set()
    for label, mapping in kept.items():
        edits |= set(_positions(found[label], mapping))
    new = _edit_lines(old, edits)
    for label, mapping in kept.items():
        _rename_tree(found[label], mapping)
    if ast.dump(tree) != ast.dump(ast.parse(new)):
        return None, skipped
    return new, skipped
