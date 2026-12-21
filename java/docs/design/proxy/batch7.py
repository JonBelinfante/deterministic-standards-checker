"""Throwaway rough detectors, batch 7 (documentation). Not checker code. A detector that raises returns [0]."""
import bisect
import re
from functools import lru_cache
from types import SimpleNamespace as NS

KW = {"if", "for", "while", "switch", "catch", "synchronized", "try", "return",
      "new", "else", "do", "throw", "assert", "super", "this", "case", "default", "yield"}
HDR = re.compile(r"""(?:(?<=[;{}])|\A)\s*
 (?P<mods>(?:(?:@[\w.]+(?:\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))?|public|protected|private|static|final|abstract|synchronized|native|default|strictfp|sealed|non-sealed)\s+)*)
 (?P<tp><[^<>]*(?:<[^<>]*>[^<>]*)*>\s*)?
 (?:(?P<ret>[\w.]+(?:\s*<(?:[^<>]|<(?:[^<>]|<[^<>]*>)*>)*>)?(?:\s*\[\s*\])*(?:\s*\.\.\.)?)\s+)?
 (?P<name>[A-Za-z_]\w*)\s*\((?P<params>(?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)
 (?:\s*\[\s*\])*\s*(?:throws\s+(?P<throws>[\w.\s,]+?)\s*)?\{""", re.X)


def _scan(text):
    n = len(text)
    code = list(text)
    i = 0
    while i < n:
        ch = text[i]
        two = text[i:i + 2]
        if two == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
            for k in range(i, j):
                code[k] = " "
            i = j
        elif two == "/*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            for k in range(i, j):
                if text[k] not in "\r\n":
                    code[k] = " "
            i = j
        elif text.startswith('"""', i):
            k = i + 3
            while k < n and not text.startswith('"""', k):
                k += 2 if text[k] == "\\" else 1
            for q in range(i + 3, min(k, n)):
                if text[q] not in "\r\n":
                    code[q] = " "
            i = k + 3
        elif ch in "\"'":
            k = i + 1
            while k < n and text[k] not in (ch, "\n"):
                k += 2 if text[k] == "\\" else 1
            for q in range(i + 1, min(k, n)):
                code[q] = " "
            i = k + 1
        else:
            i += 1
    return "".join(code)


@lru_cache(maxsize=3)
def ctx(text):
    c = NS()
    c.raw = text
    c.b = _scan(text)
    b = c.b
    c.ls = [0] + [m.end() for m in re.finditer("\n", text)]
    c.match = {}
    st = []
    for i, ch in enumerate(b):
        if ch == "{":
            st.append(i)
        elif ch == "}" and st:
            c.match[st.pop()] = i
    c.test = bool(re.search(r"import\s+(?:static\s+)?(?:org\.junit|org\.testng|junit\.framework)", b)
                  or re.search(r"@Test\b", b))
    c.ms = None
    c.ts = None
    return c


def line(c, off):
    return bisect.bisect_right(c.ls, off)


def lines(c, offs):
    return sorted({line(c, o) for o in offs})


def decl_start(c, pos):
    b = c.b
    i = pos - 1
    while i >= 0 and b[i] not in ";{}":
        i -= 1
    i += 1
    while i < pos and b[i].isspace():
        i += 1
    return i


def methods(c):
    if c.ms is not None:
        return c.ms
    res = []
    for m in HDR.finditer(c.b):
        name, ret = m.group("name"), m.group("ret")
        if name in KW or ret in KW or ret in ("record", "class", "interface", "enum"):
            continue
        if ret is None and name.isupper() and len(name) > 1:
            continue
        ob = m.end() - 1
        cb = c.match.get(ob)
        if cb is None:
            continue
        res.append(NS(name=name, ret=ret, mods=m.group("mods"), params=m.group("params"),
                      start=m.start("mods"), ob=ob, cb=cb))
    c.ms = res
    return res


def types(c):
    if c.ts is not None:
        return c.ts
    b = c.b
    res = []
    for m in re.finditer(r"(?<![\w.@])(@interface|class|interface|enum|record)\s+([A-Za-z_]\w*)", b):
        if m.group(1) == "record" and not re.match(r"\s*[(<]", b[m.end():m.end() + 5]):
            continue
        i, par = m.end(), 0
        while i < len(b):
            ch = b[i]
            if ch == "(":
                par += 1
            elif ch == ")":
                par -= 1
            elif (ch == "{" and par <= 0) or ch == ";":
                break
            i += 1
        if i >= len(b) or b[i] != "{" or i not in c.match:
            continue
        s = decl_start(c, m.start())
        res.append(NS(kind=m.group(1), name=m.group(2), start=s, kw=m.start(), open=i,
                      close=c.match[i], header=b[m.end():i], mods=b[s:m.start()], parent=None))
    for t in res:
        best = None
        for u in res:
            if u is not t and u.open < t.start < u.close and (best is None or u.open > best.open):
                best = u
        t.parent = best
    c.ts = res
    return res


