"""Throwaway rough detectors for the Part 2 candidate rules, task java-proxy-part2. Not checker code.

Loads the shared helpers of rerun_core.py (a sibling file, read once at load time). Each detector
reads only the text it is given and returns 1-based line numbers, one per finding (no de-duplication).
A detector that raises returns [] and marks the file in FAILED; the ERR- keys of the thin files report it.
At load, every rule is run on its own Fails and Passes examples (SELFTEST); a failure stops the load.
"""
import importlib.util
import os
import re
from types import SimpleNamespace as NS

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("rerun_core", os.path.join(_here, "rerun_core.py"))
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)

b_of = lambda c: c.b  # noqa: E731

REPO = {
    "petclinic": r"^\s*package\s+org\.springframework\.samples\.petclinic",
    "jsoup": r"^\s*package\s+org\.jsoup",
    "langchain4j": r"^\s*package\s+dev\.langchain4j",
    "tomcat": r"^\s*package\s+org\.apache\.",
}
REPOS = ("petclinic", "jsoup", "langchain4j", "tomcat")

ALL = {}
FAILED = {}


def reg(key, fn, skip_test=False, lib=False, repo=None):
    """Register a detector. fn(c) returns offsets in c.b; the wrapper turns them into lines."""
    def run(text):
        try:
            c = core.ctx(text)
            if skip_test and c.test:
                return []
            if lib and (c.test or c.app):
                return []
            if repo and not re.search(REPO[repo], c.b, re.M):
                return []
            return [core.line(c, o) for o in fn(c)]
        except Exception:
            FAILED[key] = text
            return []
    ALL[key] = run
    return run


def jdk(c, name, pkg):
    """JDK name: single-type import of pkg.name, or java.lang with no other declaration (strict)."""
    if name in core.typenames(c):
        return False
    for s, f, _ in c.imports:
        if not s and f.endswith("." + name):
            return f == pkg + "." + name
    return pkg == "java.lang"


def match_paren(b, i):
    return core.match_paren(b, i)


def split_commas(s):
    out, d, cur = [], 0, []
    for ch in s:
        if ch in "([{<":
            d += 1
        elif ch in ")]}>":
            d -= 1
        if ch == "," and d == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def args_of(c, open_paren):
    pe = match_paren(c.b, open_paren)
    if pe is None:
        return None, None
    inner = c.b[open_paren + 1:pe]
    if not inner.strip():
        return [], pe
    return [a for a in split_commas(inner)], pe


