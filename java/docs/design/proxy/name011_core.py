"""Throwaway rough detector for JAV-NAME-011 (verb-first method name), task java-proxy-3. Not checker code.

Loads the shared helpers of rerun_core.py. A detector reads the text it is given and returns
numbers; for the real rule keys these are 1-based line numbers. Word-count keys also return
line numbers. Discovery keys (name starting NAME011-disc) return the first word encoded two
digits a letter (a=01 ... z=26, first 8 letters), so a sample shows the words. A detector that
raises returns [0].
"""
import importlib.util
import os
import re
from types import SimpleNamespace as NS

_spec = importlib.util.spec_from_file_location(
    "rerun_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rerun_core.py"))
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)

VERBS = set("""accept add adjust advance allocate analyze append apply as assert assign attach await bind
build calculate call can cancel change check clear clone close collect commit compare compile complete
compute configure connect consume contains convert copy count create decode decrement define delete
deliver derive describe detach detect disable discard disconnect dispatch display do drain drop emit
enable encode end ensure enter evaluate execute exit expand expect export extend extract fail fetch
fill filter find finish fire flatten flush fold format forward from generate get grant group handle has
hash hide hold ignore import include increment index init initialize inject insert inspect install
intern invalidate invoke is join keep launch limit link list listen load locate lock log make map mark
match matches merge move normalize notify of offer open order overwrite parse pause peek perform pick
poll pop post prepare print process produce publish pull push put query queue raise read rebuild
receive record reduce refresh register reject release reload remove rename render repeat replace
report request require reset resolve restore resume retain retry return reverse rewrite roll round
route run sanitize save scan schedule search select send serialize set shift should show shutdown
sign skip sleep slice sort split start stop store stream strip submit subscribe supply swap sync take
terminate test throw to toggle trace track transfer transform translate trim truncate try unbind
unlock unregister unwrap update upgrade use validate verify visit wait wake walk warn watch with wrap
write""".split())

HDR2 = re.compile(core.HDR.pattern[:-2] + r"(?P<term>\{|;)", re.X)
KW = core.KW


def _fields(c, t):
    cache = c.__dict__.setdefault("fcache", {})
    if t.open in cache:
        return cache[t.open]
    names = set()
    for sg in core.members(c, t.open, t.close):
        if sg.kind == "stmt" and core.stmt_kind(sg) == "field":
            n = core.field_name(sg)
            if n:
                names.add(n)
    if t.kind == "record":
        pm = re.match(r"\s*(?:<[^>]*>)?\s*\((.*)\)", t.header, re.S)
        if pm:
            names |= set(core.param_names(pm.group(1)))
    cache[t.open] = names
    return names


def failing(c):
    """List of (line, name, first word) of the methods that fail NAME-011."""
    if c.test:
        return []
    out = []
    for m in HDR2.finditer(c.b):
        name, ret = m.group("name"), m.group("ret")
        if ret is None or name in KW or ret in KW or ret in ("record", "class", "interface", "enum"):
            continue
        pos = m.start("name")
        if m.group("term") == "{":
            if (m.end() - 1) not in c.match:
                continue
        elif core.in_body(c, pos):
            continue
        t = core.owner(c, pos)
        if t is None:
            continue
        if re.search(r"@Override\b", m.group("mods")) or name == "main":
            continue
        if t.name.endswith("Builder"):
            continue
        if not m.group("params").strip() and name in _fields(c, t):
            continue
        first = re.match(r"[^A-Z0-9]*", name).group(0)
        if first in VERBS:
            continue
        out.append((core.line(c, pos), name, first))
    return out


def enc(word):
    return int("".join("%02d" % (ord(ch) - 96 if "a" <= ch <= "z" else 0) for ch in word[:8]) or "0")


PKG = {
    "petclinic": r"^\s*package\s+org\.springframework\.samples\.petclinic",
    "jsoup": r"^\s*package\s+org\.jsoup",
    "langchain4j": r"^\s*package\s+dev\.langchain4j",
    "tomcat": r"^\s*package\s+org\.apache\.",
}


def make(select, encode=False, repo=None):
    def run(text):
        try:
            c = core.ctx(text)
            if repo and not re.search(PKG[repo], c.b, re.M):
                return []
            hits = [h for h in failing(c) if select(h[2])]
            if encode:
                return [enc(h[2]) for h in hits]
            return sorted({h[0] for h in hits})
        except Exception:
            return [0]
    return run
