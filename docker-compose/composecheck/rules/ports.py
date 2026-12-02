# python-kind: library
"""The port rule (ENV-005): port numbers come from the env file.

It covers ports (short and long syntax), expose, and environment
variables ending `_PORT`.
"""

from __future__ import annotations

__all__ = ["Env005", "split_outside_braces"]

import re
from typing import NamedTuple

from composecheck.definitions import attribute
from composecheck.interpolation import whole_reference
from composecheck.rules.base import Finding, Outcome, ServiceRule
from composecheck.rules.opaque import opaque_findings
from composecheck.sources import SourceFile
from composecheck.standard import PORT_RANGE, PORT_SUFFIX
from composecheck.variables import environment_entries, Variable
from composecheck.yaml.tree import Mapping, Node, Scalar, Sequence

DEFAULT_OPERATORS = ("-", ":-", "+", ":+")
WHOLE_NUMBER = re.compile(r"[0-9]+")
# `address:published:target`, and `published:target`.
WITH_ADDRESS = 3
PORT_FIELDS = 2


class _Port(NamedTuple):
    # One field that holds a port number: its text, where it is written,
    # and what to call it.
    text: str
    node: Node
    label: str


def split_outside_braces(text: str, separator: str) -> list[str]:
    """Split a text at a separator that is not inside braces.

    Args:
        text: The text.
        separator: One character.

    Returns:
        The parts.
    """
    parts: list[str] = []
    current: list[str] = []
    depth = 0
    for char in text:
        if char == "{":
            depth += 1
        elif char == "}":
            depth = max(depth - 1, 0)
        if char == separator and not depth:
            parts.append("".join(current))
            current = []
        else:
            current.append(char)
    return parts + ["".join(current)]


def _judge_port(port: _Port, env: dict[str, str]) -> list[Finding]:
    # One port field must be a bare reference with no default, and its
    # value in the env file a whole number in range.
    detail = _port_problem(port, env)
    if detail is None:
        return []
    return [Finding(port.node.line, port.node.column, detail)]


def _port_problem(port: _Port, env: dict[str, str]) -> str | None:
    # What is wrong with one port field.
    reference = whole_reference(port.text)
    if reference is None:
        return (
            f"the {port.label} must be a bare ${{VAR}} reference, not a "
            "literal"
        )
    if reference.operator in DEFAULT_OPERATORS:
        return f"the {port.label} has a default, which is not allowed"
    if reference.name not in env:
        return f"`{reference.name}` has no value in the env file"
    return _value_problem(reference.name, env[reference.name])


def _value_problem(name: str, value: str) -> str | None:
    # What is wrong with the value of a port variable.
    low, high = PORT_RANGE
    if WHOLE_NUMBER.fullmatch(value) and low <= int(value) <= high:
        return None
    return f"`{name}` must be a whole number from {low} to {high}"


def _without_protocol(text: str) -> str:
    # The text with any `/tcp` or `/udp` protocol taken off.
    return text.split("/", 1)[0]


def _short_port(item: Scalar, env: dict[str, str]) -> list[Finding]:
    # The findings of one short-form port.
    fields = split_outside_braces(_without_protocol(item.value), ":")
    if len(fields) == WITH_ADDRESS:
        # The IP address is not a port.
        fields = fields[1:]
    if len(fields) > PORT_FIELDS:
        detail = f"the port `{item.value}` is not in a form the checker reads"
        return [Finding(item.line, item.column, detail)]
    found = []
    for field in fields:
        found += _judge_port(_Port(field, item, "port"), env)
    return found


def _long_port(item: Mapping, env: dict[str, str]) -> list[Finding]:
    # The findings of one long-form port.
    found = []
    for name in ("published", "target"):
        value = attribute(item, name)
        if isinstance(value, Scalar):
            found += _judge_port(_Port(value.value, value, name), env)
    return found


def _ports_findings(ports: Node | None, env: dict[str, str]) -> list[Finding]:
    # The short form (`8080:80`) and the `published` and `target` of the
    # long form.
    if not isinstance(ports, Sequence):
        return []
    found = []
    for item in ports.items:
        if isinstance(item, Scalar):
            found += _short_port(item, env)
        elif isinstance(item, Mapping):
            found += _long_port(item, env)
    return found


def _expose_findings(
    expose: Node | None, env: dict[str, str]
) -> list[Finding]:
    # Each exposed port.
    if not isinstance(expose, Sequence):
        return []
    found = []
    for item in expose.items:
        if isinstance(item, Scalar):
            text = _without_protocol(item.value)
            found += _judge_port(_Port(text, item, "expose entry"), env)
    return found


def _variable_findings(
    variable: Variable, env: dict[str, str]
) -> list[Finding]:
    # One environment variable that ends `_PORT`.
    if variable.value is None:
        node = variable.node
        detail = f"`{variable.name}` has no value"
        return [Finding(node.line, node.column, detail)]
    label = f"`{variable.name}`"
    return _judge_port(_Port(variable.value, variable.node, label), env)


class Env005(ServiceRule):
    """Every port number is a bare reference to a valid value.

    The reference has no default, and its value in the env file is a
    whole number from 1 to 65535. This covers ports (short and long
    syntax), expose, and environment variables ending `_PORT`.
    """

    rule_id = "CMP-ENV-005"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the ports of one service.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        env = source.env
        ports = attribute(service, "ports")
        expose = attribute(service, "expose")
        port_variables = [
            variable for variable in environment_entries(service)
            if variable.name.upper().endswith(PORT_SUFFIX)
        ]
        found = opaque_findings(service, "environment")
        if ports is None and expose is None and not port_variables:
            return Outcome(True, found) if found else Outcome()
        found += _ports_findings(ports, env)
        found += _expose_findings(expose, env)
        for variable in port_variables:
            found += _variable_findings(variable, env)
        return Outcome(True, found)
