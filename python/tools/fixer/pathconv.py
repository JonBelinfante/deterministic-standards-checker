#!/usr/bin/env python3
# python-kind: script
"""Turn `os.path` calls into pathlib where they agree (IDIOM-003).

Usage:
    python3.12 -B -m tools.fixer.pathconv FILE...

Meant for tests. Converted: join; exists, isfile and isdir of a join;
dirname of a join or of abspath(__file__); abspath(__file__); basename
of a name or join. Left: relpath, other abspath, and any join with "",
".", "./x", "x/" or "//". A tree comparison cannot prove this: run the
tests afterwards, then `pyfix fix`.

Exit codes:
    0  every file was handled.
    2  the arguments were not valid.
"""

import argparse
import ast
from collections.abc import Sequence
import itertools
import sys

from tools.fixer import common

EXIT_OK = 0
METHODS = {"exists": "exists", "isfile": "is_file", "isdir": "is_dir"}
UNSAFE_TEXTS = ("", ".")
PATH = "Path"
IMPORT = "from pathlib import Path"
OS_IMPORTS = (["os"], ["os.path"])


def _kind(node: ast.AST) -> str | None:
    # Name the `os.path` function of a call without keywords.
    if not isinstance(node, ast.Call) or node.keywords:
        return None
    function = node.func
    if not isinstance(function, ast.Attribute):
        return None
    if ast.unparse(function.value) != "os.path":
        return None
    return function.attr


def _unsafe(node: ast.expr) -> bool:
    # Say whether a part would join differently with pathlib.
    if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
        return False
    text = node.value
    return (text in UNSAFE_TEXTS or text.startswith("./")
            or text.endswith("/") or "//" in text)


def _safe_join(node: ast.AST) -> bool:
    # Say whether a join can be written as a Path.
    if _kind(node) != "join" or not node.args:
        return False
    return not any(_unsafe(part) for part in node.args)


def _long_join(node: ast.AST) -> bool:
    # Say whether a safe join has at least two parts.
    return _safe_join(node) and len(node.args) > 1


def _own_file(node: ast.AST) -> bool:
    # Say whether a call is `abspath(__file__)`.
    return _kind(node) == "abspath" and ast.unparse(
        node.args[0]) == "__file__"


def _parent_base(node: ast.AST) -> bool:
    # Say whether a dirname can be written as `.parent`.
    if _kind(node) != "dirname" or len(node.args) != 1:
        return False
    inner = node.args[0]
    return _own_file(inner) or _long_join(inner) or _parent_base(inner)


class _Source:
    # Rewrite the convertible calls of one source.

    def __init__(self, text: str) -> None:
        # Index the bytes of the source by line.
        self._data = text.encode()
        lengths = (len(line) + 1 for line in self._data.split(b"\n"))
        self._starts = list(itertools.accumulate(lengths, initial=0))
        self._count = 0

    def _span(self, node: ast.expr) -> tuple[int, int]:
        # Give the byte range of a node.
        return (self._starts[node.lineno - 1] + node.col_offset,
                self._starts[node.end_lineno - 1] + node.end_col_offset)

    def _text(self, start: int, end: int) -> str:
        # Give the source between two byte places.
        return self._data[start:end].decode()

    def _joined(self, node: ast.expr, *, as_path: bool) -> str | None:
        # Convert the calls whose result is a path.
        if _safe_join(node):
            parts = ", ".join(self._render(part, as_path=True)
                              for part in node.args)
            text = f"{PATH}({parts})"
        elif _own_file(node):
            text = f"{PATH}(__file__).absolute()"
        elif _parent_base(node):
            inner = self._convert(node.args[0], as_path=True)
            text = f"{inner}.parent"
        else:
            return None
        return text if as_path else f"str({text})"

    def _asked(self, node: ast.expr) -> str | None:
        # Convert the calls that ask something about a path.
        kind = _kind(node)
        if kind in METHODS and _long_join(node.args[0]):
            inner = self._convert(node.args[0], as_path=True)
            return f"{inner}.{METHODS[kind]}()"
        return self._named(node.args[0]) if kind == "basename" else None

    def _named(self, inner: ast.expr) -> str | None:
        # Write a basename as the name of a Path.
        if _safe_join(inner):
            return f"{self._convert(inner, as_path=True)}.name"
        if isinstance(inner, (ast.Name, ast.Attribute)):
            return f"{PATH}({ast.unparse(inner)}).name"
        return None

    def _convert(self, node: ast.expr, *, as_path: bool) -> str | None:
        # Give the new text for a convertible call, or none.
        joined = self._joined(node, as_path=as_path)
        return joined if joined is not None else self._asked(node)

    def _render(self, node: ast.expr, *, as_path: bool = False) -> str:
        # Write a node, converting what is convertible inside it.
        new = self._convert(node, as_path=as_path)
        if new is not None:
            self._count += 1
            return new
        start, end = self._span(node)
        if isinstance(node, ast.JoinedStr):
            return self._text(start, end)
        return self._splice(node, start, end)

    def _splice(self, node: ast.AST, start: int, end: int) -> str:
        # Rewrite the calls below a node within its byte range.
        out: list[str] = []
        at = start
        for call in self._outer(node):
            first, last = self._span(call)
            out.extend((self._text(at, first), self._render(call)))
            at = last
        return "".join(out) + self._text(at, end)

    def _convertible(self, node: ast.AST) -> bool:
        # Say whether a call converts, without counting it.
        if not isinstance(node, ast.Call):
            return False
        before = self._count
        yes = self._convert(node, as_path=False) is not None
        self._count = before
        return yes

    def _outer(self, node: ast.AST) -> list[ast.expr]:
        # Find the outermost convertible calls below a node.
        found: list[ast.expr] = []
        stack = list(ast.iter_child_nodes(node))
        while stack:
            child = stack.pop()
            if isinstance(child, ast.JoinedStr):
                continue
            if self._convertible(child):
                found.append(child)
            else:
                stack.extend(ast.iter_child_nodes(child))
        return sorted(found, key=self._span)

    def converted(self) -> tuple[str, int]:
        """Rewrite the whole source.

        Returns:
            The new source and the number of calls changed.
        """
        tree = ast.parse(self._data.decode())
        new = self._splice(tree, 0, len(self._data))
        return new, self._count


