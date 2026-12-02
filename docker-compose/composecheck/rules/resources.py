# python-kind: library
"""Network, volume, secret and config rules of Phase 7: references (NETWORK-001, VOLUME-001, SECRET-001, CONFIG-001),
label prefixes (NETWORK-003, VOLUME-003), external volumes (VOLUME-004), bind mounts (VOLUME-005), and the sources of
secrets and configs (SECRET-003, SECRET-004, CONFIG-003, CONFIG-004). Names are judged in NAMING and *-002 rules."""

from __future__ import annotations

from composecheck.definitions import (
    DEFAULT_NETWORK,
    attribute,
    defined,
    is_external,
    is_path,
    key_node,
    labels,
    references,
)
from composecheck.rules.base import Finding, Outcome, TreeRule
from composecheck.services import service_entries
from composecheck.standard import RESERVED_PREFIX
from composecheck.yaml.tree import Mapping, Scalar, Sequence


def undefined_findings(tree, section: str):
    names = defined(tree, section)
    found = []
    for name, node in references(tree, section):
        if name in names or (
            section == "networks" and name == DEFAULT_NETWORK
        ):
            continue
        found.append(
            Finding(
                node.line,
                node.column,
                f"`{name}` is not defined in the top-level `{section}:` "
                "section"
            )
        )
    return found


def reserved_label_findings(tree, section: str):
    found = []
    for _, (_, node) in defined(tree, section).items():
        for label, where in labels(node):
            if label.startswith(RESERVED_PREFIX):
                found.append(Finding(where.line, where.column,
                                     f"the label `{label}` uses the reserved "
                                     f"prefix `{RESERVED_PREFIX}`"
                                 ))
    return found


def source_findings(tree, section: str, allowed):
    """Exactly one source of a secret or config (`file`, `environment`, or `content` where allowed)."""
    entries = defined(tree, section)
    if not entries:
        return None
    found = []
    for name, (key, node) in entries.items():
        if not is_external(node):
            found += _source_problems(name, key, node, allowed)
    return found


def _source_problems(name: str, key, node, allowed) -> list:
    """What is wrong with one secret or config that is not external: no source, `content` where it is not allowed, or
    not exactly one source."""
    if not isinstance(node, Mapping):
        return [Finding(key.line, key.column, f"`{name}` names no source")]
    found = []
    if "content" in node and "content" not in allowed:
        where = key_node(node, "content")
        found.append(
            Finding(
                where.line, where.column, f"`{name}` cannot take `content`"
            )
        )
    present = [attr for attr in allowed if attribute(node, attr) is not None]
    if len(present) != 1:
        found.append(
            Finding(
                key.line,
                key.column,
                f"`{name}` must give exactly one of {' or '.join(allowed)}"
            )
        )
    return found


def absolute_file_findings(tree, section: str):
    found = []
    for name, (_, node) in defined(tree, section).items():
        value = attribute(node, "file")
        if isinstance(value, Scalar) and value.value.startswith(("/", "~")):
            found.append(
                Finding(
                    value.line,
                    value.column,
                    f"the file `{value.value}` of `{name}` must be a relative "
                    "path"
                )
            )
    return found


def external_volume_findings(tree):
    found = []
    for name, (_, node) in defined(tree, "volumes").items():
        if not is_external(node):
            continue
        for forbidden in ("driver", "driver_opts", "labels"):
            where = key_node(node, forbidden)
            if where is not None:
                found.append(Finding(where.line, where.column,
                                     f"the external volume `{name}` cannot "
                                     f"give `{forbidden}`"
                                 ))
    return found


def bind_findings(tree):
    found = []
    for _, service in service_entries(tree):
        volumes = attribute(service, "volumes")
        for item in volumes.items if isinstance(volumes, Sequence) else []:
            source, where = _bind_source(item)
            if (
                source is not None
                and is_path(source)
                and not source.startswith(("./", "../"))
            ):
                found.append(
                    Finding(
                        where.line,
                        where.column,
                        "a bind mount source must start with `./` or `../`"
                    )
                )
    return found


def _bind_source(item) -> tuple:
    """(the source text, the node to report at) of a volume item that can name a host path, else (None, item):
    `source:target` in the short form, or `source` of a `type: bind` item in the long form."""
    if isinstance(item, Scalar) and ":" in item.value:
        return item.value.split(":", 1)[0], item
    if isinstance(item, Mapping):
        kind, long_source = attribute(item, "type"), attribute(item, "source")
        if isinstance(kind, Scalar) and kind.value == "bind" and isinstance(
            long_source, Scalar
        ):
            return long_source.value, long_source
    return None, item


def _outcome(findings):
    return Outcome(True, findings)


class Network001(TreeRule):
    """In a complete file, a network a service names is defined at the top level."""

    id = "CMP-NETWORK-001"
    complete_only = True

    def check_tree(self, tree, source):
        return _outcome(undefined_findings(tree, "networks"))


class Network003(TreeRule):
    """A network label does not use the reserved `com.docker.compose.` prefix."""

    id = "CMP-NETWORK-003"

    def check_tree(self, tree, source):
        return _outcome(reserved_label_findings(tree, "networks"))


class Volume001(TreeRule):
    """In a complete file, a named volume a service mounts is defined at the top level."""

    id = "CMP-VOLUME-001"
    complete_only = True

    def check_tree(self, tree, source):
        return _outcome(undefined_findings(tree, "volumes"))


class Volume003(TreeRule):
    """A volume label does not use the reserved `com.docker.compose.` prefix."""

    id = "CMP-VOLUME-003"

    def check_tree(self, tree, source):
        return _outcome(reserved_label_findings(tree, "volumes"))


class Volume004(TreeRule):
    """An external volume gives only `external` and `name`: no driver, driver_opts or labels."""

    id = "CMP-VOLUME-004"

    def check_tree(self, tree, source):
        return _outcome(external_volume_findings(tree))


class Volume005(TreeRule):
    """A bind mount source is relative: it starts with `./` or `../`."""

    id = "CMP-VOLUME-005"

    def check_tree(self, tree, source):
        return _outcome(bind_findings(tree))


class Secret001(TreeRule):
    """In a complete file, a secret a service names is defined at the top level."""

    id = "CMP-SECRET-001"
    complete_only = True

    def check_tree(self, tree, source):
        return _outcome(undefined_findings(tree, "secrets"))


class Secret003(TreeRule):
    """A secret has exactly one of `file` or `environment`, and no `content`."""

    id = "CMP-SECRET-003"

    def check_tree(self, tree, source):
        findings = source_findings(tree, "secrets", ("file", "environment"))
        return Outcome() if findings is None else _outcome(findings)


class Secret004(TreeRule):
    """A secret's `file:` path is relative."""

    id = "CMP-SECRET-004"

    def check_tree(self, tree, source):
        return _outcome(absolute_file_findings(tree, "secrets"))


class Config001(TreeRule):
    """In a complete file, a config a service names is defined at the top level."""

    id = "CMP-CONFIG-001"
    complete_only = True

    def check_tree(self, tree, source):
        return _outcome(undefined_findings(tree, "configs"))


class Config003(TreeRule):
    """A config has exactly one of `file`, `environment` or `content`."""

    id = "CMP-CONFIG-003"

    def check_tree(self, tree, source):
        findings = source_findings(
            tree, "configs", ("file", "environment", "content")
        )
        return Outcome() if findings is None else _outcome(findings)


class Config004(TreeRule):
    """A config's `file:` path is relative."""

    id = "CMP-CONFIG-004"

    def check_tree(self, tree, source):
        return _outcome(absolute_file_findings(tree, "configs"))
