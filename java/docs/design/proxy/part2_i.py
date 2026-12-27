"""Part 2 proxy test: IDIOM-011 zero-hit controls (sampled). Throwaway."""
import importlib.util
import os
import re

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def loose(c):
    out = []
    for m in re.finditer(r"(?:(?<=[;{}])|(?<=\))|\A)\s*((?:this\s*\.\s*)?([A-Za-z_]\w*))\s*\+=", c.b):
        pos = m.start(1)
        if P.innermost_loop(c, pos) is None:
            continue
        ds = P.decl_types(c, m.group(2))
        if any(t == "String" for _, t in ds):
            out.append(pos)
    return out


P.reg("IDIOM-011-ctl-loose-anyStringDecl", loose, skip_test=True)
P.reg("IDIOM-011-ctl-plusEqLiteral", lambda c: [m.start() for m in re.finditer(r"\+=\s*\"", c.b)], skip_test=True)
KEYS = ["IDIOM-011-ctl-loose-anyStringDecl", "IDIOM-011-ctl-plusEqLiteral"]
DETECTORS = {k: P.ALL[k] for k in KEYS}
