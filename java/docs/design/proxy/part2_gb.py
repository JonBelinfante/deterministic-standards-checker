"""Part 2 proxy test: API-010 getBytes() by receiver kind (variant). Throwaway."""
import importlib.util
import os
import re

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def getbytes_by_receiver(c, kind):
    out = []
    for m in re.finditer(r"([A-Za-z_][\w]*|\"[^\"]*\"|\))\s*\.\s*getBytes\s*\(\s*\)", c.b):
        r = m.group(1)
        if r.startswith('"'):
            k = "literal"
        elif r == ")":
            k = "call"
        else:
            ds = P.decl_types(c, r)
            if ds and all(t == "String" for _, t in ds):
                k = "string-name"
            elif ds and all(t == "byte[]" for _, t in ds):
                k = "other"
            elif ds:
                k = "other-typed-name"
            else:
                k = "undeclared-name"
        if k == kind:
            out.append(m.start())
    return out


for _k in ("literal", "string-name", "call", "other-typed-name", "undeclared-name", "other"):
    P.reg("API-010-getBytes-" + _k, (lambda kk: lambda c: getbytes_by_receiver(c, kk))(_k))
KEYS = [k for k in P.ALL if k.startswith("API-010-getBytes-")]
DETECTORS = {k: P.ALL[k] for k in KEYS}
DETECTORS["ERRORS"] = lambda text: [1] if any(P.FAILED.get(k) is text for k in KEYS) else []
