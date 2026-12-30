"""Second proxy test, batch B. Throwaway. Loads the shared detectors of rerun_core.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "rerun_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rerun_core.py"))
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)

KEYS = ["JAV-IMM-005", "JAV-OPT-001", "JAV-OPT-004", "JAV-OPT-005", "JAV-API-001", "JAV-API-002",
        "JAV-CONC-001"]
DETECTORS = {k: _core.ALL[k] for k in KEYS}
