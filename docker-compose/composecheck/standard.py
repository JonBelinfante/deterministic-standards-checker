# python-kind: library
"""The house lists that rule texts quote (design 4.1, F-1).

A test checks that each list appears in its rule's text in rules.json,
so the code and the standard cannot drift apart. Only the lists the
rules use are here.
"""

from __future__ import annotations

__all__ = [
    "ENVIRONMENT_HOST_SUFFIXES",
    "ENVIRONMENT_NAME_SUFFIXES",
    "EXTENSION_PREFIX",
    "NAME_SECTIONS",
    "PATH_PARTS",
    "PLACEHOLDER_WORDS",
    "PORT_RANGE",
    "PORT_SUFFIX",
    "RESERVED_PREFIX",
    "SECRETS_DIR",
    "SENSITIVE_WORDS",
    "SERVICE_ORDER",
    "TOP_LEVEL_ORDER",
    "USER_NAMES",
]

EXTENSION_PREFIX = "x-"
_SERVICES = "services"
_NETWORKS = "networks"
_VOLUMES = "volumes"
_CONFIGS = "configs"
_SECRETS = "secrets"
_HOST = "_HOST"
_HOSTNAME = "_HOSTNAME"
TOP_LEVEL_ORDER = (_SERVICES, _NETWORKS, _VOLUMES, _CONFIGS, _SECRETS)
SERVICE_ORDER = (
    "image",
    "build",
    "container_name",
    "command",
    "entrypoint",
    "ports",
    "expose",
    _NETWORKS,
    _VOLUMES,
    _CONFIGS,
    _SECRETS,
    "env_file",
    "environment",
    "labels",
    "healthcheck",
    "deploy",
    "logging",
    "depends_on",
    "restart",
)
NAME_SECTIONS = (_SERVICES, _NETWORKS, _VOLUMES, _SECRETS, _CONFIGS)
PLACEHOLDER_WORDS = (
    "foo",
    "bar",
    "baz",
    "test",
    "tmp",
    "temp",
    "thing",
    "stuff",
    "misc",
    "example",
    "sample",
)
RESERVED_PREFIX = "com.docker.compose."
ENVIRONMENT_HOST_SUFFIXES = (_HOST, _HOSTNAME)
ENVIRONMENT_NAME_SUFFIXES = (_HOST, _HOSTNAME, "_NAME", "_URL", "_VERSION")
PORT_SUFFIX = "_PORT"
SENSITIVE_WORDS = (
    "PASSWORD",
    "PASSWD",
    "SECRET",
    "TOKEN",
    "KEY",
    "CREDENTIAL",
    "CREDENTIALS",
    "PRIVATE",
)
USER_NAMES = ("USER", "USERNAME")
PORT_RANGE = (1, 65535)
SECRETS_DIR = "/run/secrets/"
PATH_PARTS = ("FILE", "PATH", "DIR")
