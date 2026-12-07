# python-kind: test
"""The architecture (P0-4; design 4.4; test strategy section 7).

Every module of the checker is read as syntax and held to an explicit
table: what it may import, whether it may use the clock, the network,
processes or the environment, and whether it may open files. The checker
never imports bashcheck (decision 001).
"""

from __future__ import annotations

import ast
from pathlib import Path
import unittest

PACKAGE = Path(__file__).resolve().parent.parent / "composecheck"

# Each module and the modules of this package it may import (the layers
# of design 4.4, bottom up).
ALLOWED = {
    "__init__": set(),
    "__main__": {"cli"},
    "version": set(),
    "exits": set(),
    "catalogue": set(),
    "deadline": {"exits"},
    "sources": {
        "exits",
        "values",
        "yaml/errors",
        "yaml/marks",
        "yaml/parser",
        "yaml/tree",
    },
    "values": set(),
    "verdict": {"catalogue", "orchestrator"},
    "orchestrator": {
        "catalogue", "deadline", "exits", "rules/base", "sources",
    },
    "cli": {
        "catalogue",
        "deadline",
        "exits",
        "orchestrator",
        "rules/base",
        "rules/registry",
        "schema/pin",
        "sources",
        "verdict",
        "version",
    },
    "rules/__init__": set(),
    "rules/base": {"services", "sources", "yaml/tree"},
    "rules/structure": {
        "rules/base",
        "schema/validator",
        "services",
        "sources",
        "yaml/marks",
        "yaml/tree",
    },
    "rules/layout": {"rules/base", "sources", "standard", "yaml/tree"},
    "rules/registry": {
        "rules/declared",
        "rules/environment",
        "rules/layout",
        "rules/names",
        "rules/ports",
        "rules/resources",
        "rules/secret",
        "rules/service",
        "rules/structure",
    },
    "rules/service": {
        "definitions", "rules/base", "services", "sources", "yaml/tree",
    },
    "rules/resources": {
        "definitions",
        "rules/base",
        "rules/undefined",
        "services",
        "sources",
        "standard",
        "yaml/tree",
    },
    "rules/environment": {
        "definitions",
        "interpolation",
        "rules/base",
        "rules/opaque",
        "sensitive",
        "services",
        "sources",
        "standard",
        "variables",
        "yaml/tree",
    },
    "rules/opaque": {"definitions", "rules/base", "yaml/tree"},
    "rules/undefined": {"definitions", "rules/base", "yaml/tree"},
    "rules/secret": {
        "definitions",
        "rules/base",
        "rules/opaque",
        "sensitive",
        "sources",
        "standard",
        "variables",
        "yaml/tree",
    },
    "sensitive": {"definitions", "standard", "yaml/tree"},
    "variables": {"definitions", "yaml/tree"},
    "definitions": {"services", "yaml/tree"},
    "rules/names": {
        "definitions",
        "names",
        "rules/base",
        "services",
        "sources",
        "standard",
        "yaml/tree",
    },
    "names": set(),
    "standard": set(),
    "services": {"yaml/tree"},
    # The YAML subset parser (design 4.8): it imports only itself, and
    # nothing outside yaml/.
    "yaml/__init__": set(),
    "yaml/errors": set(),
    "yaml/marks": set(),
    "yaml/tree": set(),
    "yaml/cursor": {"yaml/errors", "yaml/marks"},
    "yaml/scalars": {"yaml/cursor"},
    "yaml/flow": {"yaml/cursor", "yaml/scalars", "yaml/tree"},
    "yaml/block": {"yaml/cursor", "yaml/flow", "yaml/scalars", "yaml/tree"},
    "yaml/parser": {
        "yaml/block", "yaml/cursor", "yaml/errors", "yaml/marks", "yaml/tree",
    },
    # Interpolation references (F-2): reads only.
    "interpolation": set(),
    # The schema validator (decision 002; design 4.11).
    "schema/__init__": set(),
    "schema/problems": set(),
    "schema/values": {"interpolation", "yaml/tree"},
    "schema/keywords/__init__": set(),
    "schema/keywords/base": {"schema/problems", "yaml/tree"},
    "schema/keywords/scalars": {
        "schema/keywords/base",
        "schema/problems",
        "schema/values",
        "yaml/tree",
    },
    "schema/keywords/objects": {
        "schema/keywords/base", "schema/problems", "yaml/tree",
    },
    "schema/keywords/arrays": {
        "schema/keywords/base",
        "schema/problems",
        "schema/values",
        "yaml/tree",
    },
    "schema/keywords/combinators": {
        "schema/keywords/base",
        "schema/problems",
        "schema/values",
        "yaml/tree",
    },
    "schema/keywords/refs": {
        "schema/keywords/base", "schema/problems", "yaml/tree",
    },
    "schema/registry": {
        "schema/keywords/arrays",
        "schema/keywords/base",
        "schema/keywords/combinators",
        "schema/keywords/objects",
        "schema/keywords/refs",
        "schema/keywords/scalars",
    },
    "schema/pin": {"exits", "schema/keywords/base", "schema/registry"},
    "schema/validator": {
        "exits",
        "schema/keywords/base",
        "schema/pin",
        "schema/problems",
        "schema/registry",
        "yaml/tree",
    },
    "rules/declared": {
        "definitions", "rules/base", "rules/undefined", "sources", "yaml/tree",
    },
    "rules/ports": {
        "definitions",
        "interpolation",
        "rules/base",
        "rules/opaque",
        "sources",
        "standard",
        "variables",
        "yaml/tree",
    },
}

