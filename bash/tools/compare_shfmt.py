"""Compare the outline with the parse made by shfmt (an independent parser).

Development check only, not part of the checker. For each file, both parsers
produce the same list of (kind, line, column) facts, and the lists must be equal:
every compound command, function, simple command, pipeline or list operator, and
here-document. A file that one parser rejects must be rejected by both.

Usage (from the repository root): python3 -B -m tools.compare_shfmt FILE...
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bashcheck import outline  # noqa: E402

SHFMT_KINDS = {
    "IfClause": "if", "WhileClause": "loop", "ForClause": "for", "CaseClause": "case",
    "Block": "group", "Subshell": "subshell", "FuncDecl": "function", "ArithmCmd": "arith",
    "TestClause": "test", "CallExpr": "call", "DeclClause": "call", "LetClause": "call",
}


def _shfmt_fact(v: dict):
    """The (kind, line, column) fact of one shfmt node, or None."""
    t = v.get("Type")
    if "ThenPos" in v and "Position" in v:
        # an if, or an elif (shfmt leaves the type tag off nested elif nodes)
        return ("if", v["Position"]["Line"], v["Position"]["Col"])
    if t in SHFMT_KINDS:
        if t == "CallExpr" and not v.get("Args") and not v.get("Assigns"):
            return None
        return (SHFMT_KINDS[t], v["Pos"]["Line"], v["Pos"]["Col"])
    if t == "BinaryCmd":
        return ("op", v["OpPos"]["Line"], v["OpPos"]["Col"])
    return None


def _heredoc_fact(v: dict):
    if "Hdoc" in v and v["Hdoc"]:
        p = v["N"]["Pos"] if v.get("N") else v["OpPos"]
        return ("heredoc", p["Line"], p["Col"])
    return None


def _collect(v, facts: list) -> None:
    """Add the facts of a shfmt node and of everything under it."""
    if isinstance(v, dict):
        facts += [fact for fact in (_shfmt_fact(v), _heredoc_fact(v)) if fact is not None]
        for x in v.values():
            _collect(x, facts)
    elif isinstance(v, list):
        for x in v:
            _collect(x, facts)


def from_shfmt(text: str):
    """Return (facts, None) or (None, error) from shfmt's JSON tree."""
    run = subprocess.run(["shfmt", "-ln", "bash", "--to-json"], input=text, capture_output=True, text=True)
    if run.returncode != 0:
        return None, run.stderr.strip()
    facts: list = []
    _collect(json.loads(run.stdout), facts)
    return sorted(facts), None


LOOP_NAMES = {"while": "loop", "until": "loop", "for": "for", "select": "for"}
PLAIN_KINDS = ("case", "group", "subshell", "function", "arith", "test")


def _plain_facts(n) -> list:
    if n.kind in LOOP_NAMES:
        return [(LOOP_NAMES[n.kind], n.line, n.col)]
    return [(n.kind, n.line, n.col)] if n.kind in PLAIN_KINDS else []


def _kind_facts(n) -> list:
    """The facts of one outline node, by its kind."""
    if n.kind == "simple":
        return [("call", n.line, n.col)] if n.assigns or n.words_ else []
    if n.kind == "if":
        return [("if", b.line, b.col) for b in n.branches]
    if n.kind in ("pipeline", "andor"):
        return [("op", line, col) for line, col in n.op_pos]
    return _plain_facts(n)


def from_outline(text: str):
    try:
        tree = outline.parse(text)
    except outline.ParseError as e:
        return None, str(e)
    facts = []
    for n in tree.walk():
        facts += _kind_facts(n)
        facts += [("heredoc", r.line, r.col) for r in n.redirs if r.heredoc is not None]
    return sorted(facts), None


def _readable_text(path: str):
    """The text of a file, or None when it is skipped: not UTF-8, or CRLF or a byte-order mark (PRS-002's, not the outline's)."""
    with open(path, "rb") as f:
        raw = f.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return None if "\r" in text or text.startswith("\ufeff") else text


def _compare(path: str, text: str) -> int:
    """1 when the two parsers disagree on this file (and say how), else 0."""
    want, werr = from_shfmt(text)
    got, gerr = from_outline(text)
    if werr is not None or gerr is not None:
        return _disagree_on_rejection(path, werr, gerr)
    if want == got:
        return 0
    only_w = [f for f in want if f not in got]
    only_g = [f for f in got if f not in want]
    print(f"DIFF {path}\n  only shfmt:   {only_w[:6]}\n  only outline: {only_g[:6]}")
    return 1


def _disagree_on_rejection(path: str, werr, gerr) -> int:
    """A file that one parser rejects must be rejected by both; 1 when only one rejects it."""
    if (werr is None) == (gerr is None):
        return 0
    print(f"MISMATCH {path}: shfmt={'rejects' if werr else 'accepts'}"
          f" outline={'rejects' if gerr else 'accepts'} ({werr or gerr})")
    return 1


def main(paths) -> int:
    bad = 0
    skipped = 0
    for path in paths:
        text = _readable_text(path)
        if text is None:
            skipped += 1
        else:
            bad += _compare(path, text)
    print(f"{len(paths)} files ({skipped} skipped: not UTF-8, CRLF or BOM), {bad} differences")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
