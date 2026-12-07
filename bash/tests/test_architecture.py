# python-kind: test
"""Test the structure: what each module may depend on and use.

The structure, enforced: what each module may depend on, and what the
checker may never use.

Separation of concerns and determinism are requirements (PRD section 10,
CLAUDE.md), so they are tested rather than hoped for. Every module under
bashcheck/ is read as source and checked.
"""

import ast
import unittest

from tests.architecture_support import (
    BANNED_ATTRIBUTES,
    BANNED_MODULES,
    BANNED_NAMES,
    imports,
    module_imports,
    modules,
    parse,
)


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