# The standard library modules the checker may import. Anything else is
# refused.
STDLIB_ALLOWED = {
    "__future__",
    "abc",
    "argparse",
    "ast",
    "bisect",
    "collections",
    "dataclasses",
    "decimal",
    "functools",
    "hashlib",
    "itertools",
    "json",
    "pathlib",
    "pkgutil",
    "re",
    "sys",
    "typing",
}
# Only the deadline module may read the clock.
CLOCK_MODULES = {"time"}
# Only these modules may open files: the sources and the catalogue, and
# nothing else.
FILE_MODULES = {"sources", "catalogue"}
BANNED_CALLS = {"eval", "exec", "compile", "__import__", "float"}
BANNED_ATTRIBUTES = {"environ", "getenv"}


def _modules():
    for path in sorted(PACKAGE.rglob("*.py")):
        yield path.relative_to(PACKAGE).with_suffix("").as_posix(), path


def _from_targets(node: ast.ImportFrom) -> set[str]:
    # The package modules that one `from` import names.
    parts = node.module.split(".")
    if parts[0] != "composecheck":
        return set()
    path = "/".join(parts[1:])
    if path in ALLOWED:
        return {path}
    return {"/".join(parts[1:] + [alias.name]) for alias in node.names}


def _import_targets(node: ast.Import) -> set[str]:
    # The package modules that one `import` names.
    return {
        "/".join(alias.name.split(".")[1:])
        for alias in node.names
        if alias.name.startswith("composecheck.")
    }


def _package_targets(tree: ast.AST) -> set[str]:
    # The modules of this package that a file imports, as keys of
    # ALLOWED.
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level == 0:
            found |= _from_targets(node)
        elif isinstance(node, ast.Import):
            found |= _import_targets(node)
    return found


def _imported_names(tree: ast.AST):
    # Every absolute import, by its top-level module name.
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(
            node, ast.ImportFrom
        ) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


def _called_names(path):
    # The names of everything a module calls.
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                yield func.id
            else:
                yield getattr(func, "attr", "")


class TheArchitecture(unittest.TestCase):
    def test_every_module_is_in_the_table(self):
        for key, _ in _modules():
            with self.subTest(module=key):
                self.assertIn(key, ALLOWED)

    def test_no_module_imports_relatively(self):
        for key, path in _modules():
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom):
                    self.assertEqual(node.level, 0, key)

    def test_every_module_imports_only_what_the_table_allows(self):
        for key, path in _modules():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for target in _package_targets(tree):
                with self.subTest(module=key, imports=target):
                    self.assertIn(target, ALLOWED[key])

    def test_no_module_imports_bashcheck_or_an_unlisted_module(self):
        for key, path in _modules():
            names = _imported_names(
                ast.parse(path.read_text(encoding="utf-8"))
            )
            self.assertNotIn("bashcheck", names, key)
            for name in names:
                with self.subTest(module=key, imports=name):
                    self.assertIn(
                        name, STDLIB_ALLOWED | CLOCK_MODULES | {"composecheck"}
                    )

    def test_only_the_deadline_module_reads_the_clock(self):
        for key, path in _modules():
            names = _imported_names(
                ast.parse(path.read_text(encoding="utf-8"))
            )
            if key == "deadline":
                continue
            with self.subTest(module=key):
                self.assertFalse(names & CLOCK_MODULES)

    def test_no_module_reads_the_environment_or_calls_a_banned_name(self):
        for key, path in _modules():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                self._refuse(key, node)

    def _refuse(self, key, node):
        if isinstance(node, ast.Attribute) and node.attr in BANNED_ATTRIBUTES:
            self.fail(f"{key} reads the environment ({node.attr})")
        if isinstance(node, ast.Name) and node.id in BANNED_CALLS:
            self.fail(f"{key} uses {node.id}")

    def test_only_sources_and_catalogue_open_files(self):
        for key, path in _modules():
            if key in FILE_MODULES:
                continue
            for name in _called_names(path):
                with self.subTest(module=key):
                    self.assertNotIn(name, {"open", "read_bytes", "read_text"})
