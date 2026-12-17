# python-kind: test
"""What may import what.

The parser imports nothing of the checker outside its own package, a
rule imports nothing that runs the checker, and nothing imports from
outside the standard library. A task that adds a layer adds its row
here.
"""

import ast
from pathlib import Path
import sys
import unittest

PACKAGE = "markdowncheck"
ROOT = Path(__file__).resolve().parent.parent / PACKAGE
RUNNERS = ("cli", "orchestrator", "verdict")


def _names(node: ast.AST) -> list[str]:
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.module:
        return [f"{node.module}.{alias.name}" for alias in node.names]
    return []


def _imports(folder: Path) -> list[str]:
    found = []
    for path in sorted(folder.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_bytes())):
            found += _names(node)
    return found


def _own(name: str) -> bool:
    return name.split(".")[0] == PACKAGE


class TheLayers(unittest.TestCase):
    def test_the_parser_imports_only_its_own_package(self):
        for name in filter(_own, _imports(ROOT / "syntax")):
            with self.subTest(name=name):
                self.assertTrue(name.startswith(f"{PACKAGE}.syntax"))

    def test_the_outline_imports_only_the_foundation(self):
        allowed = (f"{PACKAGE}.syntax", f"{PACKAGE}.standard")
        source = ast.parse((ROOT / "outline.py").read_bytes())
        for node in ast.walk(source):
            for name in filter(_own, _names(node)):
                with self.subTest(name=name):
                    self.assertTrue(name.startswith(allowed))

    def test_no_rule_imports_what_runs_the_checker(self):
        for name in filter(_own, _imports(ROOT / "rules")):
            with self.subTest(name=name):
                self.assertNotIn(name.split(".")[1], RUNNERS)

    def test_only_the_standard_library_is_imported(self):
        allowed = sys.stdlib_module_names | {PACKAGE}
        for name in _imports(ROOT):
            with self.subTest(name=name):
                self.assertIn(name.split(".")[0], allowed)
