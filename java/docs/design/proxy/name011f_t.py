"""NAME-011 final text: first words reaching 3, 5 and 10 occurrences. Throwaway.
Each key keeps module state and returns the encoded first word (two digits a letter, first 8 letters)
on the word's 3rd, 5th or 10th occurrence in the whole run, so its hit count is the number of words
that reach that many."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011f_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011f_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)


def at(limit):
    count = {}

    def run(text):
        try:
            c = _n.core.ctx(text)
            out = []
            for _line, _name, first in _n.failing(c):
                count[first] = count.get(first, 0) + 1
                if count[first] == limit:
                    out.append(_n.enc(first))
            return out
        except Exception:
            return [0]
    return run


DETECTORS = {"T10": at(10), "T5": at(5)}
