"""Throwaway rough detectors, batch 4. Not checker code. A detector that raises returns [0]."""
import bisect
import re
from functools import lru_cache
from types import SimpleNamespace as NS

KW = {"if", "for", "while", "switch", "catch", "synchronized", "try", "return",
      "new", "else", "do", "throw", "assert", "super", "this", "case", "default", "yield"}
COLL = ("Collection|List|Set|Map|Queue|Deque|ArrayList|LinkedList|HashMap|LinkedHashMap|"
        "TreeMap|HashSet|LinkedHashSet|TreeSet|ArrayDeque|SortedMap|NavigableMap|SortedSet|"
        "NavigableSet|ConcurrentMap|ConcurrentHashMap")
TA = r"(?:\s*<(?:[^<>;(){}]|<(?:[^<>;(){}]|<[^<>;(){}]*>)*>)*>)?"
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
    c.imports = [(bool(m.group(1)), m.group(2))
                 for m in re.finditer(r"^[ \t]*import\s+(static\s+)?([\w.]+(?:\.\*)?)\s*;", b, re.M)]
    c.test = bool(re.search(r"import\s+(?:static\s+)?(?:org\.junit|org\.testng|junit\.framework)", b)
                  or re.search(r"@Test\b", b))
    c.app = bool(re.search(r"\bpublic\s+static\s+void\s+main\s*\(", b))
    c.typenames = set(re.findall(r"\b(?:class|interface|enum|record)\s+(\w+)", b))
    c.ms = None
    c.ts = None
    return c


def line(c, off):
    return bisect.bisect_right(c.ls, off)


def lines(c, offs):
    return sorted({line(c, o) for o in offs})


def isjdk(c, name):
    if name in c.typenames:
        return False
    return not any(not s and f.endswith("." + name) and not f.startswith("java.") for s, f in c.imports)


def match_paren(b, i):
    d = 0
    for k in range(i, len(b)):
        if b[k] == "(":
            d += 1
        elif b[k] == ")":
            d -= 1
            if d == 0:
                return k
    return None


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
        res.append(NS(name=name, ret=ret, mods=m.group("mods"), start=m.start("mods"), ob=ob, cb=cb))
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


@rule("JAV-STRUCT-007")
def struct007(c):
    n = [t for t in types(c) if not any(u is not t and u.open < t.start < u.close for u in types(c))]
    return [1] if len(n) != 1 else []


@rule("JAV-TYPE-001")
def type001(c):
    pat = re.compile(r"(?<![\w.])(ArrayList|LinkedList|HashMap|LinkedHashMap|TreeMap|HashSet|"
                     r"LinkedHashSet|TreeSet)" + TA + r"(?:\s*\[\s*\])*\s+\w+\s*(?:=|;|,|\)|\()")
    return lines(c, [m.start() for m in pat.finditer(c.b)
                     if isjdk(c, m.group(1)) and not in_body(c, m.start())])


@rule("JAV-IMM-001", al=True)
def imm001(c):
    out = []
    b = c.b
    spans = [(m.ob, m.cb) for m in methods(c) if m.ret is None]
    for t in types(c):
        for sg in members(c, t.open, t.close):
            if sg.kind == "block" and sg.sub == "init":
                spans.append((sg.s, sg.e))
    for m in re.finditer(r"(?:(?<=[;{}])|\A)\s*private\s+(?!static\b|final\b|volatile\b)"
                         r"([\w<>\[\],.? ]+?)\s+(\w+)\s*(=|;)", b):
        n = m.group(2)
        if in_body(c, m.start()):
            continue
        asg = re.compile(r"(?<![\w])(?:this\.|\w+\.)?" + n +
                         r"\s*(?:=(?!=)|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<=|>>=|\+\+|--)|(?:\+\+|--)\s*(?:this\.)?" + n + r"\b")
        in_ctor = other = False
        for a in asg.finditer(b):
            if m.start() <= a.start() < m.end():
                continue
            if any(s < a.start() < e for s, e in spans):
                in_ctor = True
            else:
                other = True
        if (m.group(3) == "=" or in_ctor) and not other:
            out.append(m.start(2))
    return lines(c, out)


@rule("JAV-IMM-002", al=True)
def imm002(c):
    out = []
    for m in re.finditer(r"(?:(?<=[;{}])|\A)\s*public\s+([^;=(){}]+?)\s*(?:=|;)", c.b):
        if re.search(r"\bfinal\b", m.group(1)):
            continue
        t = owner(c, m.start())
        if t is None or t.kind in ("interface", "@interface") or in_body(c, m.start()):
            continue
        out.append(m.start())
    return lines(c, out)


@rule("JAV-IMM-003", al=True)
def imm003(c):
    out = []
    for m in re.finditer(r"(?:(?<=[;{}])|\A)\s*(?:(?:public|protected|private)\s+)?static\s+(?!final\b)"
                         r"([^;=(){}]+?)\s*(?:=|;)", c.b):
        if re.search(r"\bfinal\b", m.group(1)) or in_body(c, m.start()):
            continue
        t = owner(c, m.start())
        if t is not None and t.kind in ("interface", "@interface"):
            continue
        out.append(m.start())
    return lines(c, out)


@rule("JAV-IMM-004", al=True)
def imm004(c):
    return lines(c, [m.start() for m in re.finditer(
        r"\b(?:static\s+final|final\s+static)\s+[^;=(){}]+=\s*new\s+"
        r"(ArrayList|LinkedList|HashMap|LinkedHashMap|TreeMap|HashSet|LinkedHashSet|TreeSet|ArrayDeque)\b",
        c.b) if isjdk(c, m.group(1))])


