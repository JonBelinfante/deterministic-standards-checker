# python-kind: library
"""Environment rules of Phase 8.

They are interpolation syntax (ENV-001), environment-specific values
(ENV-002), env_file paths (ENV-003), mapping form (ENV-004), and
sensitive or user values (SECRET-005, SECRET-006). The port rule
(ENV-005) is in ports.py. The name decides which rule applies; the
verdict is on the value, as the file is written.
"""

from __future__ import annotations

__all__ = [
    "Env001",
    "Env002",
    "Env003",
    "Env004",
    "Secret005",
    "Secret006",
]

from collections.abc import Iterator

from composecheck.definitions import attribute
from composecheck.interpolation import references, whole_reference
from composecheck.rules.base import Finding, Outcome, ServiceRule, TreeRule
from composecheck.rules.opaque import opaque_findings
from composecheck.sensitive import is_sensitive
from composecheck.services import service_entries
from composecheck.sources import SourceFile
from composecheck.standard import (
    ENVIRONMENT_HOST_SUFFIXES,
    ENVIRONMENT_NAME_SUFFIXES,
    SECRETS_DIR,
    USER_NAMES,
)
from composecheck.variables import environment_entries, Variable
from composecheck.yaml.tree import Mapping, Node, Scalar, Sequence

DEFAULT_OPERATORS = ("-", ":-", "+", ":+")
ENVIRONMENT = "environment"


def _walk_values(node: Node) -> Iterator[Scalar]:
    # Every scalar value in the tree (not the keys).
    if isinstance(node, Scalar):
        yield node
    elif isinstance(node, Mapping):
        for _, value in node.entries:
            yield from _walk_values(value)
    elif isinstance(node, Sequence):
        for item in node.items:
            yield from _walk_values(item)


def _is_user(name: str) -> bool:
    # True for a variable that names a user.
    upper = name.upper()
    suffixes = tuple("_" + word for word in USER_NAMES)
    return upper in USER_NAMES or upper.endswith(suffixes)


def _no_literal(value: str | None) -> bool:
    # True when the value is absent, or a reference with no default.
    if value is None:
        return True
    reference = whole_reference(value)
    if reference is None:
        return False
    return reference.operator not in DEFAULT_OPERATORS


def _at(variable: Variable, detail: str) -> Finding:
    # A finding where a variable is written.
    return Finding(variable.node.line, variable.node.column, detail)


class Env001(TreeRule):
    """Interpolation is `${NAME}` with an optional operator.

    A bare `$NAME` or a malformed reference is reported.
    """

    rule_id = "CMP-ENV-001"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the interpolation in every value.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = []
        for value in _walk_values(tree):
            found += [
                Finding(
                    value.line,
                    value.column,
                    "this value is not valid interpolation; write it as "
                    "${NAME}",
                )
                for reference in references(value.value)
                if not reference.valid or not reference.braced
            ]
        return Outcome(True, found)


def _is_allowed_name(variable: Variable, services: set[str]) -> bool:
    # True when ENV-002 accepts the variable.
    if not variable.name.endswith(ENVIRONMENT_NAME_SUFFIXES):
        return True
    value = variable.value
    if value is not None and whole_reference(value) is not None:
        return True
    host = variable.name.endswith(ENVIRONMENT_HOST_SUFFIXES)
    return host and value in services


class Env002(ServiceRule):
    """A host, name, URL or version variable is a bare reference.

    A host may instead name a service of this file.
    """

    rule_id = "CMP-ENV-002"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the variables that differ between environments.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        services = {key.value for key, _ in service_entries(source.tree)}
        found = opaque_findings(service, ENVIRONMENT)
        found += [
            _at(
                variable,
                f"`{variable.name}` must be a bare ${{VAR}} reference, not a "
                "literal value",
            )
            for variable in environment_entries(service)
            if not _is_allowed_name(variable, services)
        ]
        return Outcome(True, found)


def _env_file_path(item: Node | None) -> Node | None:
    # The path of one `env_file:` item, in either form.
    return attribute(item, "path") if isinstance(item, Mapping) else item


class Env003(ServiceRule):
    """An `env_file:` path is relative.

    This holds in the string, list and long forms.
    """

    rule_id = "CMP-ENV-003"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the paths of the env files.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        env_file = attribute(service, "env_file")
        items = (
            env_file.items if isinstance(env_file, Sequence) else [env_file]
        )
        found = []
        for item in items:
            path = _env_file_path(item)
            if isinstance(path, Scalar) and path.value.startswith(("/", "~")):
                detail = f"the env file `{path.value}` must be a relative path"
                found.append(Finding(path.line, path.column, detail))
        return Outcome(True, found)


class Env004(ServiceRule):
    """`environment:` is a mapping of name to value, not a list."""

    rule_id = "CMP-ENV-004"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the form of the environment.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        env = attribute(service, ENVIRONMENT)
        if isinstance(env, Sequence):
            detail = "`environment:` must be a mapping, not a list"
            return Outcome(True, [Finding(env.line, env.column, detail)])
        return Outcome(True, opaque_findings(service, ENVIRONMENT))


class Secret005(ServiceRule):
    """A sensitive variable has a path under /run/secrets/ as value.

    A word such as PASSWORD or KEY as one part of the name makes it
    sensitive. A literal, a reference to the host environment, or no
    value is reported.
    """

    rule_id = "CMP-SECRET-005"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the sensitive variables.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        found = opaque_findings(service, ENVIRONMENT)
        for variable in environment_entries(service):
            value = variable.value
            mounted = value is not None and value.startswith(SECRETS_DIR)
            if is_sensitive(variable.name) and not mounted:
                detail = (
                    f"`{variable.name}` must be a path under {SECRETS_DIR}, "
                    "not a literal, a reference or no value"
                )
                found.append(_at(variable, detail))
        return Outcome(True, found)


class Secret006(ServiceRule):
    """A user variable has no literal or default value.

    It is USER, USERNAME, or a name that ends in _USER or _USERNAME.
    """

    rule_id = "CMP-SECRET-006"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the user variables.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        found = opaque_findings(service, ENVIRONMENT)
        found += [
            _at(
                variable,
                f"`{variable.name}` must not have a literal value",
            )
            for variable in environment_entries(service)
            if _is_user(variable.name) and not _no_literal(variable.value)
        ]
        return Outcome(True, found)
