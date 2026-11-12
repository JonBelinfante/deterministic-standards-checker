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


def from_shfmt(text: str):
    """Return (facts, None) or (None, error) from shfmt's JSON tree."""
    run = subprocess.run(["shfmt", "-ln", "bash", "--to-json"], input=text, capture_output=True, text=True)
    if run.returncode != 0:
        return None, run.stderr.strip()
    facts = []

    def walk(v):
        if isinstance(v, dict):
            t = v.get("Type")
            if "ThenPos" in v and "Position" in v:
                # an if, or an elif (shfmt leaves the type tag off nested elif nodes)
                facts.append(("if", v["Position"]["Line"], v["Position"]["Col"]))
            elif t in SHFMT_KINDS:
                p = v["Pos"]
                if t == "CallExpr" and not v.get("Args") and not v.get("Assigns"):
                    pass
                else:
                    facts.append((SHFMT_KINDS[t], p["Line"], p["Col"]))
            elif t == "BinaryCmd":
                p = v["OpPos"]
                facts.append(("op", p["Line"], p["Col"]))
            if "Hdoc" in v and v["Hdoc"]:
                p = v["N"]["Pos"] if v.get("N") else v["OpPos"]
                facts.append(("heredoc", p["Line"], p["Col"]))
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)

    walk(json.loads(run.stdout))
    return sorted(facts), None


def from_outline(text: str):
    try:
        tree = outline.parse(text)
    except outline.ParseError as e:
        return None, str(e)
    facts = []
    for n in tree.walk():
        if n.kind == "simple":
            if n.assigns or n.words_:
                facts.append(("call", n.line, n.col))
        elif n.kind in ("while", "until"):
            facts.append(("loop", n.line, n.col))
        elif n.kind in ("for", "select"):
            facts.append(("for", n.line, n.col))
        elif n.kind == "if":
            for b in n.branches:
                facts.append(("if", b.line, b.col))
        elif n.kind in ("pipeline", "andor"):
            for line, col in n.op_pos:
                facts.append(("op", line, col))
        elif n.kind in ("case", "group", "subshell", "function", "arith", "test"):
            facts.append((n.kind, n.line, n.col))
        for r in n.redirs:
            if r.heredoc is not None:
                facts.append(("heredoc", r.line, r.col))
        if n.kind == "simple":
            pass
    return sorted(facts), None


def main(paths) -> int:
    bad = 0
    skipped = 0
    for path in paths:
        with open(path, "rb") as f:
            raw = f.read()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            skipped += 1
            continue
        if "\r" in text or text.startswith("\ufeff"):
            skipped += 1  # line endings and byte-order mark belong to PRS-002, not the outline
            continue
        want, werr = from_shfmt(text)
        got, gerr = from_outline(text)
        if werr is not None or gerr is not None:
            if (werr is None) != (gerr is None):
                bad += 1
                print(f"MISMATCH {path}: shfmt={'rejects' if werr else 'accepts'}"
                      f" outline={'rejects' if gerr else 'accepts'} ({werr or gerr})")
            continue
        if want != got:
            bad += 1
            only_w = [f for f in want if f not in got]
            only_g = [f for f in got if f not in want]
            print(f"DIFF {path}\n  only shfmt:   {only_w[:6]}\n  only outline: {only_g[:6]}")
    print(f"{len(paths)} files ({skipped} skipped: not UTF-8, CRLF or BOM), {bad} differences")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
