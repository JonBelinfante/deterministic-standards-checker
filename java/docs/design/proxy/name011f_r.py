"""NAME-011 final text: where the access and score hits are. Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011f_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011f_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

DETECTORS = {
    "R-access": _n.make(lambda w: w == "access"),
}
