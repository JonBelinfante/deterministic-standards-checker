# python-kind: test
"""Test the structure: what the checker may never use.

Determinism is a requirement (PRD section 10), so it is tested on the
source of every module under bashcheck/.
"""

import ast
import unittest

from tests.architecture_support import (
    BANNED_MODULES,
    BANNED_NAMES,
    imports,
    module_imports,
    modules,
    names_a_constant,
    parse,
    queries_the_machine,
)


# The one place that may read a clock: the per-file time limit (decision
# 015, PRD section 10 as amended in v1.4).
MAY_USE_CLOCK = {"bashcheck.deadline"}

# The only parts that hash bytes: the input file, the rule data and the
# trail (decision 017). Hashing is deterministic and has no I/O, but a
# rule has no business with it.
MAY_HASH = {"bashcheck.sources", "bashcheck.catalogue", "bashcheck.trail"}

# Only these may touch the file system, and only to read a file they
# were told to.
MAY_OPEN_FILES = {"bashcheck.sources", "bashcheck.catalogue"}

MAY_USE_SYS = {"bashcheck.cli", "bashcheck.__main__"}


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
