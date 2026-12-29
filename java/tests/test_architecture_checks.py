# python-kind: test
"""The checks of design 4.5 on the source of one module (C-6)."""

import ast
from pathlib import Path

from tests.test_architecture_table import (
    BANNED_ATTRIBUTES,
    BANNED_CALLS,
    BANNED_IMPORTS,
    BARE_METHODS,
    BASE_NAMES,
    CHECKER,
    CLOCK_ATTRIBUTES,
    CLOCK_IMPORTS,
    FAMILY_CHECKER,
    FAMILY_STDLIB,
    FILE_ATTRIBUTES,
    FILE_MODULES,
    FILE_NAMES,
    PACKAGE,
    REGEX_FUNCTIONS,
    STDLIB,
    TEXT_MODULES,
    UNICODE_METHODS,
)

ROOT = Path(__file__).resolve().parent.parent / PACKAGE


def is_family(name: str) -> bool:
    """Say whether a path is a rule module with no row of its own.

    Args:
        name: The path of the module inside the package.

    Returns:
        True for a rule module that is not the base or the registry.
    """
    return name.startswith("rules/") and name.split("/")[-1] not in BASE_NAMES


def reads_text(name: str) -> bool:
    """Say whether a module reads a file's text, so the bans apply.

    Args:
        name: The path of the module inside the package.

    Returns:
        True when the Unicode-data methods are banned in the module.
    """
    return name.startswith(("syntax/", "rules/")) or name in TEXT_MODULES


def _exists(dotted: str) -> bool:
    base = ROOT.joinpath(*dotted.split("."))
    return base.with_suffix(".py").is_file() or base.is_dir()


def _resolve(node: ast.ImportFrom) -> list[str]:
    module = node.module or ""
    found = []
    for alias in node.names:
        parts = module.split(".")[1:] + [alias.name]
        is_module = module.startswith(PACKAGE) and _exists(".".join(parts))
        found.append(f"{module}.{alias.name}" if is_module else module)
    return found


def _imported(tree: ast.AST) -> list[str]:
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level:
            found.append("." * node.level)
        elif isinstance(node, ast.ImportFrom):
            found += _resolve(node)
    return found


def covered(target: str, allowed: tuple[str, ...]) -> bool:
    """Say whether a module is in an allowed entry or below one.

    Args:
        target: The dotted name of the module.
        allowed: The entries of a row.

    Returns:
        True when an entry is the module or a package above it.
    """
    return any(
        target == entry or target.startswith(f"{entry}.") for entry in allowed
    )


def _import_problem(name: str, target: str, checker, stdlib) -> list[str]:
    parts = target.split(".")
    is_checker = parts[0] == PACKAGE
    if target.startswith("."):
        return [f"{name}: a relative import"]
    inside = ".".join(parts[1:]) if is_checker else target
    allowed = covered(inside, tuple(checker if is_checker else stdlib))
    return [] if allowed else [f"{name}: imports {target}, not in its row"]


def _import_problems(name: str, tree: ast.AST) -> list[str]:
    family = is_family(name)
    checker = FAMILY_CHECKER if family else CHECKER.get(name)
    stdlib = FAMILY_STDLIB if family else STDLIB.get(name)
    if checker is None or stdlib is None:
        return [f"{name}: a module that is not in the table"]
    problems = []
    for target in _imported(tree):
        problems += _import_problem(name, target, checker, stdlib)
    return problems


def _banned_import_problems(name: str, tree: ast.AST) -> list[str]:
    problems = []
    for target in _imported(tree):
        top = target.split(".")[0]
        if top in BANNED_IMPORTS:
            problems.append(f"{name}: imports {top}, banned in the package")
        if top == "re" and not name.startswith("syntax/"):
            problems.append(f"{name}: imports re outside syntax/")
        if top in CLOCK_IMPORTS and name != "deadline.py":
            problems.append(f"{name}: imports {top}, a clock outside deadline")
    return problems


