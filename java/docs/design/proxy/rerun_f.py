"""Second proxy test, batch F: comparison variants that are not rules. Throwaway.

JAV-OPT-001-override: OPT-001 that also exempts a method annotated @Override.
JAV-IMM-005-copy: IMM-005 that also treats a constructor assignment from a call whose name
starts with copy, unmodifiable or immutable as safe.
"""
import importlib.util
import os
import re

_spec = importlib.util.spec_from_file_location(
    "rerun_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rerun_core.py"))
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def opt001_override(c):
    out = []
    for m in _core.methods(c):
        if not m.ret or not re.match(r"(?:" + _core.COLL + r"|Optional)\b", m.ret):
            continue
        sig = c.b[m.start:m.ob]
        if _core.NULLABLE.search(sig) or re.search(r"@Override\b", sig):
            continue
        a = _core.analyse(c, m)
        out += [m.ob + r.start() for r in re.finditer(r"\breturn\s+null\s*;", c.b[m.ob:m.cb])
                if not a.inner[r.start()]]
    return _core.lines(c, out)


def imm005_copy(c):
    out = []
    b = c.b
    fields = {}
    for t in _core.types(c):
        for sg in _core.members(c, t.open, t.close):
            if sg.kind == "stmt" and _core.stmt_kind(sg) == "field":
                fields[_core.field_name(sg)] = sg.text
    safe = set()
    for m in _core.methods(c):
        if m.ret is not None:
            continue
        for a in re.finditer(r"(?<![\w])(?:this\.)?(\w+)\s*=\s*[^;]*(?:\.of\(|copy\w*\(|unmodifiable\w*\(|immutable\w*\()",
                             b[m.ob:m.cb]):
            safe.add(a.group(1))
    for m in _core.methods(c):
        if re.search(r"\bprivate\b", m.mods) or not m.ret or not re.match(r"(?:" + _core.COLL + r")\b", m.ret):
            continue
        for r in re.finditer(r"\breturn\s+(?:this\.)?(\w+)\s*;", b[m.ob:m.cb]):
            f = r.group(1)
            if f in fields and f not in safe and not re.search(r"\.of\(|copy\w*\(|unmodifiable|immutable", fields[f]):
                out.append(m.ob + r.start())
    return _core.lines(c, out)


def _wrap(fn):
    def run(text):
        try:
            c = _core.ctx(text)
            if c.test:
                return []
            return fn(c)
        except Exception:
            return [0]
    return run


DETECTORS = {
    "JAV-OPT-001-override": _wrap(opt001_override),
    "JAV-IMM-005-copy": _wrap(imm005_copy),
}
