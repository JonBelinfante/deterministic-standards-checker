# python-kind: test
"""Test the structure: what each module may depend on and use.

The structure, enforced: what each module may depend on, and what the
checker may never use.

Separation of concerns and determinism are requirements (PRD section 10,
CLAUDE.md), so they are tested rather than hoped for. Every module under
bashcheck/ is read as source and checked.
"""
import ast
import os
from pathlib import Path
import unittest

from tests.helpers import ROOT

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
# The one place that may read a clock: the per-file time limit (decision
# 015, PRD section 10 as amended in v1.4).
MAY_USE_CLOCK = {"bashcheck.deadline"}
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

# Which parts of the checker each part may import. A part may always
# import itself.
ALLOWED = {
    "bashcheck.version": set(),
    "bashcheck.config": set(),
    "bashcheck.catalogue": set(),
    "bashcheck.verdict": set(),
    "bashcheck.deadline": set(),
    "bashcheck.trail": {"bashcheck.verdict"},
    "bashcheck.describe": {"bashcheck.version", "bashcheck.catalogue"},
    "bashcheck.outline": set(),
    "bashcheck.layout": {"bashcheck.outline"},
    "bashcheck.commands": {"bashcheck.outline"},
    "bashcheck.names": set(),
    "bashcheck.libraries": {
        "bashcheck.commands",
        "bashcheck.outline",
        "bashcheck.statements",
    },
    "bashcheck.effects": {
        "bashcheck.commands",
        "bashcheck.names",
        "bashcheck.outline",
    },
    "bashcheck.sources": {"bashcheck.outline", "bashcheck.layout"},
    "bashcheck.canonical": set(),
    "bashcheck.header": {"bashcheck.outline", "bashcheck.sources"},
    "bashcheck.blocks": {
        "bashcheck.canonical",
        "bashcheck.outline",
        "bashcheck.sources",
    },
    "bashcheck.options": {"bashcheck.outline"},
    "bashcheck.statements": {"bashcheck.commands", "bashcheck.outline"},
    "bashcheck.tables": set(),
    "bashcheck.writes": {
        "bashcheck.commands",
        "bashcheck.outline",
        "bashcheck.statements",
    },
    "bashcheck.spacing": set(),
    "bashcheck.cstylefor": {"bashcheck.sources", "bashcheck.spacing"},
    "bashcheck.environment": {
        "bashcheck.outline",
        "bashcheck.sources",
        "bashcheck.statements",
    },
    "bashcheck.calls": {"bashcheck.commands", "bashcheck.outline"},
    "bashcheck.externals": {
        "bashcheck.commands",
        "bashcheck.libraries",
        "bashcheck.outline",
        "bashcheck.tables",
    },
    "bashcheck.tier": {
        "bashcheck.blocks",
        "bashcheck.commands",
        "bashcheck.header",
        "bashcheck.libraries",
        "bashcheck.options",
        "bashcheck.outline",
        "bashcheck.sources",
    },
    "bashcheck.rules.base": {
        "bashcheck.commands",
        "bashcheck.config",
        "bashcheck.externals",
        "bashcheck.outline",
        "bashcheck.sources",
    },
    "bashcheck.rules.registry": {"bashcheck.rules"},
    "bashcheck.orchestrator": {
        "bashcheck.version",
        "bashcheck.catalogue",
        "bashcheck.config",
        "bashcheck.deadline",
        "bashcheck.rules.base",
        "bashcheck.sources",
        "bashcheck.tier",
        "bashcheck.verdict",
    },
    "bashcheck.cli": {
        "bashcheck.config",
        "bashcheck.version",
        "bashcheck.catalogue",
        "bashcheck.describe",
        "bashcheck.orchestrator",
        "bashcheck.rules.registry",
        "bashcheck.sources",
        "bashcheck.trail",
    },
    "bashcheck.__main__": {"bashcheck.cli"},
}
RULE_FAMILY_MAY_IMPORT = {
    "bashcheck.rules.base",
    "bashcheck.config",
    "bashcheck.sources",
    "bashcheck.outline",
    "bashcheck.layout",
    "bashcheck.commands",
    "bashcheck.header",
    "bashcheck.blocks",
    "bashcheck.options",
    "bashcheck.statements",
    "bashcheck.tables",
    "bashcheck.externals",
    "bashcheck.calls",
    "bashcheck.tier",
    "bashcheck.environment",
    "bashcheck.cstylefor",
    "bashcheck.tier",
    "bashcheck.names",
    "bashcheck.effects",
    "bashcheck.libraries",
    "bashcheck.writes",
    "bashcheck.spacing",
}
# The only parts that hash bytes: the input file, the rule data and the
# trail (decision 017). Hashing is deterministic and has no I/O, but a
# rule has no business with it.
MAY_HASH = {"bashcheck.sources", "bashcheck.catalogue", "bashcheck.trail"}
# Only these may touch the file system, and only to read a file they
# were told to.
MAY_OPEN_FILES = {"bashcheck.sources", "bashcheck.catalogue"}
MAY_USE_SYS = {"bashcheck.cli", "bashcheck.__main__"}


