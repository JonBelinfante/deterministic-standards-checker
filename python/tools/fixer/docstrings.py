# python-kind: library
"""Say what a docstring lacks, and lay one out from supplied wording."""

__all__ = ["apply_entries", "definitions", "needs", "parameters",
           "result_kind", "rows"]

import ast
from collections.abc import Iterator
import textwrap
from typing import NamedTuple

from tools.fixer import common

WIDTH = 72
SHOWN = 90
OLD_SHOWN = 160
SECTIONS = ("args", "attributes", "returns", "yields", "raises")
RETURNS = "returns"
YIELDS = "yields"
ARGS = "args"
MODULE = "<module>"
QUOTES = '"""'
HEADERS = ("#!", "# python-kind", "# -*-")
STOPS = (*common.FUNCTIONS, ast.ClassDef, ast.Lambda)
DEFINITIONS = (*common.FUNCTIONS, ast.ClassDef)


class _Edit(NamedTuple):
    """Lines to put in place of the lines from start to end."""

    start: int
    end: int
    block: list[str]


def _walk(node: ast.AST, prefix: str) -> Iterator[tuple[str, ast.AST]]:
    # Name the definitions below a node.
    for child in ast.iter_child_nodes(node):
        if isinstance(child, DEFINITIONS):
            yield prefix + child.name, child
            if isinstance(child, ast.ClassDef):
                yield from _walk(child, f"{prefix}{child.name}.")
        elif isinstance(child, (ast.If, ast.Try)):
            yield from _walk(child, prefix)


def definitions(tree: ast.Module) -> Iterator[tuple[str, ast.AST]]:
    """Name the module and everything that can hold a docstring.

    Args:
        tree: The parsed file.

    Yields:
        "<module>", "Class", "function" or "Class.method", and the node.
    """
    yield MODULE, tree
    yield from _walk(tree, "")


def parameters(node: ast.FunctionDef) -> list[str]:
    """List the parameters of a function, without self and cls.

    Args:
        node: The function.

    Returns:
        The names, in order.
    """
    signature = node.args
    every = [*signature.posonlyargs, *signature.args, signature.vararg,
             *signature.kwonlyargs, signature.kwarg]
    return [item.arg for item in every
            if item and item.arg not in ("self", "cls")]


def _yields(node: ast.FunctionDef) -> bool:
    # Say whether the function itself holds a yield.
    stack: list[ast.AST] = list(node.body)
    while stack:
        item = stack.pop()
        if isinstance(item, STOPS):
            continue
        if isinstance(item, (ast.Yield, ast.YieldFrom)):
            return True
        stack.extend(ast.iter_child_nodes(item))
    return False


def _returns_value(node: ast.FunctionDef) -> bool:
    # Say whether a function with no annotation returns a value.
    return any(isinstance(item, ast.Return) and item.value is not None
               for item in ast.walk(node))


def _returns_none(node: ast.FunctionDef) -> bool:
    # Say whether the annotation or decorator means "no result".
    annotation = node.returns
    if isinstance(annotation, ast.Constant) and annotation.value is None:
        return True
    decorators = [ast.unparse(item) for item in node.decorator_list]
    return any(item.endswith("property") for item in decorators)


def result_kind(node: ast.FunctionDef) -> str | None:
    """Say which result section a function needs.

    Args:
        node: The function.

    Returns:
        "returns", "yields" or None.
    """
    if _yields(node):
        return YIELDS
    if node.returns is None:
        return RETURNS if _returns_value(node) else None
    return None if _returns_none(node) else RETURNS


def _public(name: str) -> bool:
    # Say whether a definition must have a docstring.
    return name == MODULE or not name.rsplit(".", 1)[-1].startswith("_")


def needs(node: ast.AST) -> str | None:
    """Say what the docstring of a definition lacks.

    Args:
        node: A module, class or function.

    Returns:
        A short reason, or None when nothing is lacking.
    """
    text = ast.get_docstring(node)
    if text is None:
        return "no docstring"
    if not isinstance(node, common.FUNCTIONS):
        return None
    missing = []
    if parameters(node) and "Args:" not in text:
        missing.append("Args")
    kind = result_kind(node)
    if kind and f"{kind.title()}:" not in text:
        missing.append(kind.title())
    return f"missing {', '.join(missing)}" if missing else None


def _row(name: str, node: ast.AST, why: str, lines: list[str]) -> str:
    # Describe one definition that needs wording.
    head = "" if name == MODULE else lines[node.lineno - 1].strip()
    wants = ""
    if isinstance(node, common.FUNCTIONS):
        wants = f" args={parameters(node)} {result_kind(node) or ''}"
    old = ast.get_docstring(node)
    was = f" was: {' '.join(old.split())[:OLD_SHOWN]}" if old else ""
    line = 1 if name == MODULE else node.lineno
    return f"  {name} L{line} [{why}]{wants} | {head[:SHOWN]}{was}"


def rows(source: str) -> list[str]:
    """List the public definitions of a source that need wording.

    Args:
        source: The source.

    Returns:
        A line for each, with its signature.
    """
    lines = source.split(common.NEWLINE)
    found = []
    for name, node in definitions(ast.parse(source)):
        why = needs(node) if _public(name) else None
        if why:
            found.append(_row(name, node, why, lines))
    return found


def _wrap(text: str, indent: str, hang: str = "") -> list[str]:
    # Wrap text to the docstring width.
    return textwrap.wrap(
        text, width=WIDTH, initial_indent=indent,
        subsequent_indent=indent + hang, break_long_words=False,
        break_on_hyphens=False)


