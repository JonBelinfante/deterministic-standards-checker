"""NAME-011 counts of failing first words, round 1, part 2 (letters f to o). Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

WORDS = """fix for finalise first failures failure failing failed frequenc factory fuse
guardrai gc guess getfirst gen
headers html head heartbea hex
in indent id input ingest internal inc
joining json jitter jmx
key keys known keepaliv
local last locale logout lookup look
matcher maybe mcp message model moderate modified mutate member
not namespac next normal node new
outer on outcome ok""".split()


def sel(p):
    return (lambda w: w[:8] == p) if len(p) >= 8 else (lambda w: w == p)


DETECTORS = {"P-" + p: _n.make(sel(p)) for p in WORDS}