def modules():
    """Walk the modules of the checker.

    Yields:
        The name and path of each module.
    """
    for folder, _, names in sorted(os.walk(PACKAGE)):
        for name in sorted(names):
            if name.endswith(".py"):
                path = str(Path(folder, name))
                rel = str(Path(path).relative_to(ROOT))[:-3].replace(
                    os.sep, "."
                )
                yield (
                    rel[: -len(".__init__")]
                    if rel.endswith(".__init__")
                    else rel
                ), path


def parse(path):
    """Parse one module into its syntax tree.

    Args:
        path: The file.

    Returns:
        The tree.
    """
    with open(path, encoding="utf-8") as handle:
        return ast.parse(handle.read(), path)


def resolved(package, node):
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
    parts = package.split(".")
    parts = parts[: len(parts) - (node.level - 1)]
    return ".".join(parts + ([node.module] if node.module else []))


def from_names(package, node):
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


def queries_the_machine(node):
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


def names_a_constant(name):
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


def imports(module, path, tree):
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
        module if is_package or "." not in module else module.rsplit(".", 1)[0]
    )
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            found += from_names(package, node)
    return found


def _allowed_by_prefix(module):
    """Give what a module that is not listed by name may import.

    Args:
        module: The module name.

    Returns:
        The allowed names, or None for an unknown module.
    """
    allowed = None
    if module.startswith("bashcheck.outline"):
        allowed = {"bashcheck.outline"}
    elif module.startswith("bashcheck.rules."):
        shared = module.split("_")[0] + "_shared"
        allowed = RULE_FAMILY_MAY_IMPORT | {module, shared}
    return allowed


def allowed_for(module):
    """Give what a module may import.

    Args:
        module: The module name.

    Returns:
        The allowed names.
    """
    if module in ("bashcheck", "bashcheck.rules"):
        return {module}  # the packages themselves: no code of their own
    if module in ALLOWED:
        return ALLOWED[module] | {module}
    return _allowed_by_prefix(module)


def module_imports():
    """Walk every name that every module imports.

    Yields:
        The module name and one imported name.
    """
    for module, path in modules():
        for name in imports(module, path, parse(path)):
            yield module, name


def module_level_tables():
    """Walk the assignments of a list, dict or set at module level.

    Yields:
        The module name and the assignment.
    """
    for module, path in modules():
        for node in parse(path).body:
            if isinstance(node, ast.Assign) and isinstance(
                node.value, (ast.List, ast.Dict, ast.Set)
            ):
                yield module, node


class Dependencies(unittest.TestCase):
    def test_every_module_is_known_to_this_test(self):
        for module, _ in modules():
            with self.subTest(module=module):
                self.assertIsNotNone(
                    allowed_for(module),
                    "add this module to ALLOWED in tests/test_architecture.py",
                )

    def test_each_part_imports_only_what_it_may(self):
        for module, path in modules():
            allowed = allowed_for(module)
            for name in imports(module, path, parse(path)):
                if not name.startswith("bashcheck"):
                    continue
                with self.subTest(module=module, imports=name):
                    self.assertTrue(
                        any(
                            name == prefix or name.startswith(prefix + ".")
                            for prefix in allowed
                        ),
                        f"{module} may not import {name}",
                    )

    def test_rules_do_not_depend_on_each_other(self):
        for module, name in module_imports():
            if module.startswith("bashcheck.rules.") and module not in (
                "bashcheck.rules.base",
                "bashcheck.rules.registry",
            ):
                with self.subTest(module=module, imports=name):
                    self.assertFalse(
                        name.startswith("bashcheck.rules.")
                        and name != "bashcheck.rules.base"
                        and name != module
                        and name != module.split("_")[0] + "_shared"
                    )


