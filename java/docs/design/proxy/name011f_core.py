"""Throwaway rough detector for JAV-NAME-011 on its FINAL text, task java-proxy-4. Not checker code.

Same method as name011_core.py (it loads that file for the helpers) with the final verb list
(java/docs/java-standard.md, Pinned lists) and the final exemptions: equals(Object), hashCode(),
toString() with or without @Override; builder() with no parameters; a first word of on or new.
"""
import importlib.util
import os
import re

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("name011_core", os.path.join(_here, "name011_core.py"))
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
core = base.core

VERBS = set("""abort accept accumulate acquire activate add adjust advance aggregate align allocate analyse
analyze annotate append apply approve archive arrange as assemble assert assign assume attach authenticate
authorise authorize await begin bind break build bypass calculate call can cancel capture cast catch change
check chomp clean cleanup clear clone close collect combine commit compare compile complete compose
compress compute configure confirm connect construct consume contains continue convert copy count create
customise customize cut debug decide decode decompress decorate decrement decrypt defer define delete
deliver deny deploy deregister derive describe destroy detach detect determine digest disable discard
disconnect dismiss dispatch display divide do does download drain drop emit enable encode encrypt end ends
enforce enqueue enrich ensure enter enumerate erase escalate escape establish estimate evaluate evict
examine exclude execute exists exit expand expect expire export expose extend extract fail fetch fill
filter finalise finalize find finish fire fix flatten flush fold follow forget format forward free freeze
from gather generate get grab grant group halt handle has hash help hide hold identify ignore import
include increment index inflate inherit init initialise initialize initiate inject insert inspect install
interpret interrupt intern introspect invalidate invert invoke is iterate join keep kill launch leave let
lift limit link list listen load locate lock log make manage map mark match matches measure merge migrate
mkdir modify monitor mount move negate negotiate normalise normalize notify obtain of offer omit open
optimise optimize order organise organize override overwrite park parse pause peek perform persist pick
poll pop populate post prefer prepare prepend preserve prevent print probe process produce promote prompt
propagate protect provide prune publish pull purge push put query queue raise reach read rebase rebind
rebuild receive reclaim recognise recognize recompute reconfigure reconnect record recover recreate
recycle redirect reduce refer reflect refresh refuse regenerate register rehash reinitialize reject relay
release reload remap remember remove rename render repeat replace replicate report request require rerun
reschedule reserve reset resize resolve respond restart restore resume retain retrieve retry return reuse
reverse revert revoke rewrite roll rollback rotate round route run sanitise sanitize save scan schedule
scrub seal search seek select send separate serialise serialize set setup shift should show shrink shuffle
shutdown sign simplify skip sleep slice solve sort spawn specify split spread start starts stop store
stream strip submit subscribe substitute suggest summarise summarize supply suppress suspend swap sync
synchronise synchronize take tear teardown terminate test throw to toggle tokenize tolerate trace track
transfer transform transition translate traverse trigger trim truncate try tune unbind unescape uninstall
unlock unmanage unmark unmount unpack unregister unset unsubscribe unwind unwrap unzip update upgrade
upload use utilise utilize validate verify visit vote wait wake walk wants warn watch with withdraw wipe
wrap write zip""".split())

HDR2 = base.HDR2
KW = base.KW
_fields = base._fields
enc = base.enc
PKG = base.PKG

_EQ = re.compile(r"\s*(?:final\s+)?(?:java\.lang\.)?Object\s+\w+\s*$")


def failing(c):
    """List of (line, name, first word) of the methods that fail the final NAME-011."""
    if c.test:
        return []
    out = []
    for m in HDR2.finditer(c.b):
        name, ret, params = m.group("name"), m.group("ret"), m.group("params")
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
        no_params = not params.strip()
        if (name == "equals" and _EQ.match(params)) or (name in ("hashCode", "toString") and no_params):
            continue
        if name == "builder" and no_params:
            continue
        if no_params and name in _fields(c, t):
            continue
        first = re.match(r"[^A-Z0-9]*", name).group(0)
        if first in VERBS or first in ("on", "new"):
            continue
        out.append((core.line(c, pos), name, first))
    return out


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
