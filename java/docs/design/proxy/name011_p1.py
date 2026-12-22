"""NAME-011 counts of failing first words, round 1, part 1 (letters a to e). Throwaway.
A key P-xxxx counts failing names whose first word is xxxx (exact if shorter than 8 letters,
else the first 8 letters)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

WORDS = """attr attribut async availabl alive auth authenti anything args argument acquire
builder basic by buffer bundle b
content credenti comparis css class cache cost chat choice compensa customiz context clean
data dataset document default decision deregist deserial destroy deploy decompre
escape error evaluato ends equals expire entry evict""".split()


def sel(p):
    return (lambda w: w[:8] == p) if len(p) >= 8 else (lambda w: w == p)


DETECTORS = {"P-" + p: _n.make(sel(p)) for p in WORDS}
