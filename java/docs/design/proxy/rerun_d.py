"""Second proxy test, batch D (NUM-001 and its sampling aids). Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "rerun_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rerun_core.py"))
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)

KEYS = ["JAV-NUM-001", "JAV-NUM-001-first", "JAV-NUM-001-dimexempt", "JAV-NUM-001-dimexempt-first"]
DETECTORS = {k: _core.ALL[k] for k in KEYS}
