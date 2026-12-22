"""NAME-011 buckets, version 2. Throwaway. A word is "counted" if it is in a word list of p1 to p4
(exact count known); every other failing first word is the tail (T-...). Buckets are my judgement.
Keys: C-V verbs, C-VS verb forms, C-IDIOM, C-ADJ adjectives/participles, C-PREP prepositions and
negations, C-POS position words, C-ABBR abbreviations, C-AMBIG noun or verb, C-NOUN nouns,
T-V tail words I judged to be verbs, T-OTHER the rest of the tail, ALL as a check."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_n = _load("name011_core")
CW = set()
for _m in ("name011_p1", "name011_p2", "name011_p3", "name011_p4"):
    CW |= set(_load(_m).WORDS)
CLONG = {w for w in CW if len(w) >= 8}

V = set("""recycle destroy deploy undeploy escape unescape populate expire unload acquire clean evict fuse
ingest indent look lookup logout mutate moderate prepend preserve pad permit reindex rewind refill
resize retrieve setup tidy quote rebase unmark chomp each probe cast escalate mkdir reuse assemble
decorate obtain persist exclude activate manage migrate withdraw forget deny prevent estimate follow
serialise allow fix guess finalise authenticate reauthen customiz deregist deserial decompre
synchron synthesi transcri uninstal unconsum reactiva reconfig substitu replicat interrup construc
authenti getfirst inc traverse embed""".split())
VS = {"starts", "ends", "equals", "wants", "does", "exists"}
IDIOM = {"builder", "on", "new"}
ADJ = set("""async fatal default failed failing expired received modified known quoted unchecke same sent
was supporte alive basic compensa internal local normal outer raw remote visible whole maybe anything
availabl current joining validate backgrou ok""".split())
PREP = {"by", "for", "in", "not", "no", "after", "before", "pre", "will"}
POS = {"next", "previous", "first", "last", "top", "head", "tail"}
ABBR = {"css", "html", "ssl", "jmx", "json", "xml", "url", "gc", "hex", "mcp", "id", "ai", "max", "attr"}
AMBIG = {"score", "access"}


def counted(w):
    return w in CW or w[:8] in CLONG


def inset(s, w):
    return w in s or w[:8] in s


def bucket(w):
    if not counted(w):
        return "T-V" if inset(V, w) else "T-OTHER"
    for tag, s in (("C-IDIOM", IDIOM), ("C-VS", VS), ("C-V", V), ("C-ADJ", ADJ), ("C-PREP", PREP),
                   ("C-POS", POS), ("C-ABBR", ABBR), ("C-AMBIG", AMBIG)):
        if inset(s, w):
            return tag
    return "C-NOUN"


def key(tag):
    return _n.make(lambda w: bucket(w) == tag)


DETECTORS = {t: key(t) for t in ("C-V", "C-VS", "C-IDIOM", "C-ADJ", "C-PREP", "C-POS", "C-ABBR",
                                 "C-AMBIG", "C-NOUN", "T-V", "T-OTHER")}
DETECTORS["ALL"] = _n.make(lambda w: True)
DETECTORS["X-populate"] = _n.make(lambda w: w == "populate")
DETECTORS["X-unescape"] = _n.make(lambda w: w == "unescape")
