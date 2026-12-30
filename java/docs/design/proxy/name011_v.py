"""NAME-011 buckets of failing first words, by my own judgement of the words seen. Throwaway.
V      base verbs that are not on the pinned list
VS     third-person verb forms (starts, equals ...) that are not on the list
IDIOM  builder, on, new
ALL    every failing method (check against the overall total)
OTHER  all the rest: nouns, adjectives, participles and words I have not looked at
Exact words: authenticate, authenticator, authenticated, attribute, attributes, equals, setup."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

V = set("""recycle destroy deploy undeploy escape unescape populate expire unload acquire clean evict fuse
ingest indent look lookup logout mutate moderate prepend preserve pad permit reindex rewind refill
resize retrieve setup tidy quote rebase unmark chomp each probe cast escalate mkdir reuse assemble
decorate obtain persist exclude activate manage migrate withdraw forget deny prevent estimate follow
serialise allow fix guess finalise authenticate reauthen customiz deregist deserial decompre
synchron synthesi transcri uninstal unconsum reactiva reconfig substitu replicat interrup construc
authenti""".split())
VS = {"starts", "ends", "equals", "wants", "does", "exists"}
IDIOM = {"builder", "on", "new"}


def bucket(w):
    return w in V or w[:8] in V


def exact(word):
    return _n.make(lambda w: w == word)


DETECTORS = {
    "ALL": _n.make(lambda w: True),
    "V": _n.make(lambda w: bucket(w) and w not in VS),
    "VS": _n.make(lambda w: w in VS),
    "IDIOM": _n.make(lambda w: w in IDIOM),
    "OTHER": _n.make(lambda w: not bucket(w) and w not in VS and w not in IDIOM),
    "X-authenticate": exact("authenticate"),
    "X-authenticator": exact("authenticator"),
    "X-authenticated": exact("authenticated"),
    "X-attribute": exact("attribute"),
    "X-attributes": exact("attributes"),
    "X-equals": exact("equals"),
    "X-setup": exact("setup"),
}
