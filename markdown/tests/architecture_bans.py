# python-kind: library
"""What no module of the checker may do, whatever it imports.

These are the bans of design 4.5 on calls, attributes and methods, read
from a syntax tree. `tests/test_architecture.py` holds the table of
allowed imports and runs these on every module.
"""

__all__ = ["problems"]

import ast
from collections.abc import Callable, Iterable

COMPILE = "compile"

CLOCK_ATTRIBUTES = {
    "monotonic", "monotonic_ns", "perf_counter", "perf_counter_ns", "time_ns"
}
CLOCK_MODULE = "deadline"

BANNED_CALLS = {
    "eval",
    "exec",
    COMPILE,
    "__import__",
    "float",
    "globals",
    "locals",
    "vars",
    "breakpoint",
    "input",
}
BANNED_ATTRIBUTES = {"system", "popen", "environ", "getenv", "gethostname"}
FILE_CALLS = {
    "open", "read_text", "read_bytes", "write_text", "write_bytes", "get_data"
}
FILE_MODULES = {"sources", "catalogue"}

# What `syntax/` may take from `re`. Every other function of `re` takes
# a pattern as text and would need its own flag.
RE_NAMES = {COMPILE, "Pattern", "Match", "ASCII", "DOTALL", "VERBOSE"}

TEXT_MODULES = {"sources", "standard", "outline"}
TEXT_PACKAGES = {"syntax", "rules"}
UNICODE_METHODS = {
    "splitlines",
    "casefold",
    "lower",
    "upper",
    "isspace",
    "isalpha",
    "isalnum",
    "isdigit",
    "isdecimal",
    "isnumeric",
    "isprintable",
    "title",
    "swapcase",
    "capitalize",
}
WHITE_SPACE_METHODS = {"split", "strip", "lstrip", "rstrip"}

RE = "re"

type Check = Callable[[str, ast.AST], list[str]]


def _call(module: str, node: ast.AST) -> list[str]:
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)):
        return []
    name = node.func.id
    return [f"calls {name}"] if name in BANNED_CALLS else []


def _attribute(module: str, node: ast.AST) -> list[str]:
    if not isinstance(node, ast.Attribute):
        return []
    if node.attr in BANNED_ATTRIBUTES:
        return [f"uses {node.attr}"]
    if node.attr in CLOCK_ATTRIBUTES and module != CLOCK_MODULE:
        return [f"uses {node.attr}, a clock"]
    return []


def _float(module: str, node: ast.AST) -> list[str]:
    if isinstance(node, ast.Constant) and isinstance(node.value, float):
        return ["has a float"]
    return []


def _used_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return ""


def _file(module: str, node: ast.AST) -> list[str]:
    name = _used_name(node)
    if name in FILE_CALLS and module not in FILE_MODULES:
        return [f"reads or writes a file with {name}"]
    return []


def _is_re(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == RE
    )


def _has_ascii(flags: ast.AST) -> bool:
    if isinstance(flags, ast.BinOp) and isinstance(flags.op, ast.BitOr):
        return _has_ascii(flags.left) or _has_ascii(flags.right)
    return _is_re(flags) and flags.attr == "ASCII"


def _flags(call: ast.Call) -> list[ast.AST]:
    named = [word.value for word in call.keywords if word.arg == "flags"]
    return call.args[1:2] + named


def _compile(module: str, node: ast.AST) -> list[str]:
    if not (isinstance(node, ast.Call) and _is_re(node.func)):
        return []
    if node.func.attr != COMPILE or any(map(_has_ascii, _flags(node))):
        return []
    return ["calls re.compile without re.ASCII"]


def _re_name(module: str, node: ast.AST) -> list[str]:
    if _is_re(node) and node.attr not in RE_NAMES:
        return [f"uses re.{node.attr}"]
    return []


def _re_import(module: str, node: ast.AST) -> list[str]:
    if isinstance(node, ast.ImportFrom) and node.module == RE:
        return ["imports names out of re"]
    if isinstance(node, ast.Import) and any(
        alias.name == RE and alias.asname for alias in node.names
    ):
        return ["imports re under another name"]
    return []


def _is_none(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and node.value is None


def _separators(call: ast.Call) -> list[ast.AST]:
    named = [
        word.value for word in call.keywords if word.arg in ("sep", "chars")
    ]
    # `str.split(line)` has the string itself as its first argument.
    unbound = _used_name(call.func.value) == "str"
    given = call.args[1:2] if unbound else call.args[:1]
    return [value for value in given + named if not _is_none(value)]


def _method_call(module: str, node: ast.AST) -> list[str]:
    if not isinstance(node, ast.Call):
        return []
    if not isinstance(node.func, ast.Attribute):
        return []
    name = node.func.attr
    bare = name in WHITE_SPACE_METHODS and not _separators(node)
    use = f"calls {name} with no argument" if bare else ""
    if name in UNICODE_METHODS:
        use = f"calls {name}"
    return [use] if use else []


def _banned_reference(value: ast.AST) -> bool:
    banned = UNICODE_METHODS | WHITE_SPACE_METHODS
    return (
        isinstance(value, ast.Attribute)
        and _used_name(value.value) == "str"
        and value.attr in banned
    )


def _method_reference(module: str, node: ast.AST) -> list[str]:
    # `map(str.lower, lines)` calls the method with no call of it here.
    if not isinstance(node, ast.Call):
        return []
    given = node.args + [word.value for word in node.keywords]
    return [
        f"passes str.{value.attr}"
        for value in filter(_banned_reference, given)
    ]


EVERYWHERE: tuple[Check, ...] = (_call, _attribute, _float, _file)
PARSER: tuple[Check, ...] = (_compile, _re_name, _re_import)
TEXT: tuple[Check, ...] = (_method_call, _method_reference)


def _checks(module: str) -> Iterable[Check]:
    package = module.split(".")[0]
    checks = EVERYWHERE
    if package == "syntax":
        checks += PARSER
    if module in TEXT_MODULES or package in TEXT_PACKAGES:
        checks += TEXT
    return checks


def problems(module: str, tree: ast.AST) -> list[str]:
    """List the banned uses in one module.

    Args:
        module: The name of the module inside the package, such as
            `syntax.tree`. Some bans hold only in some modules.
        tree: The syntax tree of the module.

    Returns:
        A line for each banned use, which names the module and the use.
        Empty when there is none.
    """
    checks = _checks(module)
    found: list[str] = []
    for node in ast.walk(tree):
        for check in checks:
            found += check(module, node)
    return [f"{module} {use}" for use in found]
