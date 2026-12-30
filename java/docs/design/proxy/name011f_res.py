"""NAME-011 final text: the tail. Throwaway. Key TAIL returns each failing first word that is not in
the counted lists of name011f_w1 and name011f_w2, once in the whole run (module state), encoded two
digits a letter (first 8 letters). Key TAILALL returns 1 per tail hit (its hit count is the tail size)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_n = _load("name011f_core")
CW = set(_load("name011f_w1").WORDS) | set(_load("name011f_w2").WORDS)
LONG = {w for w in CW if len(w) >= 8}
_seen = set()


def counted(w):
    return w in CW or w[:8] in LONG


def tail(text):
    try:
        c = _n.core.ctx(text)
        out = []
        for _line, _name, first in _n.failing(c):
            if not counted(first) and first[:8] not in _seen:
                _seen.add(first[:8])
                out.append(_n.enc(first))
        return out
    except Exception:
        return [0]


def tailall(text):
    try:
        c = _n.core.ctx(text)
        return [1 for _l, _n2, first in _n.failing(c) if not counted(first)]
    except Exception:
        return [0]


DETECTORS = {"TAIL": tail, "TAILALL": tailall}
