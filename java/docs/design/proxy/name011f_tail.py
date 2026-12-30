"""NAME-011 final text: the key TAIL of name011f_res.py on its own. Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011f_res", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011f_res.py"))
_r = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_r)

DETECTORS = {"TAIL": _r.DETECTORS["TAIL"]}
