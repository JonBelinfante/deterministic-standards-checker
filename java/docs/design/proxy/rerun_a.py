"""Second proxy test, batch A. Throwaway. Loads the shared detectors of rerun_core.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "rerun_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rerun_core.py"))
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)

KEYS = ["JAV-STRUCT-007", "JAV-NAME-004", "JAV-TYPE-001", "JAV-FUNC-005", "JAV-ERR-001",
        "JAV-ERR-002", "JAV-ERR-006"]
DETECTORS = {k: _core.ALL[k] for k in KEYS}
