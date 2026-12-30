"""Second proxy test, batch G: NUM-001 comparison variants that are not rules. Throwaway.

Each key starts from the rule as narrowed (NUM-001 of rerun_core.py) and adds exemptions, to
show what each would remove:
JAV-NUM-001-bits: also exempt a hex or binary literal, and a literal next to & | ^ << >> >>>.
JAV-NUM-001-bits-case: bits, and also a literal in a case label.
JAV-NUM-001-bits-case-table: bits, case, and a literal in a table row `a[i] = new T(...)`.
"""
import importlib.util
import os
import re

_spec = importlib.util.spec_from_file_location(
    "rerun_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rerun_core.py"))
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)

BITOP_BEFORE = re.compile(r"(?:<<|>>>|>>|&|\||\^)\s*[-~(]*\s*$")
BITOP_AFTER = re.compile(r"\s*[)]*\s*(?:<<|>>>|>>|&(?!&)|\|(?!\|)|\^)")


def num_variant(c, bits=False, case=False, table=False):
    out = []
    b = c.b
    hs = _core.head_starts(c)
    for m in _core.LIT.finditer(b):
        raw = m.group(1).replace("_", "")
        try:
            if raw[:2].lower() == "0x":
                v = int(raw.rstrip("lL"), 16)
            elif raw[:2].lower() == "0b":
                v = int(raw.rstrip("lL")[2:], 2)
            else:
                v = float(raw.rstrip("lLfFdD"))
        except ValueError:
            continue
        if v in (0, 1, 2):
            continue
        pos = m.start()
        head = b[hs[pos]:pos]
        if re.search(r"\bstatic\s+final\b|\bfinal\s+static\b", head) or re.match(r"\s*final\b", head):
            continue
        if re.match(r"\s*[A-Z][A-Z0-9_]*\s*\(", head):
            continue
        if re.search(r"@\w+\s*\([^)]*$", head):
            continue
        j = pos - 1
        while j >= 0 and b[j].isspace():
            j -= 1
        k = m.end()
        while k < len(b) and b[k].isspace():
            k += 1
        if j >= 0 and b[j] == "[" and k < len(b) and b[k] == "]":
            before = b[:j].rstrip()
            if not re.search(r"\bnew\s+[\w.]+(?:\s*<[^;>]*>)?(?:\s*\[[^\]]*\])*$", before):
                continue
        if not _core.in_body(c, pos):
            t = _core.owner(c, pos)
            if t is not None and not any(s < pos < e for s, e in _core.init_spans(c)) \
                    and "static" not in head.split() and _core.DECL.match(head):
                continue
        if bits:
            if raw[:2].lower() in ("0x", "0b") or BITOP_BEFORE.search(b[max(0, pos - 12):pos]) \
                    or BITOP_AFTER.match(b[m.end():m.end() + 12]):
                continue
        if case and re.search(r"\bcase\s+[^;{}]*$", head):
            continue
        if table and re.search(r"\w\s*\[\s*[\w.]+\s*\]\s*=\s*new\s+[\w.<>]+\s*\([^;]*$", head):
            continue
        out.append(pos)
    return _core.lines(c, out)


def _wrap(**kw):
    def run(text):
        try:
            c = _core.ctx(text)
            if c.test:
                return []
            return num_variant(c, **kw)
        except Exception:
            return [0]
    return run


DETECTORS = {
    "JAV-NUM-001-bits": _wrap(bits=True),
    "JAV-NUM-001-bits-case": _wrap(bits=True, case=True),
    "JAV-NUM-001-bits-case-table": _wrap(bits=True, case=True, table=True),
}
