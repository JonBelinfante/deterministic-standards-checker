"""NAME-011 final text: exact counts of first words, part 1. Throwaway. Words of 8 or more letters are
matched on their first 8 letters."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011f_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011f_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

WORDS = """data proxy cookie not max html attribut attribute attributes charset class next child outer
source parser tag attr last text name line in anything value range first by css method document tool
user message messages fatal failure success invocati type raw parent current response chat""".split()


def sel(p):
    return (lambda w: w[:8] == p) if len(p) >= 8 else (lambda w: w == p)


DETECTORS = {"W-" + p: _n.make(sel(p)) for p in WORDS}
