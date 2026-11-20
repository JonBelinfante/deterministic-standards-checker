"""Secret rules that look beyond `environment:` (SECRET-007, SECRET-008). Names decide which values are judged; the
verdict is on the value as the file is written."""
import re

from ..definitions import attribute
from ..sensitive import is_sensitive, mounted_paths, names_a_location, words_of
from ..standard import SECRETS_DIR
from ..variables import environment_entries
from ..yaml.tree import Mapping, Scalar, Sequence
from .base import Finding, Outcome, ServiceRule
from .opaque import opaque_findings

_ASSIGNMENT = re.compile(r"^(?:--)?([A-Za-z_][A-Za-z0-9_.\-]*)=(.*)$")


def _judge_name(name: str, value: str) -> bool:
    """True when a sensitive name carries a value that is not a location or a path under /run/secrets/."""
    return is_sensitive(name) and not names_a_location(name) and not value.startswith(SECRETS_DIR)


class Secret007(ServiceRule):
    """A secret is not passed by `build.args`, by a `NAME=value` word of `command`, `entrypoint` or
    `healthcheck.test`, or by a label key. A value that is a path under /run/secrets/ is allowed, and so is a name that
    ends in FILE, PATH or DIR (it says where, not what)."""

    id = "CMP-SECRET-007"

    def check_service(self, name, service, source):
        found = []
        build = attribute(service, "build")
        if isinstance(build, Mapping):
            found += opaque_findings(build, "args")
            args = attribute(build, "args")
            entries = []
            if isinstance(args, Mapping):
                entries = [(k.value, k) for k, _ in args.entries]
            elif isinstance(args, Sequence):
                entries = [(i.value.partition("=")[0], i) for i in args.items if isinstance(i, Scalar)]
            for arg, node in entries:
                if is_sensitive(arg) and not names_a_location(arg):
                    found.append(Finding(node.line, node.column, f"build argument `{arg}` would put a secret in the image"))
        found += opaque_findings(service, "labels")
        labels = attribute(service, "labels")
        keys = []
        if isinstance(labels, Mapping):
            keys = [(k.value, k) for k, _ in labels.entries]
        elif isinstance(labels, Sequence):
            keys = [(i.value.partition("=")[0], i) for i in labels.items if isinstance(i, Scalar)]
        for label, node in keys:
            if is_sensitive(label) and not names_a_location(label):
                found.append(Finding(node.line, node.column, f"label `{label}` would publish a secret"))
        for section in ("command", "entrypoint"):
            found += self._words(attribute(service, section), section)
        health = attribute(service, "healthcheck")
        if isinstance(health, Mapping):
            found += self._words(attribute(health, "test"), "healthcheck.test")
        return Outcome(True, found)

    @staticmethod
    def _words(node, where):
        found = []
        for word, at in words_of(node):
            match = _ASSIGNMENT.match(word)
            if match and _judge_name(match.group(1), match.group(2)):
                found.append(Finding(at.line, at.column, f"`{match.group(1)}` in `{where}` carries a secret on the command line"))
        return found


class Secret008(ServiceRule):
    """A `/run/secrets/NAME` environment value is mounted by the same service's `secrets:`."""

    id = "CMP-SECRET-008"
    complete_only = True

    def check_service(self, name, service, source):
        found = opaque_findings(service, "secrets")
        mounted = mounted_paths(service)
        for variable, value, node in environment_entries(service):
            if value is not None and value.startswith(SECRETS_DIR) and value not in mounted:
                found.append(Finding(node.line, node.column, f"`{variable}` points at {value}, which this service does not mount"))
        return Outcome(True, found)
