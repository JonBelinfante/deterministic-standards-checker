# python-kind: test
"""The architecture (P0-4; design 4.4; test strategy section 7).

Every module of the checker is read as syntax and held to an explicit
table: what it may import, whether it may use the clock, the network,
processes or the environment, and whether it may open files. The checker
never imports bashcheck or composecheck (decision 003).
"""
from __future__ import annotations

import ast
from pathlib import Path
import unittest

PACKAGE = Path(__file__).resolve().parent.parent / "dockerfilecheck"

# Each module and the modules of this package it may import (the layers
# of design 4.4, bottom up).
ALLOWED = {
    "__init__": set(),
    "version": set(),
    "standard": set(),
    "sensitive": {"standard"},
    "images": set(),
    "stages": {"parser/tree", "parser/words"},
    "shellfacts": {"parser/tree"},
    "target": {"images", "parser/tree", "stages", "standard"},
    "exits": set(),
    "catalogue": set(),
    "deadline": {"exits"},
    "sources": {
        "deadline", "exits", "parser/errors", "parser/parser", "parser/tree"
    },
    "verdict": {"catalogue", "orchestrator"},
    "orchestrator": {
        "catalogue", "deadline", "exits", "rules/base", "sources", "target"
    },
    "cli": {
        "catalogue",
        "deadline",
        "exits",
        "orchestrator",
        "rules/base",
        "rules/registry",
        "sources",
        "verdict",
        "version",
    },
    "__main__": {"cli"},
    "rules/__init__": set(),
    "rules/base": {"parser/tree", "shellfacts", "sources", "stages"},
    "rules/registry": {
        "rules/base",
        "rules/baseimage",
        "rules/command",
        "rules/copying",
        "rules/misc",
        "rules/packages",
        "rules/run",
        "rules/secret",
        "rules/secretuse",
        "rules/stage",
        "rules/structure",
        "rules/user",
        "rules/verification",
    },
    "rules/baseimage": {
        "images", "parser/tree", "rules/base", "sources", "stages"
    },
    "rules/stage": {"parser/tree", "rules/base", "sources", "stages"},
    "rules/user": {"parser/tree", "rules/base", "sources"},
    "names": set(),
    "rules/secret": {
        "parser/tree",
        "rules/base",
        "rules/copying",
        "sensitive",
        "shellfacts",
        "sources",
        "stages",
        "standard",
    },
    "rules/secretuse": {
        "parser/tree", "rules/base", "sensitive", "shellfacts", "sources"
    },
    "rules/verification": {
        "parser/tree", "rules/base", "shellfacts", "sources", "stages"
    },
    "rules/misc": {
        "images",
        "names",
        "parser/tree",
        "parser/words",
        "rules/base",
        "shellfacts",
        "sources",
        "stages",
        "standard",
    },
    "rules/run": {
        "parser/tree",
        "rules/base",
        "shellfacts",
        "sources",
        "stages",
        "standard",
    },
    "rules/packages": {"parser/tree", "rules/base", "shellfacts", "sources"},
    "rules/copying": {
        "parser/tree",
        "rules/base",
        "rules/packages",
        "shellfacts",
        "sources",
        "standard",
    },
    "rules/command": {"parser/tree", "rules/base", "shellfacts", "sources"},
    "rules/structure": {"parser/tree", "rules/base", "sources", "target"},
    "parser/__init__": set(),
    "parser/errors": set(),
    "parser/tree": set(),
    "parser/lines": {"parser/errors", "parser/tree"},
    "parser/directives": {"parser/errors", "parser/tree"},
    "parser/jsonform": set(),
    "parser/words": set(),
    "parser/shellstate": set(),
    "parser/quoting": {
        "parser/errors", "parser/shellstate", "parser/tree", "standard"
    },
    "parser/shell": {"parser/quoting", "parser/shellstate", "parser/tree"},
    "parser/instructions": {
        "parser/errors",
        "parser/jsonform",
        "parser/lines",
        "parser/shell",
        "parser/tree",
        "standard",
    },
    "parser/heredoc": {"parser/lines", "parser/tree"},
    "parser/parser": {
        "parser/directives",
        "parser/errors",
        "parser/heredoc",
        "parser/instructions",
        "parser/lines",
        "parser/tree",
    },
}

# The standard library modules the checker may import. Anything else is
# refused.
STDLIB_ALLOWED = {
    "__future__",
    "argparse",
    "ast",
    "abc",
    "bisect",
    "collections",
    "dataclasses",
    "hashlib",
    "itertools",
    "json",
    "pkgutil",
    "pathlib",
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
    if parts[0] != "dockerfilecheck":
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
        if alias.name.startswith("dockerfilecheck.")
    }


def _package_targets(key: str, tree: ast.AST):
    # The package modules a file imports, as keys of ALLOWED.
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and not node.level:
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


def _called_names(tree: ast.AST) -> list[str]:
    # The name of every function that the file calls.
    functions = [
        node.func for node in ast.walk(tree) if isinstance(node, ast.Call)
    ]
    return [
        func.id if isinstance(func, ast.Name) else getattr(func, "attr", "")
        for func in functions
    ]


class TheArchitecture(unittest.TestCase):
    def test_every_module_is_in_the_table(self):
        for key, _ in _modules():
            with self.subTest(module=key):
                self.assertIn(key, ALLOWED)

    def test_every_module_imports_only_what_the_table_allows(self):
        for key, path in _modules():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for target in _package_targets(key, tree):
                with self.subTest(module=key, imports=target):
                    self.assertIn(target, ALLOWED[key])

    def test_no_module_imports_another_flavour_or_an_unlisted_library(self):
        for key, path in _modules():
            names = _imported_names(
                ast.parse(path.read_text(encoding="utf-8"))
            )
            self.assertNotIn("bashcheck", names, key)
            self.assertNotIn("composecheck", names, key)
            for name in names:
                with self.subTest(module=key, imports=name):
                    self.assertIn(
                        name,
                        STDLIB_ALLOWED | CLOCK_MODULES | {"dockerfilecheck"},
                    )

    def test_rules_do_not_use_regular_expressions(self):
        """Parse, don't grep (F2): a rule never reads the text.

        Parse, don't grep (F2): a rule reads the tree and the shared
        facts, never the text. The parser and the shared facts may use
        `re`; the modules under rules/ may not.
        """
        for key, path in _modules():
            if not key.startswith("rules/"):
                continue
            with self.subTest(module=key):
                self.assertNotIn(
                    "re",
                    _imported_names(
                        ast.parse(path.read_text(encoding="utf-8"))
                    ),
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
                if isinstance(
                    node, ast.Attribute
                ) and node.attr in BANNED_ATTRIBUTES:
                    self.fail(f"{key} reads the environment ({node.attr})")
                if isinstance(node, ast.Name) and node.id in BANNED_CALLS:
                    self.fail(f"{key} uses {node.id}")

    def test_only_sources_and_catalogue_open_files(self):
        for key, path in _modules():
            if key in FILE_MODULES:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for name in _called_names(tree):
                with self.subTest(module=key):
                    self.assertNotIn(
                        name, {"open", "read_bytes", "read_text"}
                    )
