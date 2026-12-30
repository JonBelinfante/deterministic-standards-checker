"""Throwaway rough detectors, batch 6. Not checker code. A detector that raises returns [0]."""
import bisect
import re
from functools import lru_cache
from types import SimpleNamespace as NS

KW = {"if", "for", "while", "switch", "catch", "synchronized", "try", "return",
      "new", "else", "do", "throw", "assert", "super", "this", "case", "default", "yield"}
TA = r"(?:\s*<(?:[^<>;(){}]|<(?:[^<>;(){}]|<[^<>;(){}]*>)*>)*>)?"
FUNC43 = ("BiConsumer BiFunction BinaryOperator BiPredicate BooleanSupplier Consumer "
          "DoubleBinaryOperator DoubleConsumer DoubleFunction DoublePredicate DoubleSupplier "
          "DoubleToIntFunction DoubleToLongFunction DoubleUnaryOperator Function "
          "IntBinaryOperator IntConsumer IntFunction IntPredicate IntSupplier "
          "IntToDoubleFunction IntToLongFunction IntUnaryOperator LongBinaryOperator "
          "LongConsumer LongFunction LongPredicate LongSupplier LongToDoubleFunction "
          "LongToIntFunction LongUnaryOperator ObjDoubleConsumer ObjIntConsumer "
          "ObjLongConsumer Predicate Supplier ToDoubleBiFunction ToDoubleFunction "
          "ToIntBiFunction ToIntFunction ToLongBiFunction ToLongFunction "
          "UnaryOperator Runnable Callable Comparator").split()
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


def same_file_ifaces(c):
    res = {}
    for t in types(c):
        if t.kind == "interface":
            sg = members(c, t.open, t.close)
            ab = [s for s in sg if s.kind == "stmt" and stmt_kind(s) == "abstract"]
            res[t.name] = (t, ab, sg)
    return res


@rule("JAV-LAMBDA-001")
def lambda001(c):
    out = []
    known = [n for n, (t, ab, sg) in same_file_ifaces(c).items() if len(ab) == 1]
    names = "|".join(FUNC43 + known)
    for m in re.finditer(r"\bnew\s+(" + names + r")\b" + TA + r"\s*\(\s*\)\s*\{", c.b):
        ob = m.end() - 1
        cb = c.match.get(ob)
        if cb is None:
            continue
        sg = members(c, ob, cb)
        if len(sg) != 1 or sg[0].kind != "block" or sg[0].sub != "method":
            continue
        if re.search(r"\b(?:this|super)\b", sg[0].text):
            continue
        out.append(m.start())
    return lines(c, out)


def prim_or_tv(t, tvs):
    return t in tvs or t in ("int", "long", "double")


@rule("JAV-LAMBDA-003", al=True)
def lambda003(c):
    out = []
    for n, (t, ab, sg) in same_file_ifaces(c).items():
        if len(sg) != 1 or len(ab) != 1 or re.search(r"\bextends\b|\bthrows\b", t.header + ab[0].text):
            continue
        tp = re.match(r"\s*<([^>]*)>", t.header)
        tvs = {x.strip() for x in tp.group(1).split(",")} if tp else set()
        txt = strip_ann(ab[0].text).strip()
        mm = re.match(r"(?:(?:public|abstract)\s+)*([\w.<>\[\]?, ]+?)\s+\w+\s*\((.*)\)\s*$", txt, re.S)
        if not mm:
            continue
        ret, pt = mm.group(1).strip(), param_types(mm.group(2))
        if len(pt) > 2:
            continue
        if all(prim_or_tv(p, tvs) for p in pt) and (ret in ("void", "boolean") or prim_or_tv(ret, tvs)):
            out.append(t.kw)
    return lines(c, out)


@rule("JAV-LAMBDA-004", al=True)
def lambda004(c):
    out = []
    for n, (t, ab, sg) in same_file_ifaces(c).items():
        if len(ab) != 1 or "extends" in t.header or re.search(r"\bsealed\b", t.mods):
            continue
        if re.match(r"\s*(?:(?:public|abstract)\s+)*<", strip_ann(ab[0].text)):
            continue
        if "FunctionalInterface" not in t.mods:
            out.append(t.kw)
    return lines(c, out)


@rule("JAV-ERR-006")
def err006(c):
    out = []
    ty = r"\w*(?:InputStream|OutputStream|Reader|Writer|Scanner|Socket|ServerSocket)"
    for m in re.finditer(r"\bfinally\s*\{", c.b):
        ob = m.end() - 1
        cb = c.match.get(ob)
        if cb is None:
            continue
        inner = [x for x in methods(c) if x.ob < ob < x.cb]
        if not inner:
            continue
        mm = min(inner, key=lambda x: x.cb - x.ob)
        for cl in re.finditer(r"\b(\w+)\s*\.\s*close\s*\(\s*\)", c.b[ob:cb]):
            if re.search(r"\b" + cl.group(1) + r"\s*=\s*new\s+" + ty + r"\b", c.b[mm.ob:ob]):
                out.append(m.start())
                break
    return lines(c, out)


@rule("JAV-CLS-003", al=True)
def cls003(c):
    out = []
    for t in types(c):
        if t.kind != "class":
            continue
        sgs = members(c, t.open, t.close)
        fields = {field_name(s) for s in sgs if s.kind == "stmt" and stmt_kind(s) == "field"
                  and "static" not in strip_ann(s.text).split()}
        ms = []
        for s in sgs:
            if s.kind == "block" and s.sub == "method" and "static" not in s.head.split() \
                    and "abstract" not in s.head.split():
                hm = re.search(r"([A-Za-z_]\w*)\s*\(", strip_ann(s.head))
                if hm and hm.group(1) != t.name:
                    ms.append((hm.group(1), s.text))
        if len(ms) < 6:
            continue
        par = list(range(len(ms)))

        def find(x):
            while par[x] != x:
                x = par[x]
            return x
        for i, (n1, b1) in enumerate(ms):
            for j, (n2, b2) in enumerate(ms):
                if i >= j:
                    continue
                if any(f and re.search(r"\b" + f + r"\b", b1) and re.search(r"\b" + f + r"\b", b2)
                       for f in fields) or re.search(r"\b" + n2 + r"\s*\(", b1) \
                        or re.search(r"\b" + n1 + r"\s*\(", b2):
                    par[find(i)] = find(j)
        if len({find(i) for i in range(len(ms))}) > 2:
            out.append(t.kw)
    return lines(c, out)
