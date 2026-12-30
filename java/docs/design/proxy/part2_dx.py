"""Part 2 proxy test, run D variants and controls, and the LAMBDA-005 distribution (count only). Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

KEYS = [k for k in P.ALL if k.startswith(("IDIOM-011-", "DOC-006-", "DOC-007-", "LAMBDA-005-", "JAV-LAMBDA-005"))]
DETECTORS = {k: P.ALL[k] for k in KEYS}
DETECTORS["ERRORS"] = lambda text: [1] if any(P.FAILED.get(k) is text for k in KEYS) else []