def _module_of(node: ast.Import | ast.ImportFrom) -> str:
    # Give the module name that an import is sorted by.
    if isinstance(node, ast.ImportFrom):
        return node.module or ""
    return node.names[0].name


def _standard(node: ast.Import | ast.ImportFrom) -> bool:
    # Say whether an import is of the standard library.
    return _module_of(node).split(".")[0] in sys.stdlib_module_names


def _import_line(tree: ast.Module) -> int:
    # Find where the pathlib import goes.
    every = [node for node in tree.body
             if isinstance(node, (ast.Import, ast.ImportFrom))]
    imports = [node for node in every if _module_of(node) != "__future__"]
    standard = list(filter(_standard, imports))
    return _line_among(imports, standard)


def _line_among(imports: list[ast.stmt], standard: list[ast.stmt]) -> int:
    # Keep the standard library imports sorted by module.
    later = [node for node in standard
             if _module_of(node).lower() > "pathlib"]
    if later:
        return later[0].lineno - 1
    if standard:
        return standard[-1].end_lineno
    return imports[0].lineno - 1 if imports else 0


def _imports_path(tree: ast.Module) -> bool:
    # Say whether the module already has the name Path.
    aliases = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            aliases.extend(node.names)
    return any((alias.asname or alias.name) == PATH for alias in aliases)


def _only_os(node: ast.stmt) -> bool:
    # Say whether a statement imports nothing but `os`.
    if not isinstance(node, ast.Import):
        return False
    return [alias.name for alias in node.names] in OS_IMPORTS


def _fix_imports(text: str) -> str:
    # Import Path, and drop an `os` import that is no longer used.
    lines = text.split(common.NEWLINE)
    tree = ast.parse(text)
    if not _imports_path(tree):
        lines.insert(_import_line(tree), IMPORT)
    tree = ast.parse(common.NEWLINE.join(lines))
    used = any(isinstance(node, ast.Name) and node.id == "os"
               for node in ast.walk(tree))
    unused = [] if used else list(filter(_only_os, tree.body))
    for node in reversed(unused):
        del lines[node.lineno - 1]
    return common.NEWLINE.join(lines)


def _defines_other_path(node: ast.AST) -> bool:
    # Say whether a node gives `Path` another meaning.
    if isinstance(node, ast.ImportFrom) and node.module != "pathlib":
        return any((alias.asname or alias.name) == PATH
                   for alias in node.names)
    if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
        return node.name == PATH
    if isinstance(node, ast.Name):
        return node.id == PATH and isinstance(node.ctx, ast.Store)
    return False


def _convert_file(path: str) -> int:
    # Convert one file and say how many calls changed.
    text = common.read(path)
    if any(_defines_other_path(node) for node in ast.walk(ast.parse(text))):
        print("left (another Path):", path)
        return 0
    new, count = _Source(text).converted()
    if not count:
        return 0
    new = _fix_imports(new)
    ast.parse(new)
    common.write(path, new)
    return count


def main(argv: Sequence[str] | None = None) -> int:
    """Convert each file.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="pathconv")
    parser.add_argument("files", nargs="+")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    counts = [_convert_file(path) for path in arguments.files]
    done = sum(1 for count in counts if count)
    print(sum(counts), "calls converted in", done, "files")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
