#!/usr/bin/env python3
# python-kind: script
"""Run the official schema validator on the reference files.

Usage:
    python3 -B -m tools.reference_run

This is the reference run for the schema validator (test strategy,
section 4). Run it once, outside the suite. The results are recorded in
testdata/reference/, and tests/test_reference.py compares the checker
with them. It needs two third-party packages, which the checker does not
use and the suite does not import. Run it with

    make py-reference

which makes docker-compose/.refvenv/ (git-ignored), and runs this
script and the reference test.

The recorded results state a digest of their inputs, the schema and
the invalid files. `tools.reference_current` compares it with the
inputs now, using the standard library only. The same inputs and the
pinned packages give the same results, so a rerun is needed only when
the digest differs, and `make py-reference` reruns only then. The
reference test checks the digest too.

The run applies the official JSON Schema validator (draft 2020-12) to
the pinned Compose schema, to each file in testdata/reference/invalid/,
and writes:
    testdata/reference/official.json  every error the official validator
                                      reports (path, keyword, message)
    testdata/reference/expected.json  the failing paths, after the
                                      normalisation below

The normalisation is reported in the header of expected.json. Each part
is about where an error is reported, not whether a file is invalid:
  1. An unknown key or a duplicate item is reported by the checker at
     the key or item. The official validator reports the object or
     array that holds it. The checker's path is taken to the holding
     object or array.
  2. The official validator also reports `unevaluatedProperties` on a
     service whenever a key inside it is wrong, because annotations from
     a failing branch are discarded. The checker reports only the wrong
     key. Such an error is dropped when another error lies inside its
     object.

Exit codes:
    0  the results were recorded.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys

import jsonschema
from tools.reference_digest import (
    ENCODING, EXPECTED, REFERENCE, SCHEMA, VERSIONS, inputs_sha256,
    invalid_files,
)
import yaml

OFFICIAL = "official.json"
FILES = "files"
MESSAGE = "message"
SLASH = "/"
NEWLINE = "\n"
EXIT_OK = 0
SUBSUMED = "unevaluatedProperties"
INDENT = 1
PATH = "path"
KEYWORD = "keyword"


def subsumed(entry: dict[str, str], paths: list[str]) -> bool:
    """Say whether an error is dropped by the normalisation.

    An `unevaluatedProperties` error is dropped when another error lies
    inside its object.

    Args:
        entry: The error.
        paths: The paths of every error of the file.

    Returns:
        True when the error is dropped.
    """
    inside = entry[PATH] + SLASH
    return entry[KEYWORD] == SUBSUMED and any(
        path != entry[PATH] and path.startswith(inside) for path in paths
    )


def errors_of(validator: object,
              document: object) -> tuple[list[dict[str, str]], list[str]]:
    """Collect the errors that the official validator reports.

    Args:
        validator: The official validator.
        document: The parsed file.

    Returns:
        Every error, and the failing paths after the normalisation.
    """
    errors = sorted(
        validator.iter_errors(document),
        key=lambda error: (list(error.absolute_path), error.message))
    entries = [
        {PATH: SLASH + SLASH.join(str(part) for part in error.absolute_path),
         KEYWORD: error.validator, MESSAGE: error.message}
        for error in errors
    ]
    paths = [entry[PATH] for entry in entries]
    kept = ["" if entry[PATH] == SLASH else entry[PATH]
            for entry in entries if not subsumed(entry, paths)]
    return entries, sorted(set(kept))


def write_json(path: Path, data: dict[str, object]) -> None:
    """Write a JSON file with line feeds, in a fixed layout.

    Args:
        path: The file.
        data: The data.
    """
    text = json.dumps(data, indent=INDENT, sort_keys=True)
    with path.open("w", encoding=ENCODING, newline=NEWLINE) as handle:
        handle.write(text + NEWLINE)


def record() -> int:
    """Run the official validator and record the results.

    Returns:
        The exit code.
    """
    schema = json.loads(SCHEMA.read_text(encoding=ENCODING))
    validator = jsonschema.Draft202012Validator(schema)
    raw: dict[str, object] = {}
    expected: dict[str, object] = {}
    for path in invalid_files():
        document = yaml.safe_load(path.read_text(encoding=ENCODING))
        raw[path.name], expected[path.name] = errors_of(validator,
                                                        document)
    versions = {
        "jsonschema": importlib.metadata.version("jsonschema"),
        "PyYAML": importlib.metadata.version("PyYAML"),
        "validator": "jsonschema Draft202012Validator",
        "schemaSha256": hashlib.sha256(SCHEMA.read_bytes()).hexdigest(),
        "inputsSha256": inputs_sha256(),
    }
    write_json(REFERENCE / OFFICIAL, {VERSIONS: versions, FILES: raw})
    write_json(REFERENCE / EXPECTED,
               {VERSIONS: versions, "failingPaths": expected})
    print(f"{len(expected)} files recorded")
    return EXIT_OK


def main() -> int:
    """Record the results.

    Returns:
        The exit code.
    """
    return record()


if __name__ == "__main__":
    sys.exit(main())
