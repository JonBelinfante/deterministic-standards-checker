# python-kind: library
"""Read, compare and format Python source for the fixers."""

__all__ = [
    "ENCODING",
    "FUNCTIONS",
    "NEWLINE",
    "FixerError",
    "absolute_module",
    "bound_name",
    "comment_words",
    "docstring_nodes",
    "read",
    "run",
    "run_black",
    "scopes",
    "shape",
    "tokens",
    "walk_scope",
    "write",
]

import ast
from collections.abc import Iterator, Sequence
import io
from pathlib import Path
import shutil
import subprocess
import tokenize

ENCODING = "utf-8"
NEWLINE = "\n"
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
DEFINITIONS = (*FUNCTIONS, ast.ClassDef)
# Imports are resolved from the innermost of these folders.
PACKAGE_ROOTS = ("bash", "docker", "docker-compose", "python")
BLACK_ARGUMENTS = ("-q", "-l", "79", "-t", "py39", "-C", "-")
SECONDS = 120


class FixerError(Exception):
    """A fixer cannot go on."""


def read(path: str) -> str:
    """Read a source file.

    Args:
        path: The file.

    Returns:
        Its text.
    """
    return Path(path).read_text(encoding=ENCODING)


def write(path: str, text: str) -> None:
    """Write a source file.

    Args:
        path: The file.
        text: The new text.
    """
    Path(path).write_text(text, encoding=ENCODING)


def run(command: Sequence[str], *,
        text: str = "") -> subprocess.CompletedProcess[str]:
    """Run a command and keep what it prints.

    Args:
        command: The command and its arguments.
        text: What to send to its standard input.

    Returns:
        The finished process, whatever its exit code.
    """
    return subprocess.run(
        list(command), input=text, capture_output=True, text=True,
        check=False, timeout=SECONDS,
    )


def run_black(source: str) -> str:
    """Format a source text with black, found on PATH.

    Args:
        source: The source.

    Returns:
        The formatted source.

    Raises:
        FixerError: black is not on PATH, or it failed.
    """
    black = shutil.which("black")
    if black is None:
        message = "black is not on PATH: see tools/fixer/README.md"
        raise FixerError(message)
    done = run((black, *BLACK_ARGUMENTS), text=source)
    if done.returncode != 0:
        message = f"black failed: {done.stderr.strip()}"
        raise FixerError(message)
    return done.stdout


def tokens(source: str) -> list[tokenize.TokenInfo]:
    """Split a source text into tokens.

    Args:
        source: The source.

    Returns:
        The tokens.
    """
    return list(tokenize.generate_tokens(io.StringIO(source).readline))


def comment_words(source: str) -> list[str]:
    """List the words of the comments, leaving out the kind line.

    Args:
        source: The source.

    Returns:
        The words, in order.
    """
    words: list[str] = []
    for token in tokens(source):
        comment = token.type == tokenize.COMMENT
        if comment and "python-kind" not in token.string:
            words.extend(token.string.lstrip("#").split())
    return words


def _docstring_of(node: ast.AST) -> ast.Constant | None:
    # Give the docstring node of a definition, if it has one.
    if not isinstance(node, (ast.Module, *DEFINITIONS)) or not node.body:
        return None
    first = node.body[0]
    if not isinstance(first, ast.Expr):
        return None
    value = first.value
    if isinstance(value, ast.Constant) and isinstance(value.value, str):
        return value
    return None


def docstring_nodes(tree: ast.Module) -> Iterator[ast.Constant]:
    """Find the docstring of every module, class and function.

    Args:
        tree: The parsed file.

    Yields:
        Each docstring node.
    """
    for node in ast.walk(tree):
        found = _docstring_of(node)
        if found is not None:
            yield found


def absolute_module(path: str, level: int, module: str | None) -> str:
    """Name the module that a relative import means.

    Args:
        path: The file that holds the import.
        level: The number of leading dots.
        module: The text after the dots, if any.

    Returns:
        The absolute module name.

    Raises:
        FixerError: The file is under no known package root.
    """
    parts = list(Path(path).resolve().with_suffix("").parts)
    tops = [index for index, part in enumerate(parts[:-1])
            if part in PACKAGE_ROOTS]
    if not tops:
        message = f"{path} is under none of {', '.join(PACKAGE_ROOTS)}"
        raise FixerError(message)
    inside = parts[max(tops) + 1:]
    base = inside[: len(inside) - level]
    return ".".join(base + ([module] if module else []))


def shape(path: str, source: str) -> str:
    """Describe what a source means, whatever its layout.

    Relative imports count as the absolute ones they mean, and the
    spacing inside docstrings does not count.

    Args:
        path: The file.
        source: Its text.

    Returns:
        A dump of the syntax tree.
    """
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level:
            node.module = absolute_module(path, node.level, node.module)
            node.level = 0
    for node in docstring_nodes(tree):
        node.value = " ".join(node.value.split())
    return ast.dump(tree)


def _functions(node: ast.AST, prefix: str) -> Iterator[tuple[str, ast.AST]]:
    # Name each function below a node, through classes only.
    for child in ast.iter_child_nodes(node):
        if isinstance(child, FUNCTIONS):
            yield prefix + child.name, child
        elif isinstance(child, ast.ClassDef):
            yield from _functions(child, f"{prefix}{child.name}.")


def scopes(tree: ast.Module) -> Iterator[tuple[str, ast.AST]]:
    """Name the module and each outer function or method.

    Args:
        tree: The parsed file.

    Yields:
        The dotted name, or "<module>", and the node.
    """
    yield "<module>", tree
    yield from _functions(tree, "")


def walk_scope(scope: ast.AST) -> Iterator[ast.AST]:
    """Walk the nodes of one scope.

    The module scope stops at functions and classes. A function scope
    holds everything inside it.

    Args:
        scope: A node that `scopes` gave.

    Yields:
        Each node.
    """
    if not isinstance(scope, ast.Module):
        yield from ast.walk(scope)
        return
    stack: list[ast.AST] = list(scope.body)
    while stack:
        node = stack.pop()
        if not isinstance(node, DEFINITIONS):
            yield node
            stack.extend(ast.iter_child_nodes(node))


def bound_name(node: ast.AST) -> str | None:
    """Give the name that a node mentions, if it is one that can bind.

    Args:
        node: Any node.

    Returns:
        The name of a name, argument or exception handler, or None.
    """
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.arg):
        return node.arg
    if isinstance(node, ast.ExceptHandler):
        return node.name
    return None
