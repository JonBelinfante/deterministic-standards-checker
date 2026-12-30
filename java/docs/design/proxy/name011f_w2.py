"""NAME-011 final text: exact counts of first words, part 2. Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011f_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011f_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

WORDS = """provider default model embed supporte input listener moderate score token error result previous
ai ingest backgrou jmx modified ssl guess internal argument before no content member expired deserial
access same url file async availabl timeout local pre after headers received sent""".split()


def sel(p):
    return (lambda w: w[:8] == p) if len(p) >= 8 else (lambda w: w == p)


DETECTORS = {"W-" + p: _n.make(sel(p)) for p in WORDS}
