"""NAME-011 final text: checks after the advisor's point on module state. Throwaway.
STATE      one hit per separate module state (a count above 1 means proxy_run uses several states)
W-xxx      exact count of failing first word xxx (no module state)
ANNOT      failing methods whose innermost enclosing type is an annotation type
ANNOT-VAL  the same, but only a method named value"""
import bisect
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011f_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011f_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

_k = [0]


def state(text):
    _k[0] += 1
    return [1] if _k[0] == 1 else []


def annot(only_value):
    def run(text):
        try:
            c = _n.core.ctx(text)
            out = []
            for line_no, name, _first in _n.failing(c):
                if only_value and name != "value":
                    continue
                off = c.ls[line_no - 1] if line_no - 1 < len(c.ls) else 0
                best = None
                for t in _n.core.types(c):
                    if t.open <= off + 400 and t.start <= off <= t.close:
                        if best is None or t.open > best.open:
                            best = t
                if best is not None and best.kind == "@interface":
                    out.append(line_no)
            return sorted(set(out))
        except Exception:
            return [0]
    return run


WORDS = """attempt augment mutate unload tell deallocate collapse passivate defrag tidy diff empty rewind
service access equals builder""".split()

DETECTORS = {"STATE": state, "ANNOT": annot(False), "ANNOT-VAL": annot(True)}
for _w in WORDS:
    DETECTORS["W-" + _w] = _n.make(lambda w, _w=_w: w == _w)