def _call_name(node: ast.Call) -> str:
    return node.func.id if isinstance(node.func, ast.Name) else ""


def _name_problems(name: str, node: ast.AST) -> list[str]:
    where = f"{name}:{getattr(node, 'lineno', 0)}"
    found = []
    if isinstance(node, ast.Call) and _call_name(node) in BANNED_CALLS:
        found.append(f"{where}: calls {_call_name(node)}")
    if isinstance(node, ast.Name) and node.id == "float":
        found.append(f"{where}: uses float")
    if isinstance(node, ast.Constant) and isinstance(node.value, float):
        found.append(f"{where}: a float literal")
    return found


def _attribute_problems(name: str, node: ast.AST) -> list[str]:
    if not isinstance(node, ast.Attribute):
        return []
    where = f"{name}:{node.lineno}"
    found = []
    if node.attr in BANNED_ATTRIBUTES:
        found.append(f"{where}: uses .{node.attr}")
    if node.attr in CLOCK_ATTRIBUTES and name != "deadline.py":
        found.append(f"{where}: a clock, .{node.attr}")
    if node.attr in FILE_ATTRIBUTES and name not in FILE_MODULES:
        found.append(f"{where}: file access, .{node.attr}")
    return found


def _file_problems(name: str, node: ast.AST) -> list[str]:
    is_open = isinstance(node, ast.Call) and _call_name(node) in FILE_NAMES
    if is_open and name not in FILE_MODULES:
        return [f"{name}:{node.lineno}: file access, open"]
    return []


def _is_none(arg: ast.expr) -> bool:
    return isinstance(arg, ast.Constant) and arg.value is None


def _bare(node: ast.Call) -> bool:
    return not node.keywords and all(_is_none(arg) for arg in node.args)


def _method_problems(name: str, node: ast.AST) -> list[str]:
    banned = isinstance(node, ast.Attribute) and node.attr in UNICODE_METHODS
    if reads_text(name) and banned:
        return [f"{name}:{node.lineno}: .{node.attr} reads Unicode data"]
    return []


def _bare_problems(name: str, node: ast.AST) -> list[str]:
    if not reads_text(name) or not isinstance(node, ast.Call):
        return []
    func = node.func
    is_bare = isinstance(func, ast.Attribute) and func.attr in BARE_METHODS
    if is_bare and _bare(node):
        return [f"{name}:{node.lineno}: .{func.attr}() with no argument"]
    return []


def _is_re_member(node: ast.AST, names) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr in names
        and isinstance(node.value, ast.Name)
        and node.value.id == "re"
    )


def _has_ascii(node: ast.Call) -> bool:
    parts = list(node.args) + [keyword.value for keyword in node.keywords]
    for part in parts:
        if any(_is_re_member(item, {"ASCII"}) for item in ast.walk(part)):
            return True
    return False


def _regex_problems(name: str, node: ast.AST) -> list[str]:
    if not isinstance(node, ast.Call):
        return []
    if _is_re_member(node.func, REGEX_FUNCTIONS) and not _has_ascii(node):
        return [f"{name}:{node.lineno}: re.{node.func.attr} without re.ASCII"]
    return []


CHECKS = (
    _name_problems,
    _attribute_problems,
    _file_problems,
    _method_problems,
    _bare_problems,
    _regex_problems,
)


def violations(name: str, source: bytes) -> list[str]:
    """List every way a module breaks design 4.5.

    Args:
        name: The path of the module inside the package.
        source: The bytes of the module.

    Returns:
        One line for each break, with the name and the line number.
    """
    tree = ast.parse(source)
    found = _import_problems(name, tree) + _banned_import_problems(name, tree)
    for node in ast.walk(tree):
        for check in CHECKS:
            found += check(name, node)
    return found


def sources() -> dict[str, bytes]:
    """Read every module of the package.

    Returns:
        The bytes of each module, by its path inside the package.
    """
    return {
        path.relative_to(ROOT).as_posix(): path.read_bytes()
        for path in sorted(ROOT.rglob("*.py"))
    }
