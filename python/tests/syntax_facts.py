# python-kind: library
"""The facts of the syntax module for the files of testdata/syntax.

The facts are hashed.

The digest in testdata/syntax/digest.json is recorded on one Python and
must be the same on Python 3.12, 3.13 and 3.14 (S-9; AC1). To record it
again:

    python3.12 -B -m tools.record digest
"""
__all__ = [
    "DIGEST",
    "FOLDER",
    "digest",
    "digests",
    "record",
]

import ast
import hashlib
import json
from pathlib import Path

from pythoncheck.syntax import parse

FOLDER = Path(__file__).resolve().parent.parent / "testdata" / "syntax"
DIGEST = FOLDER / "digest.json"


def _node_facts(module):
    nodes = sorted(
        (type(node).__name__, node.lineno, node.col_offset, node.end_lineno,
         node.end_col_offset)
        for node in ast.walk(module)
        if hasattr(node, "lineno")
    )
    constants = sorted(
        (
            type(constant.value).__name__,
            repr(constant.value)[:40],
            constant.lineno,
            constant.col_offset,
        )
        for constant in ast.walk(module)
        if isinstance(constant, ast.Constant)
    )
    imports = sorted(
        (
            type(number).__name__,
            number.lineno,
            [left.name for left in number.names],
            getattr(number, "module", None),
        )
        for number in ast.walk(module)
        if isinstance(number, (ast.Import, ast.ImportFrom))
    )
    return {"nodes": nodes, "constants": constants, "imports": imports,
            "functions": _function_facts(module)}


def _function_facts(module):
    found = []
    for number in ast.walk(module):
        if isinstance(number, (ast.FunctionDef, ast.AsyncFunctionDef)):
            first = min(
                [number.lineno] + [
                    entry.lineno for entry in number.decorator_list
                ]
            )
            doc = ast.get_docstring(number, clean=False)
            found.append([number.name, first, number.end_lineno, doc])
    return sorted(found, key=repr)


def _facts(data):
    result = parse.parse(data)
    split = result.tokens
    return {
        "bom": result.decoded.bom,
        "cr": result.decoded.cr,
        "null": result.decoded.null,
        "fault": result.decoded.fault,
        "profile": result.profile,
        "error": result.error and [
            result.error.line, result.error.column, result.error.kind
        ],
        "newer": [
            [found.line, found.column, found.form] for found in result.newer
        ],
        "tokens": split and [
            [item.kind, item.text, item.start, item.end]
            for item in split.tokens
        ],
        "tree": result.module and _node_facts(result.module),
    }


def digest(data: bytes) -> str:
    """Give the digest of the facts of a file.

    Args:
        data: The bytes of the file.

    Returns:
        The SHA-256 digest of its recorded facts.
    """
    text = json.dumps(_facts(data), sort_keys=True, default=repr)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def digests() -> dict[str, str]:
    """Give the digest of every fixture file.

    Returns:
        The digest of each fixture, by its name.
    """
    return {path.name: digest(path.read_bytes())
            for path in sorted(FOLDER.glob("*.py"))}


def record() -> int:
    """Write the digest of each file, and say how many there are.

    Returns:
        The number of files recorded.
    """
    found = digests()
    DIGEST.write_text(json.dumps(found, indent=1, sort_keys=True) + "\n",
                      encoding="utf-8")
    return len(found)
