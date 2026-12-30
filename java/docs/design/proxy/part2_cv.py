"""Part 2 proxy test: CLS-007 controls (count only), rest of the variants for B to E. Throwaway."""
import importlib.util
import os
import re

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
core = P.core


def members_private(c):
    """Yield (kind, name, annotated, uses, offset) for every private field and method."""
    b = c.b
    for t in core.types(c):
        for sg in core.members(c, t.open, t.close):
            if sg.kind == "stmt":
                if core.stmt_kind(sg) != "field":
                    continue
                head = re.split(r"=(?!=)", sg.text)[0]
                if not re.search(r"\bprivate\b", head):
                    continue
                name, kind = core.field_name(sg), "field"
            elif sg.sub == "method":
                head = sg.head
                if not re.search(r"\bprivate\b", head):
                    continue
                hm = re.search(r"([A-Za-z_]\w*)\s*\(", core.strip_ann(head))
                if not hm or hm.group(1) == t.name:
                    continue
                name, kind = hm.group(1), "method"
            else:
                continue
            if not name:
                continue
            uses = len(re.findall(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])", b))
            yield kind, name, "@" in head, uses, sg.s


P.reg("CLS-007-ctl-allPrivateFields", lambda c: [o for k, n, a, u, o in members_private(c) if k == "field"])
P.reg("CLS-007-ctl-allPrivateMethods", lambda c: [o for k, n, a, u, o in members_private(c) if k == "method"])
P.reg("CLS-007-ctl-unusedAnnotated", lambda c: [o for k, n, a, u, o in members_private(c)
                                                 if a and u <= 1 and n not in P.UNUSED_EXEMPT])
P.reg("CLS-007-ctl-usedOnlyOnce", lambda c: [o for k, n, a, u, o in members_private(c)
                                              if not a and u == 2 and n not in P.UNUSED_EXEMPT and k == "field"])
P.reg("CLS-007-ctl-unusedMethodsIncluding2Decls", lambda c: [o for k, n, a, u, o in members_private(c)
                                                              if not a and u == 2 and k == "method"])

KEYS = [k for k in P.ALL if k.startswith("CLS-007-ctl")]
DETECTORS = {k: P.ALL[k] for k in KEYS}
DETECTORS["ERRORS"] = lambda text: [1] if any(P.FAILED.get(k) is text for k in KEYS) else []
