# python-kind: library
"""Secret rules that look beyond `environment:`.

They are SECRET-007 and SECRET-008. Names decide which values are
judged; the verdict is on the value as the file is written.
"""

from __future__ import annotations

__all__ = ["Secret007", "Secret008"]

import re

from composecheck.definitions import attribute
from composecheck.rules.base import Finding, Outcome, ServiceRule
from composecheck.rules.opaque import opaque_findings
from composecheck.sensitive import (
    is_sensitive,
    mounted_paths,
    names_a_location,
    words_of,
)
from composecheck.sources import SourceFile
from composecheck.standard import SECRETS_DIR
from composecheck.variables import environment_entries
from composecheck.yaml.tree import Mapping, Node, Scalar, Sequence

_ASSIGNMENT = re.compile(
    r"""
    ^(?:--)?
    ([A-Za-z_][A-Za-z0-9_.\-]*)   # the name
    =(.*)$                        # the value
    """,
    re.VERBOSE,
)
LABELS = "labels"
SECRETS = "secrets"


def _judge_name(name: str, value: str) -> bool:
    # True when a sensitive name carries a value that is not a location
    # or a path under /run/secrets/.
    return (
        is_sensitive(name)
        and not names_a_location(name)
        and not value.startswith(SECRETS_DIR)
    )


def _keys(node: Node | None) -> list[tuple[str, Node]]:
    # The keys of a mapping, or of the `KEY=value` items of a list,
    # each with its node; nothing for anything else.
    if isinstance(node, Mapping):
        return [(key.value, key) for key, _ in node.entries]
    if isinstance(node, Sequence):
        return [
            (item.value.partition("=")[0], item)
            for item in node.items
            if isinstance(item, Scalar)
        ]
    return []


def _sensitive_keys(node: Node | None) -> list[tuple[str, Node]]:
    # The keys whose names are sensitive and do not name a location.
    return [
        (key, where) for key, where in _keys(node)
        if is_sensitive(key) and not names_a_location(key)
    ]


def _build_findings(build: Node | None) -> list[Finding]:
    # A secret-named build argument; `build` may be a short string,
    # which has no arguments.
    if not isinstance(build, Mapping):
        return []
    found = opaque_findings(build, "args")
    return found + [
        Finding(
            node.line,
            node.column,
            f"build argument `{arg}` would put a secret in the image",
        )
        for arg, node in _sensitive_keys(attribute(build, "args"))
    ]


def _word_findings(node: Node | None, where: str) -> list[Finding]:
    # The words of a command that carry a secret.
    found = []
    for word, at in words_of(node):
        match = _ASSIGNMENT.match(word)
        if match and _judge_name(match.group(1), match.group(2)):
            detail = (
                f"`{match.group(1)}` in `{where}` carries a secret on the "
                "command line"
            )
            found.append(Finding(at.line, at.column, detail))
    return found


class Secret007(ServiceRule):
    """A secret is not passed where others can read it.

    That is by `build.args`, by a `NAME=value` word of `command`,
    `entrypoint` or `healthcheck.test`, or by a label key. A value that
    is a path under /run/secrets/ is allowed, and so is a name that ends
    in FILE, PATH or DIR (it says where, not what).
    """

    rule_id = "CMP-SECRET-007"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the places a secret could be passed.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        found = _build_findings(attribute(service, "build"))
        found += opaque_findings(service, LABELS)
        found += [
            Finding(
                node.line,
                node.column,
                f"label `{label}` would publish a secret",
            )
            for label, node in _sensitive_keys(attribute(service, LABELS))
        ]
        for section in ("command", "entrypoint"):
            found += _word_findings(attribute(service, section), section)
        health = attribute(service, "healthcheck")
        if isinstance(health, Mapping):
            test = attribute(health, "test")
            found += _word_findings(test, "healthcheck.test")
        return Outcome(True, found)


class Secret008(ServiceRule):
    """A `/run/secrets/NAME` value is mounted by the same service.

    The mount is in the service's `secrets:`.
    """

    rule_id = "CMP-SECRET-008"
    complete_only = True

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the paths under /run/secrets/.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        found = opaque_findings(service, SECRETS)
        mounted = mounted_paths(service)
        for variable in environment_entries(service):
            value = variable.value
            if value is None or not value.startswith(SECRETS_DIR):
                continue
            if value not in mounted:
                detail = (
                    f"`{variable.name}` points at {value}, which this "
                    "service does not mount"
                )
                node = variable.node
                found.append(Finding(node.line, node.column, detail))
        return Outcome(True, found)
