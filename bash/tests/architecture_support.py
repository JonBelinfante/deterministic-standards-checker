# python-kind: library
"""Read the modules of the package, for the structure tests."""
from __future__ import annotations

__all__ = [
    "BANNED_MODULES",
    "BANNED_NAMES",
    "BANNED_ATTRIBUTES",
    "modules",
    "parse",
    "queries_the_machine",
    "names_a_constant",
    "imports",
    "module_imports",
]

import ast
import os
from pathlib import Path
from typing import Iterator

from tests.helpers import ROOT


DOT = "."

PACKAGE = str(Path(ROOT, "bashcheck"))

# Nothing that reads the clock, the network, the machine, other
# processes or randomness (PRD section 10).
BANNED_MODULES = {
    "time",
    "datetime",
    "random",
    "secrets",
    "socket",
    "ssl",
    "http",
    "urllib",
    "ftplib",
    "smtplib",
    "subprocess",
    "multiprocessing",
    "threading",
    "concurrent",
    "asyncio",
    "locale",
    "uuid",
    "platform",
    "getpass",
    "tempfile",
    "shutil",
    "glob",
    "ctypes",
    "signal",
    "pickle",
    "shelve",
    "sched",
    "gc",
    "importlib",
    "runpy",
    "code",
    "codeop",
}

BANNED_NAMES = {
    "eval",
    "exec",
    "compile",
    "__import__",
    "input",
    "float",
}  # float: no floating-point in a verdict

BANNED_ATTRIBUTES = {
    "environ",
    "getenv",
    "putenv",
    "getcwd",
    "chdir",
    "getlogin",
    "uname",
    "urandom",
    "system",
    "popen",
    "spawn",
    "fork",
    "kill",
    "listdir",
    "scandir",
    "walk",
    "glob",
    "expanduser",
    "expandvars",
}


def modules() -> Iterator[tuple[str, str]]:
    """Walk the modules of the checker.

    Yields:
        The name and path of each module.
    """
    for folder, _, names in sorted(os.walk(PACKAGE)):
        for name in sorted(names):
            if name.endswith(".py"):
                path = str(Path(folder, name))
                rel = str(Path(path).relative_to(ROOT))[:-3].replace(
                    os.sep, DOT
                )
                yield (
                    rel[: -len(".__init__")]
                    if rel.endswith(".__init__")
                    else rel
                ), path


def parse(path: str) -> ast.Module:
    """Parse one module into its syntax tree.

    Args:
        path: The file.

    Returns:
        The tree.
    """
    with open(path, encoding="utf-8") as handle:
        return ast.parse(handle.read(), path)


def resolved(package: str, node: ast.ImportFrom) -> str:
    """Name the module a `from` import names.

    The module that a `from` import names, with a relative one resolved
    against the package.

    Args:
        package: The importing package.
        node: The import.

    Returns:
        The module name.
    """
    if not node.level:
        return node.module or ""
    parts = package.split(DOT)
    parts = parts[: len(parts) - (node.level - 1)]
    return DOT.join(parts + ([node.module] if node.module else []))


def from_names(package: str, node: ast.ImportFrom) -> list[str]:
    """The dotted names that one `from` import brings in.

    Args:
        package: The importing package.
        node: The import.

    Returns:
        The dotted names.
    """
    base = resolved(package, node)
    if node.module is None:
        return [f"{base}.{alias.name}" for alias in node.names]
    return [base]


def queries_the_machine(node: ast.AST) -> bool:
    """Say whether a node asks about the machine.

    Args:
        node: A node of the tree.

    Returns:
        True or False.
    """
    return (
        isinstance(node, ast.Attribute)
        and node.attr in BANNED_ATTRIBUTES
        and isinstance(node.value, ast.Name)
        and node.value.id in {"os", "sys", "posix"}
    )


def names_a_constant(name: str) -> bool:
    """Say whether a name is that of a constant.

    Args:
        name: The name.

    Returns:
        True or False.
    """
    return (
        name == "__all__"
        or name.isupper()
        or name.startswith("_")
        and name[1:].isupper()
    )


def imports(module: str, path: str, tree: ast.Module) -> list[str]:
    """Name what a module imports, relative imports resolved.

    The dotted names this module imports, with relative imports
    resolved.

    Args:
        module: The module name.
        path: Its file.
        tree: Its syntax tree.

    Returns:
        The dotted names.
    """
    is_package = Path(path).name == "__init__.py"
    package = (
        module if is_package or DOT not in module else module.rsplit(DOT, 1)[0]
    )
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            found += from_names(package, node)
    return found


def module_imports() -> Iterator[tuple[str, str]]:
    """Walk every name that every module imports.

    Yields:
        The module name and one imported name.
    """
    for module, path in modules():
        for name in imports(module, path, parse(path)):
            yield module, name
