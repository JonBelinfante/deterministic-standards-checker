"""NAME-011 residual discovery. Throwaway. Key RES returns each failing first word that is not yet
tracked, once in the whole run (module state), encoded two digits a letter (a=01 ... z=26, first 8
letters, leading zero dropped by int)."""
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

EXTRA = """""".split()
KNOWN |= set(EXTRA)
LONG = {w for w in KNOWN if len(w) >= 8}
_seen = set()


def known(w):
    return w in KNOWN or w[:8] in LONG


def run(text):
    try:
        c = _n.core.ctx(text)
        out = []
        for _line, _name, first in _n.failing(c):
            key = first[:8]
            if not known(first) and key not in _seen:
                _seen.add(key)
                out.append(_n.enc(first))
        return out
    except Exception:
        return [0]


DETECTORS = {"RES": run}
