"""NAME-011 final text: exact first-word counts (first == word, no 8-letter cut) for words of eight
letters or more that were matched on a prefix. Throwaway. Key C-word has one hit per failing method."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011f_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011f_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)


def every(word):
    def run(text):
        try:
            c = _n.core.ctx(text)
            return [1 for _l, _n2, first in _n.failing(c) if first == word]
        except Exception:
            return [0]
    return run


WORDS = """provider response received internal document listener moderate previous argument messages
attribute attributes invocation invocations background deserialize deserialise deserializer supported
availabl available builder equals""".split()
DETECTORS = {"C-" + w: every(w) for w in WORDS}
