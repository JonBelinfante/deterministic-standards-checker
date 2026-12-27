"""Part 2 proxy test, run A variants and controls (count only, use --sample 0). Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

KEYS = [k for k in P.ALL if k.startswith(("JAV-FLOW-009-", "FLOW-009-", "JAV-FLOW-010-", "FLOW-010-", "FLOW-011-",
                                          "CLS-007-"))]
DETECTORS = {k: P.ALL[k] for k in KEYS}
DETECTORS["ERRORS"] = lambda text: [1] if any(P.FAILED.get(k) is text for k in KEYS) else []
