"""Part 2 proxy test: NAME-012 hits whose first word is not `get` (sampled). Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

P.reg("NAME-012-nonget", lambda c: P.name012(c, lambda w: w != "get"), skip_test=True)
DETECTORS = {"NAME-012-nonget": P.ALL["NAME-012-nonget"]}
