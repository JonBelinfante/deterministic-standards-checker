# python-kind: library
"""Secret and config rules of Phase 7: their definitions.

They are the references (SECRET-001, CONFIG-001) and the sources of
secrets and configs (SECRET-003, SECRET-004, CONFIG-003, CONFIG-004).
"""

from __future__ import annotations

__all__ = [
    "Config001",
    "Config003",
    "Config004",
    "Secret001",
    "Secret003",
    "Secret004",
]

from collections.abc import Sequence

from composecheck.definitions import attribute, defined, is_external, key_node
from composecheck.rules.base import Finding, Outcome, TreeRule
from composecheck.rules.resources import undefined_findings
from composecheck.sources import SourceFile
from composecheck.yaml.tree import Mapping, Node, Scalar

SECRETS = "secrets"
CONFIGS = "configs"
FILE = "file"
ENVIRONMENT = "environment"
CONTENT = "content"


def _source_problems(
    key: Scalar, node: Node, allowed: Sequence[str]
) -> list[Finding]:
    # What is wrong with one secret or config that is not external: no
    # source, `content` where it is not allowed, or not exactly one.
    name = key.value
    if not isinstance(node, Mapping):
        return [Finding(key.line, key.column, f"`{name}` names no source")]
    found = []
    if CONTENT in node and CONTENT not in allowed:
        where = key_node(node, CONTENT)
        detail = f"`{name}` cannot take `{CONTENT}`"
        found.append(Finding(where.line, where.column, detail))
    present = [attr for attr in allowed if attribute(node, attr) is not None]
    if len(present) != 1:
        detail = f"`{name}` must give exactly one of {' or '.join(allowed)}"
        found.append(Finding(key.line, key.column, detail))
    return found


def _source_outcome(
    tree: Node, section: str, allowed: Sequence[str]
) -> Outcome:
    # Judge the sources of one section; not applicable with no
    # definitions.
    entries = defined(tree, section)
    if not entries:
        return Outcome()
    found = []
    for key, node in entries.values():
        if not is_external(node):
            found += _source_problems(key, node, allowed)
    return Outcome(True, found)


def _absolute_file_findings(tree: Node, section: str) -> list[Finding]:
    # The `file:` paths of the section that are not relative.
    found = []
    for name, (_, node) in defined(tree, section).items():
        value = attribute(node, FILE)
        if isinstance(value, Scalar) and value.value.startswith(("/", "~")):
            detail = (
                f"the file `{value.value}` of `{name}` must be a relative path"
            )
            found.append(Finding(value.line, value.column, detail))
    return found


class Secret001(TreeRule):
    """In a complete file, a secret a service names is defined."""

    rule_id = "CMP-SECRET-001"
    complete_only = True

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the secret references.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, undefined_findings(tree, SECRETS))


class Secret003(TreeRule):
    """A secret has exactly one of `file` or `environment`.

    It has no `content`.
    """

    rule_id = "CMP-SECRET-003"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the sources of the secrets.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _source_outcome(tree, SECRETS, (FILE, ENVIRONMENT))


class Secret004(TreeRule):
    """A secret's `file:` path is relative."""

    rule_id = "CMP-SECRET-004"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the secret file paths.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, _absolute_file_findings(tree, SECRETS))


class Config001(TreeRule):
    """In a complete file, a config a service names is defined."""

    rule_id = "CMP-CONFIG-001"
    complete_only = True

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the config references.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, undefined_findings(tree, CONFIGS))


class Config003(TreeRule):
    """A config has exactly one source.

    The source is `file`, `environment` or `content`.
    """

    rule_id = "CMP-CONFIG-003"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the sources of the configs.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _source_outcome(tree, CONFIGS, (FILE, ENVIRONMENT, CONTENT))


class Config004(TreeRule):
    """A config's `file:` path is relative."""

    rule_id = "CMP-CONFIG-004"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the config file paths.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, _absolute_file_findings(tree, CONFIGS))
