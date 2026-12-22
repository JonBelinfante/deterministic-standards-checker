"""NAME-011 discovery 5: first letters t to z, and names with no lower-case first word. Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

DETECTORS = {"DISC-" + ch: _n.make((lambda w, ch=ch: w[:1] == ch), encode=True) for ch in "tuvwxyz"}
DETECTORS["DISC-empty"] = _n.make((lambda w: w == ""), encode=False)
