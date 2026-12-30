"""NAME-011 counts of failing first words, round 1, part 3 (letters p to y). Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

WORDS = """property parents prepend previous polymorp paramete provider populate pad preserve permit
quiet quirks question quoted quote
reindex rewind result runtime raw response retrieve reactive remote refill recycle resize
ssl same system source setup success synthesi starts synchron size sent state
tag text tail transcri type top tidy timeout
user unescape unchecke unload undeploy usage
visible val value vector validate
wants wtf whole welcome will was xml yes""".split()


def sel(p):
    return (lambda w: w[:8] == p) if len(p) >= 8 else (lambda w: w == p)


DETECTORS = {"P-" + p: _n.make(sel(p)) for p in WORDS}
