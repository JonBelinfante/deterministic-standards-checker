"""Part 2 proxy test: FLOW-010 rerun with the ternary-condition scan fixed (a `}` at depth 0 ends the scan). Throwaway."""
import importlib.util
import os
import re

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

_orig = P.conditions
CMP = r"(?:!=|==|<=|>=|<|>)"


def conditions_fixed(c):
    for kind, start, cond in _orig(c):
        if kind != "ternary":
            yield kind, start, cond
    b = c.b
    for m in re.finditer(r"\?", b):
        i = m.start()
        k = i - 1
        while k >= 0 and b[k].isspace():
            k -= 1
        if k < 0 or b[k] in "<,(" or not (b[k].isalnum() or b[k] in "_)]'\""):
            continue
        nxt = b[i + 1:i + 9].lstrip()
        if nxt.startswith(">") or nxt.startswith("extends") or nxt.startswith("super"):
            continue
        d, j = 0, i - 1
        while j >= 0:
            ch = b[j]
            if ch == "}" and d == 0:
                break
            if ch in ")]}":
                d += 1
            elif ch in "([{":
                if d == 0:
                    break
                d -= 1
            elif d == 0 and (ch in ",;:?" or (ch == "=" and b[j - 1] not in "=!<>" and b[j + 1:j + 2] != "=")):
                break
            j -= 1
        yield "ternary", j + 1, b[j + 1:i]


P.conditions = conditions_fixed


def wide_idiom(cond):
    terms = [t.strip() for t in re.split(r"&&", P.blank_nested(cond))]
    seen = False
    for t in terms:
        if not P.ASSIGN.search(t):
            continue
        if not t.startswith("("):
            return False
        e = P.match_paren(t, 0)
        if e is None or not P.ASSIGN.search(t[1:e]) or not re.fullmatch(r"\s*" + CMP + r"\s*[-\w.()\[\]' ]+\s*", t[e + 1:]):
            return False
        seen = True
    return seen


def wide(c):
    out = []
    for kind, start, cond in P.conditions(c):
        if kind == "while" and wide_idiom(cond):
            continue
        for m in P.ASSIGN.finditer(P.blank_nested(cond)):
            out.append(start + m.start())
    return out


P.reg("FLOW-010-widened", wide)
KEYS = ["JAV-FLOW-010", "JAV-FLOW-010-noexempt", "FLOW-010-if", "FLOW-010-while", "FLOW-010-for", "FLOW-010-do",
        "FLOW-010-ternary", "FLOW-010-exempted-while", "FLOW-010-widened"]
DETECTORS = {k: P.ALL[k] for k in KEYS}
DETECTORS["ERRORS"] = lambda text: [1] if any(P.FAILED.get(k) is text for k in KEYS) else []
