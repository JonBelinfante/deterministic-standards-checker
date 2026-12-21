"""Second proxy test, batch C. Throwaway. Loads the shared detectors of rerun_core.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "rerun_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rerun_core.py"))
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)

KEYS = ["JAV-DOC-003", "JAV-DOC-004", "JAV-CLS-001", "JAV-CLS-002", "JAV-CLS-004", "JAV-IDIOM-008"]
DETECTORS = {k: _core.ALL[k] for k in KEYS}
