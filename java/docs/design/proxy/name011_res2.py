"""NAME-011 residual frequent words. Throwaway. Keys R5 and R10 return the encoded first word of an
untracked failing name on its 5th (10th) occurrence in the whole run (module state). RALL returns one
hit per untracked failing method, so its hit count is the residual total."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_n = _load("name011_core")
KNOWN = set()
for _m in ("name011_p1", "name011_p2", "name011_p3"):
    KNOWN |= set(_load(_m).WORDS)
LONG = {w for w in KNOWN if len(w) >= 8}
_count = {5: {}, 10: {}}


def known(w):
    return w in KNOWN or w[:8] in LONG


def at(limit):
    def run(text):
        try:
            c = _n.core.ctx(text)
            out = []
            for _line, _name, first in _n.failing(c):
                if known(first):
                    continue
                d = _count[limit]
                d[first] = d.get(first, 0) + 1
                if d[first] == limit:
                    out.append(_n.enc(first))
            return out
        except Exception:
            return [0]
    return run


def rall(text):
    try:
        c = _n.core.ctx(text)
        return [1 for _l, _n2, first in _n.failing(c) if not known(first)]
    except Exception:
        return [0]


DETECTORS = {"R5": at(5), "R10": at(10), "RALL": rall}
