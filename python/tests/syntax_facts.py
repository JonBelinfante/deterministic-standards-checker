# python-kind: test
"""The facts of the syntax module for the files of testdata/syntax, hashed.

The digest in testdata/syntax/digest.json is recorded on one Python and must
be the same on Python 3.12, 3.13 and 3.14 (S-9; AC1). To record it again:

    python3.12 -B -m tools.record digest
"""
import ast
import hashlib
import json
from pathlib import Path

from pythoncheck.syntax import parse

FOLDER = Path(__file__).resolve().parent.parent / "testdata" / "syntax"
DIGEST = FOLDER / "digest.json"


def node_facts(module):
    nodes = sorted(
        (type(n).__name__, n.lineno, n.col_offset, n.end_lineno,
         n.end_col_offset)
        for n in ast.walk(module)
        if hasattr(n, "lineno")
    )
    constants = sorted(
        (type(n.value).__name__, repr(n.value)[:40], n.lineno, n.col_offset)
        for n in ast.walk(module)
        if isinstance(n, ast.Constant)
    )
    imports = sorted(
        (type(n).__name__, n.lineno, [a.name for a in n.names],
         getattr(n, "module", None))
        for n in ast.walk(module)
        if isinstance(n, (ast.Import, ast.ImportFrom))
    )
    return {"nodes": nodes, "constants": constants, "imports": imports,
            "functions": function_facts(module)}


def function_facts(module):
    found = []
    for n in ast.walk(module):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            first = min([n.lineno] + [d.lineno for d in n.decorator_list])
            doc = ast.get_docstring(n, clean=False)
            found.append([n.name, first, n.end_lineno, doc])
    return sorted(found, key=repr)


def facts(data):
    result = parse.parse(data)
    split = result.tokens
    return {
        "bom": result.decoded.bom,
        "cr": result.decoded.cr,
        "null": result.decoded.null,
        "fault": result.decoded.fault,
        "profile": result.profile,
        "error": result.error and [result.error.line, result.error.column,
                                   result.error.kind],
        "newer": [[f.line, f.column, f.form] for f in result.newer],
        "tokens": split and [[t.kind, t.text, t.start, t.end]
                             for t in split.tokens],
        "tree": result.module and node_facts(result.module),
    }


def digest(data):
    text = json.dumps(facts(data), sort_keys=True, default=repr)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def digests():
    return {path.name: digest(path.read_bytes())
            for path in sorted(FOLDER.glob("*.py"))}


def record():
    """Write the digest of each file, and say how many there are."""
    found = digests()
    DIGEST.write_text(json.dumps(found, indent=1, sort_keys=True) + "\n",
                      encoding="utf-8")
    return len(found)