class Determinism(unittest.TestCase):
    def test_no_banned_module_is_imported(self):
        for module, name in module_imports():
            with self.subTest(module=module, imports=name):
                if module in MAY_USE_CLOCK and name == "time":
                    continue
                self.assertNotIn(name.split(".")[0], BANNED_MODULES)

    def test_only_the_parts_that_need_it_hash_bytes(self):
        for module, name in module_imports():
            if name.split(".")[0] == "hashlib":
                with self.subTest(module=module):
                    self.assertIn(module, MAY_HASH)

    def test_no_banned_names_or_machine_queries(self):
        for module, path in modules():
            for node in ast.walk(parse(path)):
                if isinstance(node, ast.Name) and node.id in BANNED_NAMES:
                    self.fail(f"{module}:{node.lineno} uses {node.id}")
                if queries_the_machine(node):
                    self.fail(
                        f"{module}:{node.lineno} uses "
                        f"{node.value.id}.{node.attr}"
                    )
                if isinstance(node, ast.Constant) and isinstance(
                    node.value, float
                ):
                    self.fail(
                        f"{module}:{node.lineno} has a floating-point number"
                    )

    def test_only_the_loaders_open_files(self):  # PRD AC3
        for module, path in modules():
            for node in ast.walk(parse(path)):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id == "open"
                ):
                    self.assertIn(
                        module,
                        MAY_OPEN_FILES,
                        f"{module}:{node.lineno} opens a file",
                    )

    def test_only_the_command_line_touches_sys(self):
        for module, path in modules():
            for name in imports(module, path, parse(path)):
                if name == "sys":
                    self.assertIn(module, MAY_USE_SYS, f"{module} imports sys")

    def test_rules_import_only_pure_helpers(self):
        pure = {
            "re",
            "typing",
            "dataclasses",
            "__future__",
            "bisect",
            "functools",
            "abc",
        }
        for module, name in module_imports():
            if (
                module.startswith("bashcheck.rules.")
                or module.startswith("bashcheck.outline")
                or module == "bashcheck.layout"
            ) and not name.startswith("bashcheck"):
                with self.subTest(module=module, imports=name):
                    self.assertIn(name.split(".")[0], pure)

    def test_no_mutable_module_level_state(self):
        for module, node in module_level_tables():
            names = [
                target.id
                for target in node.targets
                if isinstance(target, ast.Name)
            ]
            # constants in CAPITALS are tables that are never
            # changed; anything else is state
            for name in names:
                with self.subTest(module=module, name=name):
                    self.assertTrue(names_a_constant(name), f"{module}.{name}")


class TheChecksCanFail(unittest.TestCase):
    """Show that the tests above notice a violation."""

    def test_relative_imports_are_resolved(self):
        tree = ast.parse(
            "from .base import Rule\nfrom ..cli import main\nfrom "
            ".. import config\nimport time"
        )
        self.assertEqual(
            imports("bashcheck.rules.fmt", "fmt.py", tree),
            [
                "bashcheck.rules.base",
                "bashcheck.cli",
                "bashcheck.config",
                "time",
            ],
        )

    def test_a_package_init_resolves_from_the_package_itself(self):
        tree = ast.parse("from .nodes import Node")
        self.assertEqual(
            imports("bashcheck.outline", "__init__.py", tree),
            ["bashcheck.outline.nodes"],
        )

    def test_a_rule_importing_the_command_line_would_be_refused(self):
        allowed = allowed_for("bashcheck.rules.fmt")
        self.assertFalse(
            any("bashcheck.cli".startswith(prefix) for prefix in allowed)
        )
        self.assertFalse(
            any(
                "bashcheck.orchestrator".startswith(prefix)
                for prefix in allowed
            )
        )

    def test_the_outline_may_import_nothing_else_of_the_checker(self):
        self.assertEqual(
            allowed_for("bashcheck.outline.parser"), {"bashcheck.outline"}
        )

    def test_banned_things_are_in_the_lists(self):
        for name in ("time", "socket", "subprocess", "random", "locale"):
            self.assertIn(name, BANNED_MODULES)
        for name in ("environ", "getenv", "getcwd"):
            self.assertIn(name, BANNED_ATTRIBUTES)
        self.assertIn("float", BANNED_NAMES)