def in_body(c, pos):
    return any(m.ob < pos < m.cb for m in methods(c))


def owner(c, pos):
    best = None
    for t in types(c):
        if t.open < pos < t.close and (best is None or t.open > best.open):
            best = t
    return best


def owner_ok(t):
    if t is None:
        return False
    if t.parent is None:
        return bool(re.search(r"\bpublic\b", t.mods))
    return bool(re.search(r"\b(public|protected)\b", t.mods)) and owner_ok(t.parent)


def strip_ann(t):
    return re.sub(r"@[\w.]+(?:\((?:[^()]|\([^()]*\))*\))?", " ", t)


def split_top(s):
    out, d, cur = [], 0, ""
    for ch in s:
        if ch in "<([":
            d += 1
        elif ch in ">)]":
            d -= 1
        if ch == "," and d == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return out


def param_names(params):
    names = []
    for p in split_top(params):
        p = strip_ann(p)
        mm = re.search(r"([A-Za-z_]\w*)\s*(?:\[\s*\])*\s*$", p)
        if mm and len(p.split()) >= 2:
            names.append(mm.group(1))
    return names


def javadoc_before(c, s):
    raw = c.raw
    e = s
    while True:
        t = raw[:e].rstrip()
        if t.endswith("*/"):
            st = t.rfind("/*")
            return t[st:] if t.startswith("/**", st) else None
        ln = t.rfind("\n") + 1
        if t[ln:].lstrip().startswith("//"):
            e = ln
            continue
        return None


DETECTORS = {}


def rule(rid, al=False):
    def deco(fn):
        def run(text):
            try:
                c = ctx(text)
                if al and c.test:
                    return []
                return fn(c)
            except Exception:
                return [0]
        DETECTORS[rid] = run
        return fn
    return deco


def doc_candidates(c):
    out = []
    for m in methods(c):
        if "@Override" in m.mods or not re.search(r"\b(public|protected)\b", m.mods):
            continue
        t = owner(c, m.ob)
        if t is None or in_body(c, m.start) or not owner_ok(t):
            continue
        out.append(m.start)
    for m in re.finditer(r"(?:(?<=[;{}])|\A)\s*((?:@[\w.]+(?:\([^)]*\))?\s*)*"
                         r"(?:(?:public|protected)\s+[^;=(){}]*?))\s*(?:=|;)", c.b):
        if "@Override" in m.group(1):
            continue
        t = owner(c, m.start())
        if t is None or in_body(c, m.start()) or not owner_ok(t) or t.kind in ("interface", "@interface"):
            continue
        out.append(m.start(1))
    for t in types(c):
        if re.search(r"\b(public|protected)\b", t.mods) and (
                (t.parent is None and "public" in t.mods) or (t.parent is not None and owner_ok(t.parent))):
            out.append(t.start)
    return out


@rule("JAV-DOC-001", al=True)
def doc001(c):
    return lines(c, [s for s in doc_candidates(c) if javadoc_before(c, s) is None])


def param_tags(doc):
    return [x for x in re.findall(r"@param\s+(\S+)", doc) if not x.startswith("<")]


@rule("JAV-DOC-003", al=True)
def doc003(c):
    out = []
    for m in methods(c):
        d = javadoc_before(c, m.start)
        if d is None or re.fullmatch(r"/\*\*\s*(?:\*\s*)?\{@inheritDoc\}\s*(?:\*\s*)?\*/", d.strip()):
            continue
        if param_tags(d) != param_names(m.params):
            out.append(m.start)
    return lines(c, out)


@rule("JAV-DOC-004", al=True)
def doc004(c):
    out = []
    for m in methods(c):
        if m.ret is None or m.ret == "void":
            continue
        d = javadoc_before(c, m.start)
        if d is None or ("{@inheritDoc}" in d and len(re.sub(r"[\s*/]", "", d)) < 20):
            continue
        if not re.search(r"@return\b|\{@return\b", d):
            out.append(m.start)
    return lines(c, out)
