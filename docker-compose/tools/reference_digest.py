# python-kind: library
"""The digest of the inputs of the reference run, and its record."""

from __future__ import annotations

__all__ = ["ENCODING", "EXPECTED", "REFERENCE", "ROOT", "SCHEMA",
           "VERSIONS", "inputs_sha256", "invalid_files",
           "recorded_inputs_sha256"]

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFERENCE = ROOT / "testdata" / "reference"
SCHEMA = ROOT / "composecheck" / "data" / "compose-spec.json"
EXPECTED = "expected.json"
ENCODING = "utf-8"
VERSIONS = "versions"
SEPARATOR = b"\0"


def invalid_files() -> list[Path]:
    """List the invalid reference files.

    Returns:
        The files, in order.
    """
    return sorted((REFERENCE / "invalid").glob("*.yaml"))


def inputs_sha256() -> str:
    """Make one digest over the schema and every invalid file.

    Returns:
        The digest of the names and bytes, in sorted order.
    """
    digest = hashlib.sha256()
    for path in [SCHEMA, *invalid_files()]:
        name = path.relative_to(ROOT).as_posix().encode()
        digest.update(name + SEPARATOR + path.read_bytes() + SEPARATOR)
    return digest.hexdigest()


def recorded_inputs_sha256() -> str:
    """Read the digest that the recorded results state.

    Returns:
        The digest, or an empty string when there is none.
    """
    text = (REFERENCE / EXPECTED).read_text(encoding=ENCODING)
    return json.loads(text)[VERSIONS].get("inputsSha256", "")
