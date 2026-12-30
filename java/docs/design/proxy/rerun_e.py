"""Second proxy test, batch E (OPT-002, three exemption levels, and a sampling aid). Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "rerun_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rerun_core.py"))
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)

KEYS = ["JAV-OPT-002", "JAV-OPT-002-none", "JAV-OPT-002-override", "JAV-OPT-002-first"]
DETECTORS = {k: _core.ALL[k] for k in KEYS}
