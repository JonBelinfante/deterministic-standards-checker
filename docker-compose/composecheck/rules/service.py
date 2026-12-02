# python-kind: library
"""Service rules: SERVICE-001 (image or build), SERVICE-003 (container_name and replicas), SERVICE-004 (relative build
context), SERVICE-005 (one Dockerfile source), SERVICE-006 (long-form depends_on). SERVICE-002 is in names.py.
Each service is judged on its own; SERVICE-006 also reads the other services of the file."""

from __future__ import annotations

import re

from composecheck.rules.base import Finding, Outcome, ServiceRule
from composecheck.services import service_entries
from composecheck.yaml.tree import Mapping, Scalar, Sequence

CONTAINER_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
CONDITIONS = (
    "service_started", "service_healthy", "service_completed_successfully"
)


def _get(node, key: str):
    return node.get(key) if isinstance(node, Mapping) else None


class Service001(ServiceRule):
    """In a complete file, each service has `image` or `build`, or both."""

    id = "CMP-SERVICE-001"
    complete_only = True

    def check_service(self, name, service, source):
        if "image" in service or "build" in service:
            return Outcome(True)
        return Outcome(
            True,
            [
                Finding(
                    service.line,
                    service.column,
                    f"`{name}` has neither `image` nor `build`"
                )
            ]
        )


class Service003(ServiceRule):
    """A service with `container_name` has a valid name and is not replicated (deploy.replicas is 1 or absent)."""

    id = "CMP-SERVICE-003"

    def check_service(self, name, service, source):
        container = _get(service, "container_name")
        if container is None:
            return Outcome()
        findings = []
        if not (
            isinstance(container, Scalar)
            and CONTAINER_NAME.fullmatch(container.value)
        ):
            findings.append(Finding(container.line, container.column,
                                    "`container_name` must start with a "
                                    "letter or digit and use only letters, "
                                    "digits, `_`, `.` and `-`"))
        replicas = _get(_get(service, "deploy"), "replicas")
        if replicas is not None and not (
            isinstance(replicas, Scalar) and replicas.value == "1"
        ):
            findings.append(Finding(replicas.line, replicas.column,
                                    "`container_name` cannot be used with "
                                    "more than one replica"
                                ))
        return Outcome(True, findings)


class Service004(ServiceRule):
    """A build context is a relative path, not an absolute one or one starting with `~`."""

    id = "CMP-SERVICE-004"

    def check_service(self, name, service, source):
        build = _get(service, "build")
        context = _get(
            build, "context"
        ) if isinstance(build, Mapping) else build
        if not isinstance(context, Scalar):
            return Outcome()
        if context.value.startswith(("/", "~")):
            return Outcome(True, [Finding(context.line, context.column,
                                          "the build context "
                                          f"`{context.value}` must be a "
                                          "relative path"
                                      )])
        return Outcome(True)


class Service005(ServiceRule):
    """A build gives `dockerfile` or `dockerfile_inline`, not both."""

    id = "CMP-SERVICE-005"

    def check_service(self, name, service, source):
        build = _get(service, "build")
        if not isinstance(
            build, Mapping
        ) or "dockerfile" not in build or "dockerfile_inline" not in build:
            return Outcome()
        key = next(
            name for name,
            _ in build.entries if name.value == "dockerfile_inline"
        )
        return Outcome(True, [Finding(key.line, key.column,
                                      "`dockerfile` and `dockerfile_inline` "
                                      "cannot both be given"
                                  )])


class Service006(ServiceRule):
    """`depends_on` uses the long form with one of the three conditions. A `service_healthy` dependency defined in
    this file needs a `healthcheck` on that service."""

    id = "CMP-SERVICE-006"

    def check_service(self, name, service, source):
        depends = _get(service, "depends_on")
        if depends is None:
            return Outcome()
        if isinstance(depends, Sequence):
            return Outcome(True, [Finding(depends.line, depends.column,
                                          "the short list form of "
                                          "`depends_on` is not used; give "
                                          "each dependency a condition"
                                      )])
        if not isinstance(depends, Mapping):
            return Outcome(True)
        defined = {
            key.value: value for key, value in service_entries(source.tree)
        }
        findings = []
        for key, entry in depends.entries:
            finding = self._dependency_finding(key, entry, defined)
            if finding is not None:
                findings.append(finding)
        return Outcome(True, findings)

    @staticmethod
    def _dependency_finding(key, entry, defined: dict):
        condition = _get(entry, "condition")
        if condition is None:
            return Finding(
                key.line,
                key.column,
                f"the dependency `{key.value}` has no `condition`"
            )
        if not (
            isinstance(condition, Scalar) and condition.value in CONDITIONS
        ):
            return Finding(condition.line, condition.column,
                           "the condition must be service_started, "
                           "service_healthy or service_completed_successfully"
                       )
        if (
            condition.value == "service_healthy"
            and key.value in defined
            and "healthcheck" not in defined[key.value]
        ):
            return Finding(
                key.line,
                key.column,
                f"`{key.value}` is waited on as healthy but defines no "
                "`healthcheck`"
            )
        return None
