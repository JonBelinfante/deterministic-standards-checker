"""NAME-011 discovery 4: first letter s. Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

DETECTORS = {"DISC-s": _n.make((lambda w: w[:1] == "s"), encode=True)}
