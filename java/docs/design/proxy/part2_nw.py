"""Part 2 proxy test: NAME-012 first-word counts (get, other) and the enc of the other words. Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
core = P.core

P.reg("NAME-012-get", lambda c: P.name012(c, lambda w: w == "get"), skip_test=True)
P.reg("NAME-012-nonget", lambda c: P.name012(c, lambda w: w != "get"), skip_test=True)
P.reg("NAME-012-noun-ish-nonget-lines", lambda c: P.name012(c, lambda w: w not in ("get", "matches", "contains", "equals", "starts", "ends", "exists")),
      skip_test=True)
for _w in ("matches", "contains", "exists", "equals", "starts", "ends", "has", "supports", "allow", "use", "enable", "set"):
    P.reg("NAME-012-w-" + _w, (lambda ww: lambda c: P.name012(c, lambda w: w == ww))(_w), skip_test=True)


def _nonget_words(text):
    try:
        c = core.ctx(text)
        if c.test:
            return []
        return [P.enc(w) for p, n, w in P.name012_hits(c)
                if w not in ("is", "has", "can", "should", "try", "get")]
    except Exception:
        return []


KEYS = [k for k in P.ALL if k.startswith("NAME-012-") and k != "NAME-012-words" and "ctl" not in k]
DETECTORS = {k: P.ALL[k] for k in KEYS}
DETECTORS["NAME-012-nonget-words-enc"] = _nonget_words