STR = re.compile(r'"[^"]*"')
UPPER = re.compile(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*")
QNAME = re.compile(r"[A-Za-z_]\w*(?:\s*\.\s*[A-Za-z_]\w*)*")


def strip_parens(s):
    s = s.strip()
    while s.startswith("(") and match_paren(s, 0) == len(s) - 1:
        s = s[1:-1].strip()
    return s


def is_const(op):
    op = strip_parens(op)
    if op.startswith('"') and op.endswith('"') and len(op) >= 2:
        return True
    if QNAME.fullmatch(op):
        return bool(UPPER.fullmatch(re.split(r"\s*\.\s*", op)[-1]))
    return False


def split_plus(s):
    out, d, cur = [], 0, []
    n = len(s)
    for i, ch in enumerate(s):
        if ch in "([{":
            d += 1
        elif ch in ")]}":
            d -= 1
        if ch == "+" and d == 0:
            if (i + 1 < n and s[i + 1] == "+") or (i > 0 and s[i - 1] == "+"):
                cur.append(ch)
                continue
            if not "".join(cur).strip():  # unary plus
                cur.append(ch)
                continue
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


# ---------------------------------------------------------------- FLOW-009
def enum_consts(c):
    if c.__dict__.get("econ") is not None:
        return c.econ
    d = {}
    for t in core.types(c):
        if t.kind != "enum":
            continue
        body = c.b[t.open + 1:t.close]
        depth, items, cur = 0, [], []
        for ch in body:
            if ch in "({[":
                depth += 1
            elif ch in ")}]":
                depth -= 1
            if depth == 0 and ch == ";":
                break
            if depth == 0 and ch == ",":
                items.append("".join(cur))
                cur = []
                continue
            cur.append(ch)
        items.append("".join(cur))
        names = []
        for it in items:
            m = re.match(r"\s*([A-Za-z_]\w*)", core.strip_ann(it))
            if m:
                names.append(m.group(1))
        d[t.name] = names
    c.econ = d
    return d


def switch_statements(c):
    b = c.b
    for m in re.finditer(r"\bswitch\s*\(", b):
        po = m.end() - 1
        pe = match_paren(b, po)
        if pe is None:
            continue
        j = pe + 1
        while j < len(b) and b[j].isspace():
            j += 1
        if j >= len(b) or b[j] != "{":
            continue
        cb = c.match.get(j)
        if cb is None:
            continue
        k = m.start() - 1
        while k >= 0 and b[k].isspace():
            k -= 1
        prev = b[k] if k >= 0 else ";"
        yield NS(start=m.start(), ob=j, cb=cb, stmt=prev in ";{}:)")


def switch_labels(c, sw):
    """(items, has_default) from the labels of the switch's own body."""
    b = c.b
    depth, i, items, has_default = 0, sw.ob + 1, [], False
    while i < sw.cb:
        ch = b[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif depth == 0 and ch in "cd" and not (b[i - 1].isalnum() or b[i - 1] in "_$."):
            m = re.compile(r"(case|default)\b").match(b, i)
            if m:
                if m.group(1) == "default":
                    rest = b[m.end():m.end() + 8].lstrip()
                    if rest.startswith("->") or (rest.startswith(":") and not rest.startswith("::")):
                        has_default = True
                    i = m.end()
                    continue
                j, pd = m.end(), 0
                while j < sw.cb:
                    cj = b[j]
                    if cj in "([":
                        pd += 1
                    elif cj in ")]":
                        pd -= 1
                    elif pd == 0 and b.startswith("->", j):
                        break
                    elif pd == 0 and cj == ":" and not b.startswith("::", j) and b[j - 1] != ":":
                        break
                    j += 1
                for it in split_commas(b[m.end():j]):
                    s = it.strip()
                    if s == "default":
                        has_default = True
                    elif s and s != "null":
                        items.append(s)
                i = j
                continue
        i += 1
    return items, has_default


def flow009_class(c):
    """Yield (sw, category, finding) for each switch statement."""
    consts = enum_consts(c)
    for sw in switch_statements(c):
        if not sw.stmt:
            continue
        items, has_default = switch_labels(c, sw)
        if not items:
            continue
        if all(STR.fullmatch(s) for s in items):
            yield sw, "string", not has_default
        elif all(QNAME.fullmatch(s) for s in items):
            names = {re.split(r"\s*\.\s*", s)[-1] for s in items}
            enum = next((e for e, cs in consts.items() if names <= set(cs)), None)
            if enum is None:
                yield sw, "ident-other", False
            else:
                complete = names == set(consts[enum])
                yield sw, "enum-complete" if complete else "enum", (not has_default) and not complete
        else:
            yield sw, "other", False


def flow009(c, cats=("string", "enum")):
    return [sw.start for sw, cat, bad in flow009_class(c) if bad and cat in cats]


def flow009_ctl(c, cat, any_default=None):
    out = []
    for sw, k, bad in flow009_class(c):
        if k != cat:
            continue
        items, hd = switch_labels(c, sw)
        if any_default is None or hd == any_default:
            out.append(sw.start)
    return out


reg("JAV-FLOW-009", flow009)
reg("JAV-FLOW-009-string", lambda c: flow009(c, ("string",)))
reg("JAV-FLOW-009-enum", lambda c: flow009(c, ("enum",)))
reg("FLOW-009-ctl-string-all", lambda c: flow009_ctl(c, "string"))
reg("FLOW-009-ctl-string-withdefault", lambda c: flow009_ctl(c, "string", True))
reg("FLOW-009-ctl-enum-partial-all", lambda c: flow009_ctl(c, "enum"))
reg("FLOW-009-ctl-enum-complete", lambda c: flow009_ctl(c, "enum-complete"))
reg("FLOW-009-ctl-ident-other", lambda c: flow009_ctl(c, "ident-other"))


# ---------------------------------------------------------------- FLOW-010
def blank_nested(s):
    """Replace braces' contents and lambda bodies by spaces (same length)."""
    out = list(s)
    n = len(s)
    i = 0
    while i < n:
        ch = s[i]
        if ch == "{":
            d, j = 0, i
            while j < n:
                if s[j] == "{":
                    d += 1
                elif s[j] == "}":
                    d -= 1
                    if d == 0:
                        break
                j += 1
            for q in range(i, min(j + 1, n)):
                out[q] = " "
            i = j + 1
        elif s.startswith("->", i):
            d, j = 0, i + 2
            while j < n:
                if s[j] in "([{":
                    d += 1
                elif s[j] in ")]}":
                    d -= 1
                    if d < 0:
                        break
                elif s[j] == "," and d == 0:
                    break
                j += 1
            for q in range(i, min(j, n)):
                out[q] = " "
            i = j
        else:
            i += 1
    return "".join(out)


ASSIGN = re.compile(r"(?<![=!<>])=(?!=)|(?<![<>])(?:\+|-|\*|/|%|&|\||\^)=|<<=|>>>=|>>=")
LITERAL = r"(?:null|true|false|-?\s*\d[\w.]*|'[^']*')"


def read_idiom(cond):
    s = cond.strip()
    if s.startswith("("):
        e = match_paren(s, 0)
        if e is not None and ASSIGN.search(s[1:e]) and re.fullmatch(r"\s*(?:!=|==)\s*" + LITERAL + r"\s*", s[e + 1:]):
            return True
    m = re.match(r"\s*" + LITERAL + r"\s*(?:!=|==)\s*(\()", s)
    if m:
        e = match_paren(s, m.start(1))
        if e is not None and s[e + 1:].strip() == "" and ASSIGN.search(s[m.start(1) + 1:e]):
            return True
    return False


def conditions(c):
    """Yield (kind, cond_start_offset, cond_text)."""
    b = c.b
    for m in re.finditer(r"\b(if|while|for)\s*\(", b):
        o = m.end() - 1
        e = match_paren(b, o)
        if e is None:
            continue
        kw = m.group(1)
        inner = b[o + 1:e]
        if kw == "for":
            parts, d, cur = [], 0, []
            for ch in inner:
                if ch in "([{":
                    d += 1
                elif ch in ")]}":
                    d -= 1
                if ch == ";" and d == 0:
                    parts.append("".join(cur))
                    cur = []
                else:
                    cur.append(ch)
            parts.append("".join(cur))
            if len(parts) == 3:
                yield "for", o + 1 + len(parts[0]) + 1, parts[1]
        elif kw == "while":
            rest = b[e + 1:e + 40].lstrip()
            yield ("do" if rest.startswith(";") else "while"), o + 1, inner
        else:
            yield "if", o + 1, inner
    for m in re.finditer(r"\?", b):
        i = m.start()
        k = i - 1
        while k >= 0 and b[k].isspace():
            k -= 1
        if k < 0 or b[k] in "<,(" or not (b[k].isalnum() or b[k] in "_)]'\""):
            continue
        nxt = b[i + 1:i + 9].lstrip()
        if nxt.startswith(">") or nxt.startswith("extends") or nxt.startswith("super"):
            continue
        d, j = 0, i - 1
        while j >= 0:
            ch = b[j]
            if ch in ")]}":
                d += 1
            elif ch in "([{":
                if d == 0:
                    break
                d -= 1
            elif d == 0 and (ch in ",;:?" or (ch == "=" and b[j - 1] not in "=!<>" and b[j + 1:j + 2] != "=")):
                break
            j -= 1
        cond = re.sub(r"^\s*(?:return|yield|throw)\s+", "", b[j + 1:i])
        yield "ternary", j + 1, cond


def flow010(c, kinds=None, exempt=True):
    out = []
    for kind, start, cond in conditions(c):
        if kinds and kind not in kinds:
            continue
        if exempt and kind == "while" and read_idiom(cond):
            continue
        text = blank_nested(cond)
        for m in ASSIGN.finditer(text):
            out.append(start + m.start())
    return out


def flow010_exempted(c):
    return [start for kind, start, cond in conditions(c) if kind == "while" and read_idiom(cond)
            and ASSIGN.search(blank_nested(cond))]


def flow010_idiom_with_more(c):
    """while conditions with an assignment that are not the exempt form but contain a read-like `(x = y) != null`."""
    out = []
    for kind, start, cond in conditions(c):
        if kind == "while" and not read_idiom(cond) and re.search(r"\(\s*[\w.\[\]]+\s*=\s*[^=][^()]*(?:\([^()]*\))?[^()]*\)\s*(?:!=|==)\s*" + LITERAL, cond):
            out.append(start)
    return out


reg("JAV-FLOW-010", lambda c: flow010(c))
reg("JAV-FLOW-010-noexempt", lambda c: flow010(c, exempt=False))
for _k in ("if", "while", "for", "do", "ternary"):
    reg("FLOW-010-" + _k, (lambda kk: lambda c: flow010(c, (kk,)))(_k))
reg("FLOW-010-exempted-while", flow010_exempted)
reg("FLOW-010-while-idiom-plus-more", flow010_idiom_with_more)


# ---------------------------------------------------------------- FLOW-011
def block_owner(c, o):
    b = c.b
    j = o - 1
    while j >= 0 and b[j].isspace():
        j -= 1
    if j < 0:
        return None
    if b[j] == ")":
        k, d = j, 0
        while k >= 0:
            if b[k] == ")":
                d += 1
            elif b[k] == "(":
                d -= 1
                if d == 0:
                    break
            k -= 1
        w = re.search(r"([A-Za-z_]\w*)\s*$", b[max(0, k - 40):k])
        word = w.group(1) if w else ""
        if word in ("if", "for", "while", "synchronized", "try"):
            return word
        return None
    w = re.search(r"([A-Za-z_]\w*)$", b[max(0, j - 12):j + 1])
    if w and w.group(1) in ("else", "do", "try", "finally"):
        return w.group(1)
    if b[j] in ";{}" and core.in_body(c, o):
        return "block"
    return None


def flow011(c, owners=None, comment=None):
    out = []
    for m in re.finditer(r"\{\s*\}", c.b):
        o = m.start()
        ow = block_owner(c, o)
        if ow is None:
            continue
        if owners and ow not in owners:
            continue
        has_comment = bool(c.raw[o + 1:m.end() - 1].strip())
        if comment is not None and has_comment != comment:
            continue
        out.append(o)
    return out


reg("JAV-FLOW-011", lambda c: flow011(c))
for _k in ("if", "else", "for", "while", "do", "try", "finally", "synchronized", "block"):
    reg("FLOW-011-" + _k, (lambda kk: lambda c: flow011(c, (kk,)))(_k))
reg("FLOW-011-withcomment", lambda c: flow011(c, comment=True))
reg("FLOW-011-nocomment", lambda c: flow011(c, comment=False))


# ---------------------------------------------------------------- CLS-007
UNUSED_EXEMPT = {"serialVersionUID", "readObject", "readObjectNoData", "readResolve", "writeObject",
                 "writeReplace"}


def cls007(c, which=None):
    out = []
    b = c.b
    for t in core.types(c):
        for sg in core.members(c, t.open, t.close):
            if sg.kind == "stmt":
                if core.stmt_kind(sg) != "field":
                    continue
                head = re.split(r"=(?!=)", sg.text)[0]
                if not re.search(r"\bprivate\b", head) or "@" in head:
                    continue
                name = core.field_name(sg)
                kind = "field"
            elif sg.sub == "method":
                head = sg.head
                if not re.search(r"\bprivate\b", head) or "@" in head:
                    continue
                hm = re.search(r"([A-Za-z_]\w*)\s*\(", core.strip_ann(head))
                if not hm:
                    continue
                name = hm.group(1)
                if name == t.name:
                    continue
                kind = "method"
            else:
                continue
            if not name or name in UNUSED_EXEMPT or (which and kind != which):
                continue
            if len(re.findall(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])", b)) <= 1:
                nm = re.search(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])", b[sg.s:sg.e])
                out.append(sg.s + (nm.start() if nm else 0))
    return out


reg("JAV-CLS-007", cls007)
reg("CLS-007-field", lambda c: cls007(c, "field"))
reg("CLS-007-method", lambda c: cls007(c, "method"))


# ---------------------------------------------------------------- NAME-012 and TYPE-005
HDR2 = re.compile(core.HDR.pattern[:-2] + r"(?P<term>\{|;)", re.X)
_FIELDS = {}


def fields_of(c, t):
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


def first_word(name):
    return re.match(r"[^A-Z0-9_]*", name).group(0)


def name012_hits(c):
    out = []
    for m in HDR2.finditer(c.b):
        name, ret, params = m.group("name"), m.group("ret"), m.group("params")
        if ret != "boolean" or name in core.KW or params.strip():
            continue
        pos = m.start("name")
        if m.group("term") == "{":
            if (m.end() - 1) not in c.match:
                continue
        elif core.in_body(c, pos):
            continue
        t = core.owner(c, pos)
        if t is None or t.kind == "@interface":
            continue
        if re.search(r"@Override\b", m.group("mods")) or t.name.endswith("Builder"):
            continue
        if name in fields_of(c, t):
            continue
        out.append((pos, name, first_word(name)))
    return out


def name012(c, select=None):
    return [p for p, n, w in name012_hits(c)
            if w not in ("is", "has", "can", "should", "try") and (select is None or select(w))]


def enc(word):
    return int("".join("%02d" % (ord(ch) - 96 if "a" <= ch <= "z" else 0) for ch in word[:8]) or "0")


reg("JAV-NAME-012", lambda c: name012(c), skip_test=True)
reg("NAME-012-ctl-allboolnoparam", lambda c: [p for p, n, w in name012_hits(c)], skip_test=True)


def _name012_words(text):
    try:
        c = core.ctx(text)
        if c.test:
            return []
        return [enc(w) for p, n, w in name012_hits(c) if w not in ("is", "has", "can", "should", "try")]
    except Exception:
        return []


ALL["NAME-012-words"] = _name012_words


def type005(c, inbody=False):
    out = []
    b = c.b
    typ = core.typenames(c)
    pat = re.compile(r"(?<![\w.$])((?:[A-Za-z_]\w*\s*\.\s*)*([A-Za-z_]\w*Impl))" + core.TA +
                     r"(?:\s*\[\s*\])*(?:\s*\.\.\.)?\s+([A-Za-z_]\w*)\s*(=|;|,|\)|\(|:)")
    for m in pat.finditer(b):
        if m.group(2) in typ:
            continue
        pre = b[max(0, m.start() - 20):m.start()]
        if re.search(r"(?:instanceof|new|catch\s*\(|class|extends|implements|throws|import|package)\s*(?:final\s+)?$", pre):
            continue
        local = core.in_body(c, m.start())
        if local and not inbody:
            continue
        if not local and inbody:
            continue
        out.append(m.start())
    return out


reg("JAV-TYPE-005", lambda c: type005(c), skip_test=True)
reg("TYPE-005-ctl-locals", lambda c: type005(c, inbody=True), skip_test=True)
reg("TYPE-005-ctl-anyImplToken", lambda c: [m.start() for m in re.finditer(r"\b\w+Impl\b", c.b)], skip_test=True)


# ---------------------------------------------------------------- API-007
def api007(c):
    out = []
    ok = jdk(c, "System", "java.lang")
    for m in re.finditer(r"(?<![\w$])(?:java\s*\.\s*lang\s*\.\s*)?System\s*\.\s*(?:out|err)(?![\w$])", c.b):
        if m.group(0).startswith("java") or ok:
            out.append(m.start())
    return out


reg("JAV-API-007", api007, lib=True)
reg("API-007-anykind", api007)
reg("API-007-apps", lambda c: api007(c) if c.app else [])
reg("API-007-tests", lambda c: api007(c) if c.test else [])
for _r in REPOS:
    reg("API-007-" + _r, api007, lib=True, repo=_r)
reg("API-007-err", lambda c: [o for o in api007(c) if re.match(r"(?:java\s*\.\s*lang\s*\.\s*)?System\s*\.\s*err", c.b[o:o + 40])],
    lib=True)


# ---------------------------------------------------------------- API-009
def api009(c, name=None):
    pat = r"\.\s*(toLowerCase|toUpperCase)\s*\(\s*\)"
    return [m.start() for m in re.finditer(pat, c.b) if name is None or m.group(1) == name]


reg("JAV-API-009", api009)
reg("API-009-lower", lambda c: api009(c, "toLowerCase"))
reg("API-009-upper", lambda c: api009(c, "toUpperCase"))
reg("API-009-ctl-withlocale", lambda c: [m.start() for m in re.finditer(
    r"\.\s*(?:toLowerCase|toUpperCase)\s*\(\s*[^\s)]", c.b)])
reg("API-009-testfiles", lambda c: api009(c) if c.test else [])
for _r in REPOS:
    reg("API-009-" + _r, api009, repo=_r)


# ---------------------------------------------------------------- API-010
KWT = core.KW | {"instanceof", "extends", "implements", "static", "final", "import", "package", "throws", "break",
                 "continue", "int", "long", "short", "char", "boolean", "float", "double", "byte", "void"}


def decl_types(c, name):
    key = ("dt", name)
    cache = c.__dict__.setdefault("dtcache", {})
    if key in cache:
        return cache[key]
    pat = re.compile(r"(?<![\w.$])([A-Za-z_][\w.]*(?:\s*<(?:[^<>;(){}]|<[^<>;(){}]*>)*>)?(?:\s*\[\s*\])*(?:\s*\.\.\.)?)\s+"
                     + re.escape(name) + r"\s*(?=[=;,):])")
    res = []
    for m in pat.finditer(c.b):
        t = re.sub(r"\s+", "", m.group(1))
        if t in core.KW or t in ("instanceof", "extends", "implements", "else", "final", "static", "import",
                                 "package", "throws", "case"):
            continue
        res.append((m.start(), t))
    # primitive-typed declarations are caught by the same pattern except `byte[]`, which starts with a keyword-like word
    pat2 = re.compile(r"(?<![\w.$])((?:byte|int|long|short|char|boolean|float|double)(?:\s*\[\s*\])*(?:\s*\.\.\.)?)\s+"
                      + re.escape(name) + r"\s*(?=[=;,):])")
    seen = {p for p, _ in res}
    for m in pat2.finditer(c.b):
        if m.start() not in seen:
            res.append((m.start(), re.sub(r"\s+", "", m.group(1))))
    res.sort()
    cache[key] = res
    return res


def api010(c, form=None):
    out = []
    b = c.b
    if form in (None, "getbytes"):
        out += [m.start() for m in re.finditer(r"\.\s*getBytes\s*\(\s*\)", b)]
    if form in (None, "filereader", "filewriter"):
        for m in re.finditer(r"(?<![\w$])new\s+(?:java\s*\.\s*io\s*\.\s*)?(FileReader|FileWriter)\s*\(", b):
            n = m.group(1)
            if form and form != n.lower():
                continue
            if not (m.group(0).replace(" ", "").find("java.io.") >= 0 or jdk(c, n, "java.io")):
                continue
            args, pe = args_of(c, m.end() - 1)
            if args is None:
                continue
            if len(args) == 1 or (len(args) == 2 and args[1].strip() in ("true", "false")):
                out.append(m.start())
    if form in (None, "newstring"):
        if jdk(c, "String", "java.lang"):
            for m in re.finditer(r"(?<![\w$])new\s+String\s*\(\s*(?:this\s*\.\s*)?([A-Za-z_]\w*)\s*\)", b):
                ds = decl_types(c, m.group(1))
                if ds and all(t in ("byte[]", "byte...") for _, t in ds):
                    out.append(m.start())
    return out


reg("JAV-API-010", lambda c: api010(c))
reg("API-010-getbytes", lambda c: api010(c, "getbytes"))
reg("API-010-filereader", lambda c: api010(c, "filereader"))
reg("API-010-filewriter", lambda c: api010(c, "filewriter"))
reg("API-010-newstring", lambda c: api010(c, "newstring"))
reg("API-010-ctl-getBytes-withargs", lambda c: [m.start() for m in re.finditer(r"\.\s*getBytes\s*\(\s*[^\s)]", c.b)])
reg("API-010-ctl-anyNewString", lambda c: [m.start() for m in re.finditer(r"new\s+String\s*\(", c.b)])
reg("API-010-testfiles", lambda c: api010(c) if c.test else [])
for _r in REPOS:
    reg("API-010-" + _r, api010, repo=_r)


# ---------------------------------------------------------------- SEC-002, SEC-003, SEC-004
def sec002(c, algo=None):
    out = []
    if not (jdk(c, "MessageDigest", "java.security")):
        fq = True
    else:
        fq = False
    for m in re.finditer(r"(?<![\w$.])((?:java\s*\.\s*security\s*\.\s*)?MessageDigest)\s*\.\s*getInstance\s*\(\s*\"", c.b):
        if "java" not in m.group(1) and fq:
            continue
        q = m.end() - 1
        lit = re.match(r'"([^"]*)"', c.raw[q:q + 40])
        if not lit:
            continue
        v = lit.group(1).upper()
        if v in ("MD2", "MD4", "MD5", "SHA-1", "SHA1") and (algo is None or algo(v)):
            out.append(m.start())
    return out


reg("JAV-SEC-002", sec002)
reg("SEC-002-md5", lambda c: sec002(c, lambda v: v == "MD5"))
reg("SEC-002-sha1", lambda c: sec002(c, lambda v: v in ("SHA-1", "SHA1")))
reg("SEC-002-ctl-anyGetInstance", lambda c: [m.start() for m in re.finditer(
    r"MessageDigest\s*\.\s*getInstance\s*\(", c.b)])
reg("SEC-002-ctl-anyMessageDigestToken", lambda c: [m.start() for m in re.finditer(r"\bMessageDigest\b", c.b)])
reg("SEC-002-ctl-literalInstanceNotBanned", lambda c: [m.start() for m in re.finditer(
    r"MessageDigest\s*\.\s*getInstance\s*\(\s*\"", c.b)])
for _r in REPOS:
    reg("SEC-002-" + _r, sec002, repo=_r)


def sec003(c):
    ok = jdk(c, "ObjectInputStream", "java.io")
    return [m.start(2) for m in re.finditer(r"(?<![\w$])new\s+((?:java\s*\.\s*io\s*\.\s*)?)(ObjectInputStream)\s*\(", c.b)
            if m.group(1) or ok]


reg("JAV-SEC-003", sec003)
reg("SEC-003-ctl-anyToken", lambda c: [m.start() for m in re.finditer(r"\bObjectInputStream\b", c.b)])
reg("SEC-003-ctl-extendsOIS", lambda c: [m.start() for m in re.finditer(r"extends\s+ObjectInputStream\b", c.b)])
for _r in REPOS:
    reg("SEC-003-" + _r, sec003, repo=_r)

QUERY_CALL = re.compile(r"(?<![\w$])(?:(?<=\.)\s*)?(executeQuery|executeUpdate|executeLargeUpdate|prepareStatement|"
                        r"prepareCall|createQuery|createNativeQuery)\s*\(")


def query_calls(c):
    for m in QUERY_CALL.finditer(c.b):
        k = m.start() - 1
        while k >= 0 and c.b[k].isspace():
            k -= 1
        prev = c.b[k] if k >= 0 else ";"
        if not (prev == "." or prev in ";{}(=,:!?&|" or c.b[max(0, k - 5):k + 1].endswith("return")):
            continue
        args, pe = args_of(c, m.end() - 1)
        if args:
            yield m, args


def sec004_bad(arg):
    a = strip_parens(arg)
    ops = split_plus(a)
    if len(ops) >= 2 and any(not is_const(o) for o in ops):
        return "concat"
    fm = re.match(r"String\s*\.\s*format\s*\(", a)
    if fm:
        pe = match_paren(a, fm.end() - 1)
        if pe is not None and pe == len(a) - 1:
            inner = split_commas(a[fm.end():pe])
            if any(not is_const(x) for x in inner):
                return "format"
    if re.search(r"\.\s*formatted\s*\(", a):
        idx = a.rfind(".formatted")
        po = a.find("(", idx)
        pe = match_paren(a, po) if po >= 0 else None
        if pe is not None and pe == len(a) - 1:
            vals = split_commas(a[po + 1:pe])
            if any(v.strip() and not is_const(v) for v in vals):
                return "formatted"
    return None


def sec004(c, form=None):
    out = []
    for m, args in query_calls(c):
        k = sec004_bad(args[0])
        if k and (form is None or k == form):
            out.append(m.start(1))
    return out


reg("JAV-SEC-004", sec004)
reg("SEC-004-concat", lambda c: sec004(c, "concat"))
reg("SEC-004-format", lambda c: sec004(c, "format"))
reg("SEC-004-ctl-allQueryCalls", lambda c: [m.start() for m, a in query_calls(c)])
reg("SEC-004-ctl-allQueryCallsAnyArg", lambda c: [m.start() for m in QUERY_CALL.finditer(c.b)])
for _r in REPOS:
    reg("SEC-004-" + _r, sec004, repo=_r)


# ---------------------------------------------------------------- IDIOM-011
def head_kind(c, o):
    b = c.b
    j = o - 1
    while j >= 0 and b[j].isspace():
        j -= 1
    if j < 0:
        return "stop", None
    if j >= 1 and b[j - 1:j + 1] == "->":
        return "lambda", None
    if b[j] == ")":
        k, d = j, 0
        while k >= 0:
            if b[k] == ")":
                d += 1
            elif b[k] == "(":
                d -= 1
                if d == 0:
                    break
            k -= 1
        w = re.search(r"([A-Za-z_]\w*)\s*$", b[max(0, k - 40):k])
        word = w.group(1) if w else ""
        if word in ("for", "while"):
            return "loop", word
        if word in ("if", "switch", "catch", "synchronized", "try"):
            return "ctl", word
        if re.search(r"\bnew\s+[\w.]+(?:\s*<[^()]*>)?\s*$", b[max(0, k - 80):k]):
            return "class", None
        return "stop", None
    w = re.search(r"([A-Za-z_]\w*)$", b[max(0, j - 12):j + 1])
    if w:
        if w.group(1) == "do":
            return "loop", "do"
        if w.group(1) in ("else", "try", "finally"):
            return "ctl", w.group(1)
        return "stop", None
    if b[j] in ";{}":
        return "ctl", "block"
    return "stop", None


def innermost_loop(c, pos):
    encl = sorted((o for o, e in c.match.items() if o < pos < e), reverse=True)
    for o in encl:
        kind, word = head_kind(c, o)
        if kind == "loop":
            return NS(word=word, ob=o, cb=c.match[o])
        if kind != "ctl":
            return None
    return None


def idiom011(c, loopkind=None, field=None):
    out = []
    b = c.b
    for m in re.finditer(r"(?:(?<=[;{}])|(?<=\))|\A)\s*((?:this\s*\.\s*)?([A-Za-z_]\w*))\s*\+=", b):
        pos = m.start(1)
        is_field = m.group(1).startswith("this")
        if field is not None and is_field != field:
            continue
        loop = innermost_loop(c, pos)
        if loop is None:
            continue
        if loopkind and loop.word not in loopkind:
            continue
        ds = decl_types(c, m.group(2))
        if not ds or any(t != "String" for _, t in ds):
            continue
        # loop span: from the header (approx. 200 chars before the body brace) to the closing brace
        hdr = max(0, loop.ob - 200)
        inside = [p for p, _ in ds if loop.ob < p < loop.cb or (hdr < p < loop.ob and re.search(
            r"\b(?:for|while)\s*\([^{}]*$", b[hdr:p]))]
        if inside:
            continue
        out.append(pos)
    return out


reg("JAV-IDIOM-011", idiom011, skip_test=True)
reg("IDIOM-011-for", lambda c: idiom011(c, ("for",)), skip_test=True)
reg("IDIOM-011-while", lambda c: idiom011(c, ("while",)), skip_test=True)
reg("IDIOM-011-do", lambda c: idiom011(c, ("do",)), skip_test=True)
reg("IDIOM-011-ctl-anyStringPlusEqLoop", lambda c: [m.start() for m in re.finditer(r"\+=\s*\"", c.b)], skip_test=True)


# ---------------------------------------------------------------- DOC-006
def doc_comments(c):
    for m in re.finditer(r"/\*\*(?!/).*?\*/", c.com, re.S):
        yield m


def doc006(c, strict=True):
    out = []
    for m in doc_comments(c):
        txt = m.group(0)
        if strict:
            if re.search(r"^[ \t]*\*?[ \t]*@author\b", txt, re.M):
                out.append(m.start())
        elif "@author" in txt:
            out.append(m.start())
    return out


reg("JAV-DOC-006", doc006)
reg("DOC-006-anywhere", lambda c: doc006(c, False))
reg("DOC-006-ctl-javadocs", lambda c: [m.start() for m in doc_comments(c)])
for _r in REPOS:
    reg("DOC-006-" + _r, doc006, repo=_r)

# ---------------------------------------------------------------- DOC-007
UNCHECKED = {"RuntimeException", "IllegalArgumentException", "IllegalStateException", "NullPointerException",
             "UnsupportedOperationException", "IndexOutOfBoundsException", "ArrayIndexOutOfBoundsException",
             "ClassCastException", "ArithmeticException", "NumberFormatException", "SecurityException",
             "ConcurrentModificationException", "NoSuchElementException", "UncheckedIOException", "Error",
             "AssertionError", "OutOfMemoryError"}


def doc007_items(c):
    """Yield (offset, missing_names, throws_names) for each documented covered declaration with a throws clause."""
    for m in HDR2.finditer(c.b):
        name, ret = m.group("name"), m.group("ret")
        if name in core.KW or ret in core.KW or ret in ("record", "class", "interface", "enum"):
            continue
        thr = m.group("throws")
        if not thr or not thr.strip():
            continue
        pos = m.start("name")
        if m.group("term") == "{":
            if (m.end() - 1) not in c.match:
                continue
        elif core.in_body(c, pos):
            continue
        mods = m.group("mods")
        if re.search(r"@(?:java\.lang\.)?Override\b", mods):
            continue
        t = core.owner(c, pos)
        if t is None or core.in_body(c, pos) and m.group("term") == "{" and False or not core.owner_ok(t):
            continue
        covered = bool(re.search(r"\b(public|protected)\b", mods)) or (
            t.kind in ("interface", "@interface") and not re.search(r"\b(private|static)\b", mods))
        if not covered:
            continue
        d = core.javadoc_before(c, m.start("mods"))
        if d is None or "{@inheritDoc}" in d:
            continue
        names = [x.strip().split(".")[-1] for x in thr.split(",") if x.strip()]
        tags = {x.split(".")[-1] for x in re.findall(r"@(?:throws|exception)\s+([\w.$]+)", d)}
        missing = [n for n in names if n not in tags]
        yield pos, missing, names


def doc007(c, checked_only=False):
    out = []
    seen = set()
    for pos, missing, names in doc007_items(c):
        if not missing or pos in seen:
            continue
        if checked_only and all(n in UNCHECKED for n in missing):
            continue
        seen.add(pos)
        out.append(pos)
    return out


reg("JAV-DOC-007", doc007, skip_test=False)
reg("DOC-007-checkedlooking", lambda c: doc007(c, True))
reg("DOC-007-ctl-documentedWithThrows", lambda c: [p for p, mi, n in doc007_items(c)])
reg("DOC-007-ctl-hasAnyThrowsTag", lambda c: [p for p, mi, n in doc007_items(c) if len(mi) < len(n)])
for _r in REPOS:
    reg("DOC-007-" + _r, doc007, repo=_r)


# ---------------------------------------------------------------- LAMBDA-005
CHAIN_START = re.compile(r"\.\s*(?:stream|parallelStream)\s*\(\s*\)|(?<![\w.$])Stream\s*\.\s*of\s*\(|"
                         r"(?<![\w.$])Arrays\s*\.\s*stream\s*\(")


def chain_lengths(c):
    b = c.b
    res = []
    jstream = jdk(c, "Stream", "java.util.stream")
    jarrays = jdk(c, "Arrays", "java.util")
    for m in CHAIN_START.finditer(b):
        s = m.group(0)
        if s.startswith("Stream") and not jstream:
            continue
        if s.startswith("Arrays") and not jarrays:
            continue
        if s.startswith("."):
            i = m.end()
        else:
            pe = match_paren(b, m.end() - 1)
            if pe is None:
                continue
            i = pe + 1
        n = 0
        while True:
            j = i
            while j < len(b) and b[j].isspace():
                j += 1
            if j >= len(b) or b[j] != ".":
                break
            j += 1
            while j < len(b) and b[j].isspace():
                j += 1
            if j < len(b) and b[j] == "<":
                d = 0
                while j < len(b):
                    if b[j] == "<":
                        d += 1
                    elif b[j] == ">":
                        d -= 1
                    j += 1
                    if d == 0:
                        break
                while j < len(b) and b[j].isspace():
                    j += 1
            mm = re.match(r"[A-Za-z_]\w*", b[j:j + 80])
            if not mm:
                break
            j2 = j + mm.end()
            while j2 < len(b) and b[j2].isspace():
                j2 += 1
            if j2 >= len(b) or b[j2] != "(":
                break
            pe = match_paren(b, j2)
            if pe is None:
                break
            n += 1
            i = pe + 1
        res.append((m.start(), n))
    return res


def _chains_cached(c):
    if c.__dict__.get("chains") is None:
        c.chains = chain_lengths(c)
    return c.chains


reg("JAV-LAMBDA-005", lambda c: [p for p, n in _chains_cached(c) if n > 6])
for _n in range(0, 15):
    reg("LAMBDA-005-len-%02d" % _n, (lambda nn: lambda c: [p for p, n in _chains_cached(c) if n == nn])(_n))
reg("LAMBDA-005-len-15plus", lambda c: [p for p, n in _chains_cached(c) if n >= 15])
for _k in range(3, 9):
    reg("LAMBDA-005-gt-%d" % _k, (lambda kk: lambda c: [p for p, n in _chains_cached(c) if n > kk])(_k))
reg("LAMBDA-005-all-chains", lambda c: [p for p, n in _chains_cached(c)])
for _r in REPOS:
    reg("LAMBDA-005-" + _r, lambda c: [p for p, n in _chains_cached(c) if n > 6], repo=_r)


# ---------------------------------------------------------------- ANN-001
ANNOT = re.compile(r"@[A-Za-z_][\w.]*(?:\s*\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))?")


def leading_run(text, base):
    """Offsets (start, end) of the initial run of annotations in a modifier text; and the rest."""
    p, run = 0, []
    while True:
        while p < len(text) and text[p].isspace():
            p += 1
        m = ANNOT.match(text, p)
        if not m or text.startswith("@interface", p):
            break
        run.append((base + m.start(), base + m.end(), m.group(0)))
        p = m.end()
    return run, text[p:]


def declarations(c):
    """Yield (kind, mods_start, mods_text) for types, methods and constructors."""
    for t in core.types(c):
        yield "type", t.start, t.mods
    for m in HDR2.finditer(c.b):
        name, ret = m.group("name"), m.group("ret")
        if name in core.KW or ret in core.KW or ret in ("record", "class", "interface", "enum"):
            continue
        pos = m.start("name")
        if m.group("term") == "{":
            if (m.end() - 1) not in c.match:
                continue
        elif core.in_body(c, pos):
            continue
        if core.owner(c, pos) is None:
            continue
        yield ("ctor" if ret is None else "method"), m.start("mods"), m.group("mods")


def ann001_items(c):
    seen = set()
    for kind, start, mods in declarations(c):
        run, rest = leading_run(mods, start)
        if not run:
            continue
        if kind == "method" and not rest.strip():
            continue
        for s, e, txt in run:
            if s in seen:
                continue
            seen.add(s)
            ls = c.b.rfind("\n", 0, s) + 1
            le = c.b.find("\n", e)
            le = len(c.b) if le < 0 else le
            shared = bool(c.b[ls:s].strip()) or bool(c.b[e:le].strip())
            yield s, kind, txt, shared


def ann001(c, kind=None, override=None):
    out = []
    for s, k, txt, shared in ann001_items(c):
        if not shared or (kind and k != kind):
            continue
        is_ov = txt.replace(" ", "") in ("@Override", "@java.lang.Override")
        if override is not None and is_ov != override:
            continue
        out.append(s)
    return out


reg("JAV-ANN-001", ann001)
reg("ANN-001-type", lambda c: ann001(c, "type"))
reg("ANN-001-method", lambda c: ann001(c, "method"))
reg("ANN-001-ctor", lambda c: ann001(c, "ctor"))
reg("ANN-001-override", lambda c: ann001(c, override=True))
reg("ANN-001-nonoverride", lambda c: ann001(c, override=False))
reg("ANN-001-ctl-allLeadingAnnotations", lambda c: [s for s, k, t, sh in ann001_items(c)])
for _r in REPOS:
    reg("ANN-001-" + _r, ann001, repo=_r)


# ---------------------------------------------------------------- self-test
T = "// java-kind: library\n"

SELFTEST = {
    "JAV-FLOW-009": (
        'class A { void f(String m) { switch (m) { case "fast" -> go(); case "slow" -> stop(); } } }',
        'class A { void f(String m) { switch (m) { case "fast" -> go(); default -> stop(); } } }'),
    "JAV-FLOW-010": (
        'class A { void f() { if ((match = pattern.matcher(text)).matches()) { } } }',
        'class A { void f() { while ((line = reader.readLine()) != null) { go(); } } }'),
    "JAV-FLOW-011": (
        'class A { void f() { if (ready) { } } }',
        'class A { void f() { Runnable idle = () -> { }; } }'),
    "JAV-CLS-007": (
        'class A { private int retries; void f() { } }',
        'class A { private int retries; void f() { retries = 1; } }'),
    "JAV-NAME-012": (
        'class A { boolean valid() { return true; } }',
        'class A { boolean isValid() { return true; } boolean tryLock() { return true; } }'),
    "JAV-TYPE-005": (
        'class A { private final UserServiceImpl service; }',
        'class A { private final UserService service; }'),
    "JAV-API-007": (
        'class A { void f() { System.err.println("retrying"); } }',
        'class A { void f(java.io.PrintStream out) { out.println("retrying"); } }'),
    "JAV-API-009": (
        'class A { String f(String name) { return name.toUpperCase(); } }',
        'class A { String f(String name) { return name.toUpperCase(Locale.ROOT); } }'),
    "JAV-API-010": (
        'class A { byte[] f(String text) { return text.getBytes(); } }',
        'class A { byte[] f(String text) { return text.getBytes(StandardCharsets.UTF_8); } }'),
    "JAV-SEC-002": (
        'import java.security.MessageDigest;\nclass A { void f() { MessageDigest.getInstance("MD5"); } }',
        'import java.security.MessageDigest;\nclass A { void f() { MessageDigest.getInstance("SHA-256"); } }'),
    "JAV-SEC-003": (
        'import java.io.ObjectInputStream;\nclass A { void f() { new ObjectInputStream(in); } }',
        'class A { void f() { objectMapper.readValue(in, Order.class); } }'),
    "JAV-SEC-004": (
        'class A { void f() { statement.executeQuery("SELECT * FROM account WHERE id = " + id); } }',
        'class A { void f() { connection.prepareStatement(SELECT_BY_ID); } }'),
    "JAV-IDIOM-011": (
        'class A { void f(String[] parts) { String text = ""; for (String part : parts) { text += part; } } }',
        'class A { void f(String[] parts) { StringBuilder b = new StringBuilder(); for (String p : parts) { b.append(p); } } }'),
    "JAV-DOC-006": (
        '/** Prices an order.\n * @author jb\n */\nclass A { }',
        '/** Prices an order. */\nclass A { }'),
    "JAV-DOC-007": (
        'public class A {\n /** Loads it.\n */\n public void load() throws IOException { }\n}',
        'public class A {\n /** Loads it.\n * @throws IOException when it fails\n */\n public void load() throws IOException { }\n}'),
    "JAV-LAMBDA-005": (
        'class A { void f() { items.stream().filter(a).map(b).sorted().distinct().limit(5).skip(1).map(c).toList(); } }',
        'class A { void f() { items.stream().filter(a).map(b).toList(); } }'),
    "JAV-ANN-001": (
        'class A { @Override public String toString() { return ""; } }',
        'class A {\n @Override\n public String toString() { return ""; }\n public @Nullable String name() { return null; }\n}'),
}


def _selftest():
    for key, (bad, good) in SELFTEST.items():
        f = ALL[key]
        rb, rg = f(bad), f(good)
        if not rb or rg:
            raise AssertionError("self-test %s: fails example gave %r, passes example gave %r" % (key, rb, rg))
    extra = [
        ("JAV-FLOW-009-enum",
         'class A { enum M { X, Y, Z } void f(M m) { switch (m) { case X: go(); break; case Y: stop(); break; } } }', True),
        ("JAV-FLOW-009-enum",
         'class A { enum M { X, Y } void f(M m) { switch (m) { case X: go(); break; case Y: stop(); break; } } }', False),
        ("JAV-FLOW-010", 'class A { void f() { while (true) { if (x == 1) { } } } }', False),
        ("JAV-FLOW-010", 'class A { void f() { int a = (b = 3) > 1 ? 1 : 2; } }', True),
        ("JAV-FLOW-011", 'class A { void f() { while (!done()) { } } }', True),
        ("JAV-FLOW-011", 'class A { void f() { try { go(); } catch (Exception e) { } } }', False),
        ("JAV-FLOW-011", 'class A { void f() { else_ = 1; } void g() { } }', False),
        ("JAV-API-010", 'import java.io.FileWriter;\nclass A { void f() { new FileWriter(x, true); } }', True),
        ("JAV-API-010", 'class A { void f(byte[] data) { new String(data); } }', True),
        ("JAV-API-010", 'class A { void f(String data) { new String(data); } }', False),
        ("JAV-SEC-004", 'class A { void f() { s.prepareStatement(String.format("select %s", t)); } }', True),
        ("JAV-ANN-001", 'class A {\n @Nullable @Deprecated class Old { }\n}', True),
        ("JAV-ANN-001", 'interface A {\n @Nullable String find(String key);\n}', False),
        ("JAV-NAME-012", 'class A { @Override public boolean empty() { return true; } }', False),
        ("JAV-LAMBDA-005", 'class A { void f() { items.stream().map(x -> x.stream().a().b().c().d().e().f().g()).toList(); } }', True),
    ]
    for key, text, expect in extra:
        got = bool(ALL[key](text))
        if got != expect:
            raise AssertionError("self-test %s on %r: expected %r, got %r" % (key, text, expect, got))


_selftest()
