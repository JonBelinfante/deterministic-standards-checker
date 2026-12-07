# python-kind: library
"""Service rules.

They are SERVICE-001 (image or build), SERVICE-003 (container_name and
replicas), SERVICE-004 (relative build context), SERVICE-005 (one
Dockerfile source) and SERVICE-006 (long-form depends_on). SERVICE-002
is in names.py. Each service is judged on its own; SERVICE-006 also
reads the other services of the file.
"""

from __future__ import annotations

__all__ = [
    "Service001",
    "Service003",
    "Service004",
    "Service005",
    "Service006",
]

import re

from composecheck.definitions import attribute
from composecheck.rules.base import Finding, Outcome, ServiceRule
from composecheck.services import service_entries
from composecheck.sources import SourceFile
from composecheck.yaml.tree import Mapping, Node, Scalar, Sequence

CONTAINER_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
CONDITIONS = (
    "service_started",
    "service_healthy",
    "service_completed_successfully",
)
BUILD = "build"
DOCKERFILE_INLINE = "dockerfile_inline"
DEPENDS_ON = "depends_on"


class Service001(ServiceRule):
    """In a complete file, each service has `image`, `build` or both."""

    rule_id = "CMP-SERVICE-001"
    complete_only = True

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Require an image or a build.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        if "image" in service or BUILD in service:
            return Outcome(True)
        detail = f"`{name}` has neither `image` nor `build`"
        return Outcome(True, [Finding(service.line, service.column, detail)])


def _name_findings(container: Node) -> list[Finding]:
    # What is wrong with a container name.
    if isinstance(container, Scalar) and CONTAINER_NAME.fullmatch(
        container.value
    ):
        return []
    detail = (
        "`container_name` must start with a letter or digit and use only "
        "letters, digits, `_`, `.` and `-`"
    )
    return [Finding(container.line, container.column, detail)]


def _replica_findings(service: Mapping) -> list[Finding]:
    # A named container cannot be replicated.
    replicas = attribute(attribute(service, "deploy"), "replicas")
    if replicas is None:
        return []
    if isinstance(replicas, Scalar) and replicas.value == "1":
        return []
    detail = "`container_name` cannot be used with more than one replica"
    return [Finding(replicas.line, replicas.column, detail)]


class Service003(ServiceRule):
    """A service with `container_name` has a valid name, not replicated.

    Not replicated means that deploy.replicas is 1 or absent.
    """

    rule_id = "CMP-SERVICE-003"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the container name and the replicas.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        container = attribute(service, "container_name")
        if container is None:
            return Outcome()
        findings = _name_findings(container) + _replica_findings(service)
        return Outcome(True, findings)


class Service004(ServiceRule):
    """A build context is a relative path.

    It is not an absolute one or one starting with `~`.
    """

    rule_id = "CMP-SERVICE-004"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the build context.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        build = attribute(service, BUILD)
        context = (
            attribute(build, "context")
            if isinstance(build, Mapping)
            else build
        )
        if not isinstance(context, Scalar):
            return Outcome()
        if not context.value.startswith(("/", "~")):
            return Outcome(True)
        detail = f"the build context `{context.value}` must be a relative path"
        return Outcome(True, [Finding(context.line, context.column, detail)])


class Service005(ServiceRule):
    """A build gives `dockerfile` or `dockerfile_inline`, not both."""

    rule_id = "CMP-SERVICE-005"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the sources of the Dockerfile.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        build = attribute(service, BUILD)
        if not isinstance(build, Mapping):
            return Outcome()
        if "dockerfile" not in build or DOCKERFILE_INLINE not in build:
            return Outcome()
        key = next(
            entry for entry, _ in build.entries
            if entry.value == DOCKERFILE_INLINE
        )
        detail = "`dockerfile` and `dockerfile_inline` cannot both be given"
        return Outcome(True, [Finding(key.line, key.column, detail)])


def _dependency_finding(
    key: Scalar, entry: Node, defined: dict[str, Mapping]
) -> Finding | None:
    # What is wrong with one dependency.
    condition = attribute(entry, "condition")
    if condition is None:
        detail = f"the dependency `{key.value}` has no `condition`"
        return Finding(key.line, key.column, detail)
    if not isinstance(condition, Scalar) or condition.value not in CONDITIONS:
        detail = (
            "the condition must be service_started, service_healthy or "
            "service_completed_successfully"
        )
        return Finding(condition.line, condition.column, detail)
    waits = condition.value == "service_healthy" and key.value in defined
    if waits and "healthcheck" not in defined[key.value]:
        return _unchecked_finding(key)
    return None


def _unchecked_finding(key: Scalar) -> Finding:
    # A dependency waited on as healthy that cannot become healthy.
    detail = (
        f"`{key.value}` is waited on as healthy but defines no `healthcheck`"
    )
    return Finding(key.line, key.column, detail)


class Service006(ServiceRule):
    """`depends_on` uses the long form with a known condition.

    A `service_healthy` dependency defined in this file needs a
    `healthcheck` on that service.
    """

    rule_id = "CMP-SERVICE-006"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the dependencies.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        depends = attribute(service, DEPENDS_ON)
        if depends is None:
            return Outcome()
        if isinstance(depends, Sequence):
            detail = (
                "the short list form of `depends_on` is not used; give each "
                "dependency a condition"
            )
            finding = Finding(depends.line, depends.column, detail)
            return Outcome(True, [finding])
        if not isinstance(depends, Mapping):
            return Outcome(True)
        defined = {
            key.value: value for key, value in service_entries(source.tree)
        }
        findings = (
            _dependency_finding(key, entry, defined)
            for key, entry in depends.entries
        )
        return Outcome(True, [item for item in findings if item is not None])