@rule("JAV-IMM-005", al=True)
def imm005(c):
    out = []
    fields = {}
    for t in types(c):
        for sg in members(c, t.open, t.close):
            if sg.kind == "stmt" and stmt_kind(sg) == "field":
                fields[field_name(sg)] = sg.text
    for m in methods(c):
        if re.search(r"\bprivate\b", m.mods) or not m.ret or not re.match(r"(?:" + COLL + r")\b", m.ret):
            continue
        for r in re.finditer(r"\breturn\s+(?:this\.)?(\w+)\s*;", c.b[m.ob:m.cb]):
            f = r.group(1)
            if f in fields and not re.search(r"\.of\(|copyOf|unmodifiable", fields[f]):
                out.append(m.ob + r.start())
    return lines(c, out)


@rule("JAV-OPT-004", al=True)
def opt004(c):
    return lines(c, [m.start() for m in re.finditer(
        r"\b(\w+)\s*!=\s*null\s*&&\s*\1\s*\.[\w.()]*\s*!=\s*null", c.b)])


@rule("JAV-OPT-005", al=True)
def opt005(c):
    out = []
    vs = {m.group(1) for m in re.finditer(
        r"\b(?:Map|HashMap|TreeMap|LinkedHashMap|ConcurrentHashMap|SortedMap|NavigableMap|ConcurrentMap)"
        + TA + r"\s+(\w+)\s*[=;,)]", c.b)}
    for v in vs:
        for m in re.finditer(r"\b" + v + r"\s*\.\s*get\s*\((?:[^;()]|\([^()]*\))*\)\s*[!=]=\s*null", c.b):
            out.append(m.start())
        for m in re.finditer(r"\b(\w+)\s*=\s*" + v + r"\s*\.\s*get\s*\((?:[^;()]|\([^()]*\))*\)\s*;"
                             r"\s*if\s*\(\s*\1\s*[!=]=\s*null", c.b):
            out.append(m.start())
    return lines(c, out)


def switch_blocks(c):
    out = []
    b = c.b
    for m in re.finditer(r"\bswitch\s*\(", b):
        pe = match_paren(b, m.end() - 1)
        if pe is None:
            continue
        j = pe + 1
        while j < len(b) and b[j].isspace():
            j += 1
        if j >= len(b) or b[j] != "{" or j not in c.match:
            continue
        prev = b[:m.start()].rstrip()
        out.append(NS(start=m.start(), ob=j, cb=c.match[j], stmt=(not prev or prev[-1] in ";{}")))
    return out


def arms(c, sw):
    b = c.b
    labs = []
    base = sw.ob + 1
    for m in re.finditer(r"\b(?:case\b[^;{}]*?|default\b\s*)(?::(?!:)|->)", b[base:sw.cb]):
        pos = base + m.start()
        if b.count("{", sw.ob, pos) - b.count("}", sw.ob, pos) == 1:
            labs.append((pos, base + m.end()))
    res = []
    for k, (ls_, le) in enumerate(labs):
        nxt = labs[k + 1][0] if k + 1 < len(labs) else sw.cb
        res.append((b[le:nxt].strip(), b[ls_:le]))
    return res


@rule("JAV-IDIOM-002")
def idiom002(c):
    out = []
    for sw in switch_blocks(c):
        if not sw.stmt:
            continue
        inner = [m for m in methods(c) if m.ob < sw.start < m.cb]
        if not inner:
            continue
        mm = min(inner, key=lambda x: x.cb - x.ob)
        if c.b[sw.cb + 1:mm.cb].strip():
            continue
        full = [a for a in arms(c, sw) if a[0]]
        if full and all(re.fullmatch(r"\{?\s*(?:return\s+[^;]+|throw\s+[^;]+)\s*;\s*\}?", a[0]) for a in full) \
                and any(a[0].lstrip("{ ").startswith("return") for a in full):
            out.append(sw.start)
    return lines(c, out)


@rule("JAV-IDIOM-003")
def idiom003(c):
    out = []
    for sw in switch_blocks(c):
        if not sw.stmt:
            continue
        ar = arms(c, sw)
        if not any(a[1].lstrip().startswith("default") for a in ar):
            continue
        names, ok = set(), True
        full = [a for a in ar if a[0]]
        for a in full:
            mm = re.fullmatch(r"\{?\s*([\w.]+)\s*=(?!=)\s*[^;]+;\s*(?:break\s*;\s*)?\}?", a[0])
            if mm:
                names.add(mm.group(1))
            elif not re.fullmatch(r"\{?\s*throw\s+[^;]+;\s*\}?", a[0]):
                ok = False
        if ok and full and len(names) == 1:
            out.append(sw.start)
    return lines(c, out)


@rule("JAV-LAMBDA-002")
def lambda002(c):
    out = []
    pat = re.compile(r"(?:\(\s*([\w\s,]+?)\s*\)|(\w+))\s*->\s*(?:([A-Z]\w*(?:\.[A-Z]\w*)*\.\w+)|"
                     r"(new\s+[\w.]+(?:\s*<[^<>]*>)?)|(\w+))\s*\(([^()]*)\)\s*(?=[,;)\]}])")
    declared = [m.name for m in methods(c)]
    for m in pat.finditer(c.b):
        ps = [p.strip() for p in (m.group(1) or m.group(2)).split(",")]
        args = [a.strip() for a in m.group(6).split(",")]
        if ps != args or not ps[0]:
            continue
        call = m.group(3) or m.group(5)
        if call and declared.count(call.split(".")[-1]) > 1:
            continue
        out.append(m.start())
    return lines(c, out)
