# python-kind: library
"""Environment rules of Phase 8: interpolation syntax (ENV-001), environment-specific values (ENV-002), env_file paths
(ENV-003), mapping form (ENV-004), port numbers from the env file (ENV-005), and sensitive or user values (SECRET-005,
SECRET-006). The name decides which rule applies; the verdict is on the value, as the file is written."""

from __future__ import annotations

import re

from composecheck.definitions import attribute, defined, labels
from composecheck.interpolation import references, whole_reference
from composecheck.rules.base import Finding, Outcome, ServiceRule, TreeRule
from composecheck.rules.opaque import opaque_findings
from composecheck.sensitive import is_sensitive
from composecheck.services import service_entries
from composecheck.standard import (
    ENVIRONMENT_HOST_SUFFIXES,
    ENVIRONMENT_NAME_SUFFIXES,
    PORT_RANGE,
    PORT_SUFFIX,
    SECRETS_DIR,
    USER_NAMES,
)
from composecheck.variables import environment_entries
from composecheck.yaml.tree import Mapping, Scalar, Sequence

DEFAULT_OPERATORS = ("-", ":-", "+", ":+")
WHOLE_NUMBER = re.compile(r"[0-9]+")


def walk_values(node):
    """Every scalar value in the tree (not the keys)."""
    if isinstance(node, Scalar):
        yield node
    elif isinstance(node, Mapping):
        for _, value in node.entries:
            yield from walk_values(value)
    elif isinstance(node, Sequence):
        for item in node.items:
            yield from walk_values(item)


def opaque_environment_findings(service):
    """The environment of a service when it is an alias or has a merge key (see rules/opaque.py)."""
    return opaque_findings(service, "environment")


def split_outside_braces(text: str, separator: str) -> list:
    parts, current, depth = [], "", 0
    for char in text:
        if char == "{":
            depth += 1
        elif char == "}":
            depth = max(depth - 1, 0)
        if char == separator and depth == 0:
            parts.append(current)
            current = ""
        else:
            current += char
    return parts + [current]


def _is_user(name: str) -> bool:
    upper = name.upper()
    return upper in USER_NAMES or upper.endswith(
        tuple("_" + word for word in USER_NAMES)
    )


def _no_literal(value: str | None) -> bool:
    if value is None:
        return True
    reference = whole_reference(value)
    return (
        reference is not None and reference.operator not in DEFAULT_OPERATORS
    )


def _judge_port(text: str, node, env: dict, label: str):
    """One port field must be a bare reference with no default, and its value in the env file a whole number in range."""
    reference = whole_reference(text)
    if reference is None:
        return [
            Finding(
                node.line,
                node.column,
                f"the {label} must be a bare ${{VAR}} reference, not a literal"
            )
        ]
    if reference.operator in DEFAULT_OPERATORS:
        return [
            Finding(
                node.line,
                node.column,
                f"the {label} has a default, which is not allowed"
            )
        ]
    if reference.name not in env:
        return [
            Finding(
                node.line,
                node.column,
                f"`{reference.name}` has no value in the env file"
            )
        ]
    value = env[reference.name]
    low, high = PORT_RANGE
    if not WHOLE_NUMBER.fullmatch(value) or not low <= int(value) <= high:
        return [Finding(node.line, node.column,
                        f"`{reference.name}` must be a whole number from "
                        f"{low} to {high}"
                    )]
    return []


def _short_port(item: Scalar, env: dict):
    body = item.value.split("/", 1)[0]
    fields = split_outside_braces(body, ":")
    if len(fields) == 3:
        fields = fields[1:]  # the IP address is not a port
    if len(fields) > 2:
        return [
            Finding(
                item.line,
                item.column,
                f"the port `{item.value}` is not in a form the checker reads"
            )
        ]
    found = []
    for field in fields:
        found += _judge_port(field, item, env, "port")
    return found


class Env001(TreeRule):
    """Interpolation is `${NAME}` with an optional operator; a bare `$NAME` or a malformed reference is reported."""

    id = "CMP-ENV-001"

    def check_tree(self, tree, source):
        found = []
        for value in walk_values(tree):
            for reference in references(value.value):
                if not reference.valid or not reference.braced:
                    text = value.value[reference.start:reference.end]
                    found.append(Finding(value.line, value.column,
                                         "this value is not valid "
                                         "interpolation; write it as ${NAME}"
                                     ))
        return Outcome(True, found)


class Env002(ServiceRule):
    """A host, name, URL or version variable is a bare reference, or a service of this file for a host."""

    id = "CMP-ENV-002"

    def check_service(self, name, service, source):
        services = {key.value for key, _ in service_entries(source.tree)}
        found = opaque_environment_findings(service)
        for variable, value, node in environment_entries(service):
            if not variable.endswith(ENVIRONMENT_NAME_SUFFIXES):
                continue
            if value is not None and whole_reference(value) is not None:
                continue
            if variable.endswith(
                ENVIRONMENT_HOST_SUFFIXES
            ) and value in services:
                continue
            found.append(Finding(node.line, node.column,
                                 f"`{variable}` must be a bare ${{VAR}} "
                                 "reference, not a literal value"
                             ))
        return Outcome(True, found)


