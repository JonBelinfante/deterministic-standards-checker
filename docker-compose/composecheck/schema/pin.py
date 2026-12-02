# python-kind: library
"""The pinned Compose schema (decisions 002 and 003). It is read from the packaged file, its SHA-256 is checked
against the pin, and every keyword in it must be one the validator supports. Any mismatch is the checker did not run
(exit 3): the schema is never used if it is not the pinned one."""

from __future__ import annotations

import hashlib
import json
import pkgutil

from composecheck.exits import DidNotRun
from composecheck.schema.keywords.base import ANNOTATIONS
from composecheck.schema.registry import default_registry

COMMIT = "3a4a6995e4a971f6173dff9130cb3e38e6738651"
SHA256 = "d549057ebc2925f39f62799eab0db7b9e2c18b35b6c00595199116da3ed10e64"
PACKAGED = "data/compose-spec.json"

SINGLE_SCHEMAS = ("additionalProperties", "unevaluatedProperties")
SCHEMA_MAPS = ("properties", "patternProperties", "$defs")
SCHEMA_LISTS = ("allOf", "anyOf", "oneOf")

_cache: dict | None = None


def check_bytes(data: bytes, expected_sha256: str = SHA256) -> dict:
    """The schema in `data`, if it has the expected SHA-256 and uses only supported keywords."""
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected_sha256:
        raise DidNotRun("the schema file does not match its pinned SHA-256")
    schema = json.loads(data.decode("utf-8"))
    supported = set(default_registry().names()) | ANNOTATIONS
    _check_keywords(schema, supported, "the root")
    return schema


def _check_keywords(schema, supported, where: str) -> None:
    if isinstance(schema, bool):
        return
    if not isinstance(schema, dict):
        raise DidNotRun(f"the schema has a non-object schema at {where}")
    for key, value in schema.items():
        _check_key(key, value, supported, where)


def _check_key(key: str, value, supported, where: str) -> None:
    """One keyword of a schema: the sub-schemas it holds are checked, and a keyword that is not supported is refused."""
    if key in SCHEMA_MAPS:
        for name, sub in value.items():
            _check_keywords(sub, supported, f"{where}/{key}/{name}")
    elif key in SINGLE_SCHEMAS:
        _check_keywords(value, supported, f"{where}/{key}")
    elif key == "items":
        _check_items(value, supported, where)
    elif key in SCHEMA_LISTS:
        for index, sub in enumerate(value):
            _check_keywords(sub, supported, f"{where}/{key}[{index}]")
    elif key not in supported:
        raise DidNotRun(
            f"the schema uses the keyword {key!r} at {where}, which the "
            "checker does not support"
        )


def _check_items(value, supported, where: str) -> None:
    if isinstance(value, list):
        raise DidNotRun(
            f"the schema uses a tuple form of items at {where}, which is not "
            "supported"
        )
    _check_keywords(value, supported, f"{where}/items")


def load() -> dict:
    """The packaged schema, checked. Read once."""
    global _cache
    if _cache is None:
        raw = pkgutil.get_data("composecheck", PACKAGED)
        if raw is None:
            raise DidNotRun("the packaged schema is missing")
        _cache = check_bytes(raw)
    return _cache
