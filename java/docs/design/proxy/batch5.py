"""Throwaway rough detectors, batch 5. Not checker code. A detector that raises returns [0]."""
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
                      close=c.match[i], header=b[m.end():i], mods=b[s:m.start()]))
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


def strip_ann(t):
    return re.sub(r"@[\w.]+(?:\((?:[^()]|\([^()]*\))*\))?", " ", t)


def members(c, op, cl):
    b = c.b
    segs = []
    i = op + 1
    s = i
    par = 0
    eq = False
    while i < cl:
        ch = b[i]
        if ch == "(":
            par += 1
        elif ch == ")":
            par -= 1
        elif ch == "=" and par <= 0 and b[i + 1] != "=" and b[i - 1] not in "=!<>+-*/%&|^":
            eq = True
        elif ch == ";" and par <= 0:
            segs.append(NS(kind="stmt", s=s, e=i, text=b[s:i], sub=None, head=b[s:i]))
            s = i + 1
            eq = False
        elif ch == "{":
            j = c.match.get(i)
            if j is None:
                break
            if par > 0 or eq:
                i = j
            else:
                head = b[s:i]
                if re.search(r"\b(?:class|interface|enum|record|@interface)\s+\w+", head):
                    sub = "type"
                elif "(" in head:
                    sub = "method"
                else:
                    sub = "init"
                segs.append(NS(kind="block", s=s, e=j + 1, text=b[s:j + 1], sub=sub, head=head))
                s = j + 1
                eq = False
                i = j
        i += 1
    return segs


def stmt_kind(seg):
    return "abstract" if "(" in strip_ann(seg.text).split("=")[0] else "field"


def field_name(seg):
    head = re.split(r"=(?!=)", strip_ann(seg.text))[0]
    m = re.search(r"([A-Za-z_]\w*)\s*(?:\[\s*\])*\s*$", head)
    return m.group(1) if m else None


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


def param_types(params):
    out = []
    for p in split_top(params):
        p = re.sub(r"\bfinal\b", " ", strip_ann(p)).strip()
        mm = re.match(r"(.*?)\s*[A-Za-z_]\w*\s*$", p, re.S)
        if mm:
            out.append(mm.group(1).strip())
    return out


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


@rule("JAV-CLS-001", al=True)
def cls001(c):
    out = []
    for t in types(c):
        if t.kind not in ("class", "enum", "record"):
            continue
        n = 0
        for sg in members(c, t.open, t.close):
            if sg.kind == "block" and sg.sub == "method":
                hm = re.search(r"([A-Za-z_]\w*)\s*\(", strip_ann(sg.head))
                if not hm or hm.group(1) == t.name:
                    continue
                if re.match(r"(?:get|is|set)[A-Z]", hm.group(1)) and sg.text.count(";") == 1:
                    continue
                n += 1
        if n > 15:
            out.append(t.kw)
    return lines(c, out)


@rule("JAV-CLS-002", al=True)
def cls002(c):
    out = []
    for t in types(c):
        if t.kind != "class":
            continue
        n = sum(1 for sg in members(c, t.open, t.close)
                if sg.kind == "stmt" and stmt_kind(sg) == "field"
                and "static" not in strip_ann(sg.text).split())
        if n > 10:
            out.append(t.kw)
    return lines(c, out)


@rule("JAV-CLS-004", al=True)
def cls004(c):
    return lines(c, [t.kw for t in types(c) if re.search(r"(?:Manager|Utils?|Helpers?|Misc)$", t.name)])


@rule("JAV-CLS-006")
def cls006(c):
    out = []
    declared = {}
    for t in types(c):
        s = set()
        for sg in members(c, t.open, t.close):
            if (sg.kind == "stmt" and stmt_kind(sg) == "abstract") or sg.sub == "method":
                hd = strip_ann(sg.head)
                hm = re.search(r"([A-Za-z_]\w*)\s*\(", hd)
                p = re.search(r"\((.*)\)", hd, re.S)
                if hm:
                    s.add((hm.group(1), len(split_top(p.group(1))) if p else 0))
        declared[t.name] = s
    for m in methods(c):
        if "@Override" in m.mods or re.search(r"\bstatic\b", m.mods) or m.ret is None:
            continue
        n, np_ = m.name, len(split_top(m.params))
        t = owner(c, m.ob)
        if t is None or in_body(c, m.start):
            continue
        hit = (n == "equals" and param_types(m.params) == ["Object"]) or \
              (n in ("hashCode", "toString") and np_ == 0)
        if not hit:
            sup = re.findall(r"\b([A-Z]\w*)", re.sub(r"<[^<>]*>", "", t.header))
            hit = any((n, np_) in declared.get(s, set()) for s in sup if s != t.name)
        if hit:
            out.append(m.start)
    return lines(c, out)


@rule("JAV-IDIOM-008", al=True)
def idiom008(c):
    out = []
    for t in types(c):
        if t.kind != "class" or not re.search(r"\bfinal\b", t.mods) or "@" in t.mods:
            continue
        if re.search(r"\bextends\b", t.header):
            continue
        fields, ctors, others, names = 0, 0, [], []
        ok = True
        for sg in members(c, t.open, t.close):
            if sg.kind == "stmt":
                txt = strip_ann(sg.text)
                if "static" in txt.split():
                    continue
                if re.match(r"\s*private\s+final\s", txt) and stmt_kind(sg) == "field":
                    fields += 1
                    names.append(field_name(sg))
                else:
                    ok = False
            elif sg.sub == "method":
                hm = re.search(r"([A-Za-z_]\w*)\s*\(", strip_ann(sg.head))
                if not hm:
                    ok = False
                elif "static" in sg.head.split():
                    continue
                elif hm.group(1) == t.name:
                    ctors += 1
                else:
                    others.append(hm.group(1))
            elif sg.sub != "type":
                ok = False
        if ok and fields and ctors == 1 and all(
                n in names or n in ("equals", "hashCode", "toString") for n in others) \
                and all(n in others for n in names):
            out.append(t.kw)
    return lines(c, out)