class Env003(ServiceRule):
    """A relative `env_file:` path, in the string, list and long forms."""

    id = "CMP-ENV-003"

    def check_service(self, name, service, source):
        env_file = attribute(service, "env_file")
        items = env_file.items if isinstance(
            env_file, Sequence
        ) else [env_file]
        found = []
        for item in items:
            path = attribute(item, "path") if isinstance(
                item, Mapping
            ) else item
            if isinstance(path, Scalar) and path.value.startswith(("/", "~")):
                found.append(
                    Finding(
                        path.line,
                        path.column,
                        f"the env file `{path.value}` must be a relative path"
                    )
                )
        return Outcome(True, found)


class Env004(ServiceRule):
    """`environment:` is a mapping of name to value, not a list."""

    id = "CMP-ENV-004"

    def check_service(self, name, service, source):
        env = attribute(service, "environment")
        if isinstance(env, Sequence):
            return Outcome(
                True,
                [
                    Finding(
                        env.line,
                        env.column,
                        "`environment:` must be a mapping, not a list"
                    )
                ]
            )
        return Outcome(True, opaque_environment_findings(service))


class Env005(ServiceRule):
    """Every port number is a bare reference, with no default, whose value in the env file is a whole number from 1
    to 65535. This covers ports (short and long syntax), expose, and environment variables ending `_PORT`."""

    id = "CMP-ENV-005"

    def check_service(self, name, service, source):
        env = source.env
        ports = attribute(service, "ports")
        expose = attribute(service, "expose")
        port_variables = [
            (variable, value, node) for variable,
            value,
            node in environment_entries(service)
                          if variable.upper().endswith(PORT_SUFFIX)]
        found = opaque_environment_findings(service)
        if ports is None and expose is None and not port_variables:
            return Outcome(True, found) if found else Outcome()
        found += self._ports_findings(ports, env) + self._expose_findings(
            expose, env
        )
        for variable, value, node in port_variables:
            found += self._variable_findings(variable, value, node, env)
        return Outcome(True, found)

    @staticmethod
    def _expose_findings(expose, env) -> list:
        """Each exposed port, with any `/tcp` or `/udp` protocol taken off."""
        if not isinstance(expose, Sequence):
            return []
        return [f for item in expose.items if isinstance(item, Scalar)
                for f
                in _judge_port(
                    item.value.split("/", 1)[0], item, env, "expose entry"
                )
            ]

    @staticmethod
    def _ports_findings(ports, env) -> list:
        """The short form (`8080:80`) and the `published` and `target` of the long form."""
        if not isinstance(ports, Sequence):
            return []
        found = []
        for item in ports.items:
            if isinstance(item, Scalar):
                found += _short_port(item, env)
            elif isinstance(item, Mapping):
                found += Env005._long_port(item, env)
        return found

    @staticmethod
    def _long_port(item, env) -> list:
        values = [
            (field, attribute(item, field)) for field
            in ("published", "target")
        ]
        return [
            f for field,
            value in values
            if isinstance(value, Scalar) for f
            in _judge_port(value.value, value, env, field)
        ]

    @staticmethod
    def _variable_findings(variable, value, node, env) -> list:
        if value is None:
            return [
                Finding(node.line, node.column, f"`{variable}` has no value")
            ]
        return _judge_port(value, node, env, f"`{variable}`")


class Secret005(ServiceRule):
    """A sensitive variable (a word such as PASSWORD or KEY as one part of its name) has as its value a path under
    /run/secrets/. A literal, a reference to the host environment, or no value is reported."""

    id = "CMP-SECRET-005"

    def check_service(self, name, service, source):
        found = opaque_environment_findings(service)
        for variable, value, node in environment_entries(service):
            if is_sensitive(variable) and not (
                value is not None and value.startswith(SECRETS_DIR)
            ):
                found.append(Finding(node.line, node.column,
                                     f"`{variable}` must be a path under "
                                     f"{SECRETS_DIR}, not a literal, a "
                                     "reference "
                                     f"or no value"))
        return Outcome(True, found)


class Secret006(ServiceRule):
    """A user variable (USER, USERNAME, or ending _USER or _USERNAME) has no literal or default value."""

    id = "CMP-SECRET-006"

    def check_service(self, name, service, source):
        found = opaque_environment_findings(service)
        for variable, value, node in environment_entries(service):
            if _is_user(variable) and not _no_literal(value):
                found.append(
                    Finding(
                        node.line,
                        node.column,
                        f"`{variable}` must not have a literal value"
                    )
                )
        return Outcome(True, found)
