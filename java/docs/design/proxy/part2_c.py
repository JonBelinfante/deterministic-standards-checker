"""Part 2 proxy test, run C: API-009, API-010, SEC-002, SEC-003, SEC-004 (base keys, with samples). Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

KEYS = ["JAV-API-009", "JAV-API-010", "JAV-SEC-002", "JAV-SEC-003", "JAV-SEC-004"]
DETECTORS = {k: P.ALL[k] for k in KEYS}
DETECTORS["ERRORS"] = lambda text: [1] if any(P.FAILED.get(k) is text for k in KEYS) else []