def _section(key: str, value: str | dict[str, str],
             indent: str) -> list[str]:
    # Lay out one section.
    out = ["", f"{indent}{key.title()}:"]
    inner = f"{indent}    "
    if isinstance(value, str):
        return out + _wrap(value, inner)
    for name, text in value.items():
        out.extend(_wrap(f"{name}: {text}", inner, "    "))
    return out


def _summary(text: str, indent: str) -> str:
    # Lay out the opening line, which must fit.
    wrapped = _wrap(text, indent)
    first = indent + QUOTES + wrapped[0].removeprefix(indent)
    if len(wrapped) > 1 or len(first) > WIDTH:
        message = f"summary too long: {text}"
        raise common.FixerError(message)
    return first


def _render(entry: dict[str, object], indent: str) -> list[str]:
    # Lay out a whole docstring.
    out = [_summary(entry["summary"], indent)]
    for part in filter(None, entry.get("body", "").split("\n\n")):
        out.extend(["", *_wrap(part, indent)])
    for key in filter(entry.get, SECTIONS):
        out.extend(_section(key, entry[key], indent))
    if len(out) == 1 and len(out[0]) + len(QUOTES) <= WIDTH:
        return [out[0] + QUOTES]
    return [*out, indent + QUOTES]


def _check(name: str, node: ast.AST, entry: dict[str, object]) -> None:
    # Refuse an entry that does not word what the function has.
    if not isinstance(node, common.FUNCTIONS) or not _public(name):
        return
    _check_wording(name, node, entry)


def _unworded(kind: str | None, entry: dict[str, object]) -> bool:
    # Say whether a result section is needed and has no wording.
    return bool(kind) and not entry.get(kind)


def _mismatches(wanted: list[str],
                worded: dict[str, str]) -> tuple[list[str], list[str]]:
    # `*args` may be worded with or without its stars.
    named = [item.lstrip("*") for item in worded]
    missing = [item for item in wanted if item not in named]
    extra = [item for item in worded if item.lstrip("*") not in wanted]
    return missing, extra


def _check_wording(name: str, node: ast.FunctionDef,
                   entry: dict[str, object]) -> None:
    # Compare the wording with the parameters and the result.
    worded = entry.get(ARGS, {})
    wanted = parameters(node)
    missing, extra = _mismatches(wanted, worded)
    kind = result_kind(node)
    unworded = _unworded(kind, entry)
    if missing or extra or unworded:
        message = (f"{name}: missing args {missing}, extra {extra}, "
                   f"needs {kind}")
        raise common.FixerError(message)


def _module_line(lines: list[str]) -> int:
    # Find where a new module docstring goes.
    at = 0
    while at < len(lines) and lines[at].startswith(HEADERS):
        at += 1
    return at


def _new_edit(node: ast.AST, block: list[str], lines: list[str]) -> _Edit:
    # Place a docstring where a definition has none.
    first = node.body[0]
    start = first.lineno
    if isinstance(first, DEFINITIONS) and first.decorator_list:
        start = first.decorator_list[0].lineno
    at = start - 1
    while lines[at - 1].lstrip().startswith("#"):
        at -= 1
    gap = [""] if isinstance(node, ast.ClassDef) else []
    return _Edit(at, at, block + gap)


def _indent(name: str, node: ast.AST) -> str:
    # Give the indent of a definition's docstring.
    if name == MODULE:
        return ""
    first = node.body[0]
    if first.lineno == node.lineno:
        message = f"{name}: body on the def line; run black first"
        raise common.FixerError(message)
    return " " * first.col_offset


def _edit_for(name: str, node: ast.AST, entry: dict[str, object],
              lines: list[str]) -> _Edit:
    # Work out the edit for one definition.
    _check(name, node, entry)
    first = node.body[0] if node.body else None
    block = _render(entry, _indent(name, node))
    if ast.get_docstring(node) is not None:
        return _Edit(first.lineno - 1, first.end_lineno, block)
    if name == MODULE:
        at = _module_line(lines)
        return _Edit(at, at, block)
    return _new_edit(node, block, lines)


def _without_docstrings(source: str) -> str:
    # Describe a source with every docstring taken out.
    tree = ast.parse(source)
    for _, node in definitions(tree):
        if ast.get_docstring(node) is not None:
            node.body = node.body[1:] or [ast.Pass()]
        elif not node.body:
            node.body = [ast.Pass()]
    return ast.dump(tree)


def apply_entries(source: str,
                  entries: dict[str, dict[str, object]]) -> str:
    """Write the docstrings that the entries word.

    Args:
        source: The source.
        entries: For each definition name, its summary and sections.

    Returns:
        The new source.

    Raises:
        FixerError: A name is unknown, wording is missing, or anything
            other than a docstring would differ.
    """
    lines = source.split(common.NEWLINE)
    found = dict(definitions(ast.parse(source)))
    unknown = [name for name in entries if name not in found]
    if unknown:
        message = f"no such definition: {', '.join(unknown)}"
        raise common.FixerError(message)
    edits = [_edit_for(name, found[name], entry, lines)
             for name, entry in entries.items()]
    for edit in sorted(edits, key=lambda item: item[:2], reverse=True):
        lines[edit.start: edit.end] = edit.block
    result = common.NEWLINE.join(lines)
    if _without_docstrings(source) != _without_docstrings(result):
        message = "something other than a docstring differs"
        raise common.FixerError(message)
    return result
