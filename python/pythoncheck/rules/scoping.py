# python-kind: library
"""The scope rules (SCOPE): names that are unused, unknown or reused."""

__all__ = [
    "LoopClosures",
    "RULES",
    "ReassignedTargets",
    "RedefinedNames",
    "UndefinedNames",
    "UnusedImports",
    "UnusedLocals",
    "UnusedLoopVariables",
]

import ast
from typing import override

from pythoncheck import scopes
from pythoncheck.rules import base
from pythoncheck.sources import Source


class UnusedImports(base.TreeRule):
    """SCOPE-001: no unused import."""

    rule_id = "PYT-SCOPE-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = scopes.unused_imports(scopes.analyse(tree))
        return base.report([item.node for item in found], source,
                           "an import that is never used")


class UnusedLocals(base.TreeRule):
    """SCOPE-002: no unused local variable."""

    rule_id = "PYT-SCOPE-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = scopes.unused_locals(scopes.analyse(tree))
        return base.report([item.node for item in found], source,
                           "a local variable that is never used")


class UndefinedNames(base.TreeRule):
    """SCOPE-003: no undefined name."""

    rule_id = "PYT-SCOPE-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = scopes.undefined(scopes.analyse(tree))
        return base.report([item.node for item in found], source,
                           "a name that nothing defines")


class RedefinedNames(base.TreeRule):
    """SCOPE-004: no name redefined before it is used."""

    rule_id = "PYT-SCOPE-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = scopes.redefined(scopes.analyse(tree))
        return base.report([item.second.node for item in found], source,
                           "a name that is replaced before it is used")


class LoopClosures(base.TreeRule):
    """SCOPE-005: no closure that captures a loop variable."""

    rule_id = "PYT-SCOPE-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = scopes.loop_closures(scopes.analyse(tree))
        return base.report([item.function for item in found], source,
                           "a function that captures a loop variable")


class ReassignedTargets(base.TreeRule):
    """SCOPE-007: a `for` target is not set again in the loop."""

    rule_id = "PYT-SCOPE-007"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = scopes.reassigned_targets(scopes.analyse(tree))
        return base.report([item.again.node for item in found], source,
                           "a loop variable that is set again")


class UnusedLoopVariables(base.TreeRule):
    """SCOPE-008: a loop variable that is not used is named `_`."""

    rule_id = "PYT-SCOPE-008"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = scopes.unused_loop_variables(scopes.analyse(tree))
        return base.report([item.node for item in found
                            if item.name != "_"], source,
                           "a loop variable that is never used")


RULES = (
    UnusedImports,
    UnusedLocals,
    UndefinedNames,
    RedefinedNames,
    LoopClosures,
    ReassignedTargets,
    UnusedLoopVariables,
)
