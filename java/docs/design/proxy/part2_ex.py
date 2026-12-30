"""Part 2 proxy test: FLOW-010 with a wider read-loop exemption (variant), and CLS-007 / SEC-004 reading aids. Throwaway."""
import importlib.util
import os
import re

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

CMP = r"(?:!=|==|<=|>=|<|>)"


def wide_idiom(cond):
    """A while condition in which each assignment is a parenthesised `(x = call) CMP value` term,
    the terms being joined by && (the read loop, widened)."""
    terms = [t.strip() for t in re.split(r"&&", P.blank_nested(cond))]
    seen = False
    for t in terms:
        t = P.strip_parens(t) if t.startswith("((") else t
        if not P.ASSIGN.search(t):
            continue
        s = t.strip()
        if not s.startswith("("):
            return False
        e = P.match_paren(s, 0)
        if e is None or not P.ASSIGN.search(s[1:e]) or not re.fullmatch(r"\s*" + CMP + r"\s*[-\w.()\[\]' ]+\s*", s[e + 1:]):
            return False
        seen = True
    return seen


def flow010_wide(c):
    out = []
    for kind, start, cond in P.conditions(c):
        if kind == "while" and wide_idiom(cond):
            continue
        text = P.blank_nested(cond)
        for m in P.ASSIGN.finditer(text):
            out.append(start + m.start())
    return out


P.reg("FLOW-010-widened", flow010_wide)
P.reg("FLOW-010-widened-if", lambda c: [o for o in flow010_wide(c) if True and any(
    k == "if" and s <= o < s + len(cnd) for k, s, cnd in P.conditions(c))])
P.reg("SEC-004-ctl-allQueryCalls-readaid", lambda c: [m.start() for m, a in P.query_calls(c)])

KEYS = ["FLOW-010-widened", "FLOW-010-widened-if", "SEC-004-ctl-allQueryCalls-readaid"]
DETECTORS = {k: P.ALL[k] for k in KEYS}
DETECTORS["ERRORS"] = lambda text: [1] if any(P.FAILED.get(k) is text for k in KEYS) else []
