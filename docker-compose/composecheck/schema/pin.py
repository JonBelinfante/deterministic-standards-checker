# python-kind: library
"""The pinned Compose schema (decisions 002 and 003).

It is read from the packaged file, its SHA-256 is checked against the
pin, and every keyword in it must be one the validator supports. Any
mismatch is the checker did not run (exit 3): the schema is never used
if it is not the pinned one.
"""

from __future__ import annotations

__all__ = [
    "COMMIT",
    "PACKAGED",
    "SCHEMA_LISTS",
    "SCHEMA_MAPS",
    "SHA256",
    "SINGLE_SCHEMAS",
    "check_bytes",
    "load",
]

from collections.abc import Set
import functools
import hashlib
import json
import pkgutil

from composecheck.exits import DidNotRunError
from composecheck.schema.keywords.base import ANNOTATIONS
from composecheck.schema.registry import default_registry

COMMIT = "3a4a6995e4a971f6173dff9130cb3e38e6738651"
SHA256 = "d549057ebc2925f39f62799eab0db7b9e2c18b35b6c00595199116da3ed10e64"
PACKAGED = "data/compose-spec.json"

SINGLE_SCHEMAS = ("additionalProperties", "unevaluatedProperties")
SCHEMA_MAPS = ("properties", "patternProperties", "$defs")
SCHEMA_LISTS = ("allOf", "anyOf", "oneOf")
ITEMS = "items"


def check_bytes(
    data: bytes, expected_sha256: str = SHA256
) -> dict[str, object]:
    """Read a schema and check that it can be used.

    Args:
        data: The bytes of the schema.
        expected_sha256: The hash they must have.

    Returns:
        The schema.

    Raises:
        DidNotRunError: The hash differs, or a keyword is not supported.
    """
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected_sha256:
        raise DidNotRunError("the schema file does not match its pinned "
                             "SHA-256")
    schema = json.loads(data.decode("utf-8"))
    supported = set(default_registry().names()) | ANNOTATIONS
    _check_keywords(schema, supported, "the root")
    return schema


def _check_keywords(schema: object, supported: Set[str], where: str) -> None:
    # Refuse a schema, or a sub-schema, that cannot be used.
    if isinstance(schema, bool):
        return
    if not isinstance(schema, dict):
        raise DidNotRunError(f"the schema has a non-object schema at {where}")
    for key, value in schema.items():
        _check_key(key, value, supported, where)


def _check_key(
    key: str, value: object, supported: Set[str], where: str
) -> None:
    # Check the sub-schemas that one keyword holds, and refuse a keyword
    # that is not supported.
    if key in SINGLE_SCHEMAS:
        _check_keywords(value, supported, f"{where}/{key}")
    elif key in SCHEMA_MAPS or key in SCHEMA_LISTS or key == ITEMS:
        _check_holder(key, value, supported, where)
    elif key not in supported:
        raise DidNotRunError(
            f"the schema uses the keyword {key!r} at {where}, which the "
            "checker does not support"
        )


def _check_holder(
    key: str, value: object, supported: Set[str], where: str
) -> None:
    # A keyword that holds a map, a list or items.
    if key in SCHEMA_MAPS:
        for name, sub in value.items():
            _check_keywords(sub, supported, f"{where}/{key}/{name}")
    elif key == ITEMS:
        _check_items(value, supported, where)
    else:
        for index, sub in enumerate(value):
            _check_keywords(sub, supported, f"{where}/{key}[{index}]")


def _check_items(value: object, supported: Set[str], where: str) -> None:
    # The tuple form of items is not supported.
    if isinstance(value, list):
        raise DidNotRunError(
            f"the schema uses a tuple form of items at {where}, which is "
            "not supported"
        )
    _check_keywords(value, supported, f"{where}/{ITEMS}")


@functools.lru_cache(maxsize=None)
def load() -> dict[str, object]:
    """Read the packaged schema, checked, once.

    Returns:
        The schema.

    Raises:
        DidNotRunError: The schema is missing or cannot be used.
    """
    raw = pkgutil.get_data("composecheck", PACKAGED)
    if raw is None:
        raise DidNotRunError("the packaged schema is missing")
    return check_bytes(raw)
