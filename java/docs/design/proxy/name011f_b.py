"""NAME-011 final text: how many of the commonest first words are the whole method name. Throwaway.
Key B-xxx counts failing methods whose full name is xxx (so the rest of the word's hits are compounds)."""
import importlib.util
import os
import re

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("name011f_core", os.path.join(_here, "name011f_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

WORDS = """success chat attribute next tool model value text data failure user html member message ssl
async fatal name default attr not provider response embed score""".split()


def bare(word):
    def run(text):
        try:
            c = _n.core.ctx(text)
            return sorted({h[0] for h in _n.failing(c) if h[1] == word})
        except Exception:
            return [0]
    return run


DETECTORS = {"B-" + w: bare(w) for w in WORDS}
