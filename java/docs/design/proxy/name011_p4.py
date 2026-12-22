"""NAME-011 counts of failing first words, round 2 (words found by the residual runs). Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

WORDS = """proxy cookie max charset child parser line range traverse method tool fatal invocati parent
current messages embed supporte listener score token ai backgrou before no expired access url file
pre after received name authenticate authentication""".split()


def sel(p):
    return (lambda w: w[:8] == p) if len(p) >= 8 else (lambda w: w == p)


DETECTORS = {"P-" + p: _n.make(sel(p)) for p in WORDS}
