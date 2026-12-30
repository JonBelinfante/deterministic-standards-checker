"""Throwaway rough detectors for the second Java proxy test (task java-proxy-2). Not checker code.

Copied from detectors.py and changed to follow the narrowed rule texts. Each detector reads the
text it is given and returns 1-based line numbers. A detector that raises returns [0].
Keys with a suffix (-first, -none, -override, -dimexempt) are sampling aids or comparison runs,
not rules.
"""
import bisect
import re
from functools import lru_cache
from types import SimpleNamespace as NS

KW = {"if", "for", "while", "switch", "catch", "synchronized", "try", "return",
      "new", "else", "do", "throw", "assert", "super", "this", "case", "default",
      "yield"}
PKG = {}
for _p, _names in {
    "java.util": "ArrayList LinkedList HashMap LinkedHashMap TreeMap HashSet LinkedHashSet "
                 "TreeSet ArrayDeque Collection List Set Map Queue Deque Iterator Optional "
                 "Comparator Vector Hashtable Stack Dictionary Date Calendar GregorianCalendar "
                 "Scanner OptionalInt OptionalLong OptionalDouble",
    "java.lang": "Iterable Comparable Class Thread Exception Throwable RuntimeException "
                 "StringBuffer Runnable",
    "java.util.concurrent": "Callable ConcurrentHashMap ConcurrentMap",
    "java.net": "Socket ServerSocket",
}.items():
    for _n in _names.split():
        PKG[_n] = _p
COLL = ("Collection|List|Set|Map|Queue|Deque|ArrayList|LinkedList|HashMap|LinkedHashMap|"
        "TreeMap|HashSet|LinkedHashSet|TreeSet|ArrayDeque|SortedMap|NavigableMap|SortedSet|"
        "NavigableSet|ConcurrentMap|ConcurrentHashMap")
TA = r"(?:\s*<(?:[^<>;(){}]|<(?:[^<>;(){}]|<[^<>;(){}]*>)*>)*>)?"
NULLABLE = re.compile(r"@(?:[\w.]*\.)?Nullable\b")

HDR = re.compile(r"""(?:(?<=[;{}])|\A)\s*
 (?P<mods>(?:(?:@[\w.]+(?:\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))?|public|protected|private|static|final|abstract|synchronized|native|default|strictfp|sealed|non-sealed)\s+)*)
 (?P<tp><[^<>]*(?:<[^<>]*>[^<>]*)*>\s*)?
 (?:@[\w.]+\s+)*
 (?:(?P<ret>[\w.]+(?:\s*<(?:[^<>]|<(?:[^<>]|<[^<>]*>)*>)*>)?(?:\s*\[\s*\])*(?:\s*\.\.\.)?)\s+)?
 (?P<name>[A-Za-z_]\w*)\s*\((?P<params>(?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)
 (?:\s*\[\s*\])*\s*(?:throws\s+(?P<throws>[\w.\s,]+?)\s*)?\{""", re.X)


def _scan(text):
    n = len(text)
    code = list(text)
    com = [c if c in "\r\n" else " " for c in text]
    tb = []
    i = 0
    while i < n:
        ch = text[i]
        two = text[i:i + 2]
        if two == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
            for k in range(i, j):
                com[k] = text[k]
                code[k] = " "
            i = j
        elif two == "/*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            for k in range(i, j):
                if text[k] not in "\r\n":
                    com[k] = text[k]
                    code[k] = " "
            i = j
        elif text.startswith('"""', i):
            k = i + 3
            while k < n and not text.startswith('"""', k):
                k += 2 if text[k] == "\\" else 1
            for q in range(i + 3, min(k, n)):
                if text[q] not in "\r\n":
                    code[q] = " "
            tb.append((i, min(k, n)))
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
    return "".join(code), "".join(com), tb


@lru_cache(maxsize=3)
def ctx(text):
    c = NS()
    c.raw = text
    c.b, c.com, c.tb = _scan(text)
    b = c.b
    c.ls = [0] + [m.end() for m in re.finditer("\n", text)]
    c.match = {}
    c.inv = {}
    st = []
    for i, ch in enumerate(b):
        if ch == "{":
            st.append(i)
        elif ch == "}" and st:
            o = st.pop()
            c.match[o] = i
            c.inv[i] = o
    c.imports = [(bool(m.group(1)), m.group(2), m.start())
                 for m in re.finditer(r"^[ \t]*import\s+(static\s+)?([\w.]+(?:\.\*)?)\s*;", b, re.M)]
    c.imp_lines = {bisect.bisect_right(c.ls, m.start())
                   for m in re.finditer(r"^[ \t]*import\s[^;]*;", b, re.M)}
    c.imp_lines |= {bisect.bisect_right(c.ls, m.start())
                    for m in re.finditer(r"^[ \t]*package\s[^;]*;", b, re.M)}
    c.full = {f for s, f, _ in c.imports if not s}
    c.test = bool(re.search(r"import\s+(?:static\s+)?(?:org\.junit|org\.testng|junit\.framework)", b)
                  or re.search(r"@Test\b", b))
    c.app = bool(re.search(r"\bpublic\s+static\s+void\s+main\s*\(", b))
    c.ms = None
    c.ts = None
    c.hs = None
    c.inits = None
    return c


def line(c, off):
    return bisect.bisect_right(c.ls, off)


def isjdk(c, name):
    pkg = PKG.get(name)
    if pkg is None or name in typenames(c):
        return False
    for s, f, _ in c.imports:
        if not s and f.endswith("." + name):
            return f == pkg + "." + name
    return pkg == "java.lang" or (pkg + ".*") in c.full


def typenames(c):
    return {t.name for t in types(c)}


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
                      throws=m.group("throws"), start=m.start("mods"), ob=ob, cb=cb,
                      an=None))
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
    for m in methods(c):
        if m.ob < pos < m.cb:
            return True
    return False


def owner_ok(t):
    if t is None:
        return False
    if t.parent is None:
        return bool(re.search(r"\bpublic\b", t.mods))
    return bool(re.search(r"\b(public|protected)\b", t.mods)) and owner_ok(t.parent)


def owner(c, pos):
    best = None
    for t in types(c):
        if t.open < pos < t.close and (best is None or t.open > best.open):
            best = t
    return best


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


def strip_ann(t):
    return re.sub(r"@[\w.]+(?:\((?:[^()]|\([^()]*\))*\))?", " ", t)


def stmt_kind(seg):
    head = strip_ann(seg.text).split("=")[0]
    return "abstract" if "(" in head else "field"


def field_name(seg):
    head = strip_ann(seg.text)
    head = re.split(r"=(?!=)", head)[0]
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


def param_names(params):
    names = []
    for p in split_top(params):
        p = strip_ann(p)
        mm = re.search(r"([A-Za-z_]\w*)\s*(?:\[\s*\])*\s*$", p)
        if mm and len(p.split()) >= 2:
            names.append(mm.group(1))
    return names


CTRL = re.compile(r"^(?:else|if|for|while|do|switch|try|catch|finally|synchronized)\b")


def classify(h):
    if re.match(r"(?:case\b|default\b)", h):
        return "p"
    if h.endswith("->"):
        return "l"
    if CTRL.match(h):
        return "c"
    if re.search(r"\b(?:class|interface|enum|record)\s+\w+", h) or re.search(r"\bnew\b.*\)$", h):
        return "k"
    return "p"


def analyse(c, m):
    if m.an is not None:
        return m.an
    b = c.b
    s, e = m.ob, m.cb
    inner = [0] * (e - s + 1)
    stack, pstack = [], []
    head, par = s + 1, 0
    flag = 0

    def state():
        return 1 if any(k in "lk" for k in stack) else 0

    for i in range(s + 1, e):
        ch = b[i]
        if ch == "(":
            par += 1
        elif ch == ")":
            par = max(0, par - 1)
        elif ch == ";" and par <= 0:
            head = i + 1
            par = 0
        elif ch == "{":
            h = " ".join(b[head:i].split())
            stack.append(classify(h))
            pstack.append(par)
            par = 0
            flag = state()
            head = i + 1
        elif ch == "}":
            if stack:
                stack.pop()
                par = pstack.pop()
            flag = state()
            head = i + 1
        inner[i - s] = flag
    m.an = NS(inner=inner)
    return m.an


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


def lines(c, offs):
    return sorted({line(c, o) for o in offs})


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


ALL = {}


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
        ALL[rid] = run
        return fn
    return deco


def variant(rid, base, al=True, **kw):
    def run(text):
        try:
            c = ctx(text)
            if al and c.test:
                return []
            return base(c, **kw)
        except Exception:
            return [0]
    ALL[rid] = run


def first_of(rid, src):
    def run(text):
        r = src(text)
        return r[:1]
    ALL[rid] = run


# ---- STRUCT-007 ----
@rule("JAV-STRUCT-007")
def struct007(c):
    top = [t for t in types(c) if t.parent is None]
    if len(top) == 1:
        return []
    if not top:
        pkginfo = re.search(r"^\s*(?:@[\w.]+(?:\([^;{}]*\))?\s*)*package\s", c.b, re.M) and \
            not re.search(r"(?<![\w.@])(?:class|interface|enum)\s+\w", c.b)
        return [] if pkginfo else [1]
    return [line(c, top[1].kw)]


# ---- NAME-004 ----
@rule("JAV-NAME-004")
def name004(c):
    out = []
    pat = (r"\b(?:static\s+final|final\s+static)\s+(?:int|long|short|byte|char|boolean|float|double|"
           r"Integer|Long|Short|Byte|Character|Boolean|Float|Double|String|BigInteger|BigDecimal|"
           r"Duration|Instant|LocalDate|LocalTime|LocalDateTime|Pattern|Path)\s+([A-Za-z_]\w*)\s*[=;]")
    for m in re.finditer(pat, c.b):
        if m.group(1) == "serialVersionUID":
            continue
        if not re.fullmatch(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*", m.group(1)):
            out.append(m.start())
    return lines(c, out)


# ---- TYPE-001 ----
@rule("JAV-TYPE-001")
def type001(c):
    pat = re.compile(r"(?<![\w.])(ArrayList|LinkedList|HashMap|LinkedHashMap|TreeMap|HashSet|"
                     r"LinkedHashSet|TreeSet)" + TA + r"(?:\s*\[\s*\])*\s+\w+\s*(?:=|;|,|\)|\()")
    return lines(c, [m.start() for m in pat.finditer(c.b)
                     if isjdk(c, m.group(1)) and not in_body(c, m.start())])


# ---- FUNC-005 ----
@rule("JAV-FUNC-005")
def func005(c):
    out = []
    for m in methods(c):
        if m.name in ("equals", "compareTo"):
            continue
        a = analyse(c, m)
        n = sum(1 for r in re.finditer(r"\breturn\b", c.b[m.ob:m.cb])
                if not a.inner[r.start()])
        if n > 4:
            out.append(m.start)
    return lines(c, out)


# ---- ERR ----
def catches(c):
    for m in re.finditer(r"\bcatch\s*\(\s*(?:final\s+)?([\w.|\s]+?)\s+(\w+)\s*\)\s*\{", c.b):
        ob = m.end() - 1
        cb = c.match.get(ob)
        if cb is not None:
            yield NS(start=m.start(), types=[x.strip() for x in m.group(1).split("|")],
                     var=m.group(2), ob=ob, cb=cb)


def try_body_of_catch(c, pos):
    """Return the text of the try body that the catch at pos belongs to, or None."""
    b = c.b
    for _ in range(40):
        j = pos - 1
        while j >= 0 and b[j].isspace():
            j -= 1
        if j < 0 or b[j] != "}":
            return None
        o = c.inv.get(j)
        if o is None:
            return None
        head = b[:o].rstrip()
        if head.endswith("try"):
            return b[o + 1:j]
        if head.endswith(")"):
            d, k = 0, len(head) - 1
            while k >= 0:
                if head[k] == ")":
                    d += 1
                elif head[k] == "(":
                    d -= 1
                    if d == 0:
                        break
                k -= 1
            before = head[:k].rstrip()
            if before.endswith("catch"):
                pos = len(before) - 5
                continue
            if before.endswith("try"):
                return b[o + 1:j]
        return None
    return None


@rule("JAV-ERR-001")
def err001(c):
    out = []
    for m in re.finditer(r"\bcatch\s*\([^)]*\)\s*\{\s*\}", c.b):
        body = try_body_of_catch(c, m.start())
        if body is not None and re.fullmatch(r"\s*(?:[\w.\[\]()]*\.)?close\s*\(\s*\)\s*;\s*", body):
            continue
        out.append(m.start())
    return lines(c, out)


@rule("JAV-ERR-002", al=True)
def err002(c):
    out = []
    mains = [m for m in methods(c) if m.name == "main"]
    for k in catches(c):
        names = [t.split(".")[-1] for t in k.types]
        if not any(n in ("Throwable", "Exception") and isjdk(c, n) for n in names):
            continue
        body = c.b[k.ob:k.cb]
        if re.search(r"\bthrow\b", body):
            continue
        if re.search(r"[(,]\s*" + re.escape(k.var) + r"\s*[,)]", body):
            continue
        if c.app and any(m.ob < k.start < m.cb for m in mains):
            continue
        out.append(k.start)
    return lines(c, out)


JDKIO = ("FileInputStream|FileOutputStream|BufferedInputStream|BufferedOutputStream|DataInputStream|"
         "DataOutputStream|ObjectInputStream|ObjectOutputStream|ByteArrayInputStream|"
         "ByteArrayOutputStream|InputStreamReader|OutputStreamWriter|FileReader|FileWriter|"
         "BufferedReader|BufferedWriter|PrintWriter|PrintStream|StringReader|StringWriter|Scanner|"
         "Socket|ServerSocket|GZIPInputStream|GZIPOutputStream|ZipInputStream|ZipOutputStream|"
         "PushbackInputStream|PushbackReader|CharArrayReader|CharArrayWriter|PipedInputStream|"
         "PipedOutputStream|InflaterInputStream|DeflaterOutputStream|JarInputStream|JarOutputStream|"
         "RandomAccessFile|LineNumberReader|SequenceInputStream")


@rule("JAV-ERR-006")
def err006(c):
    out = []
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
            n = cl.group(1)
            if re.search(r"\b[\w.]+(?:\s*<[^;=()]*>)?\s+" + re.escape(n) + r"\s*=\s*new\s+(?:" + JDKIO + r")\b",
                         c.b[mm.ob:ob]):
                out.append(m.start())
                break
    return lines(c, out)


# ---- IMM-005 ----
@rule("JAV-IMM-005", al=True)
def imm005(c):
    out = []
    b = c.b
    fields = {}
    for t in types(c):
        for sg in members(c, t.open, t.close):
            if sg.kind == "stmt" and stmt_kind(sg) == "field":
                fields[field_name(sg)] = sg.text
    ctors = [m for m in methods(c) if m.ret is None]
    safe = set()
    for m in ctors:
        for a in re.finditer(r"(?<![\w])(?:this\.)?(\w+)\s*=\s*[^;]*(?:\.of\(|copyOf|unmodifiable)", b[m.ob:m.cb]):
            safe.add(a.group(1))
    for m in methods(c):
        if re.search(r"\bprivate\b", m.mods) or not m.ret or not re.match(r"(?:" + COLL + r")\b", m.ret):
            continue
        for r in re.finditer(r"\breturn\s+(?:this\.)?(\w+)\s*;", b[m.ob:m.cb]):
            f = r.group(1)
            if f in fields and f not in safe and not re.search(r"\.of\(|copyOf|unmodifiable", fields[f]):
                out.append(m.ob + r.start())
    return lines(c, out)


# ---- OPT ----
def opt001_impl(c):
    out = []
    for m in methods(c):
        if not m.ret or not re.match(r"(?:" + COLL + r"|Optional)\b", m.ret):
            continue
        if NULLABLE.search(c.b[m.start:m.ob]):
            continue
        a = analyse(c, m)
        out += [m.ob + r.start() for r in re.finditer(r"\breturn\s+null\s*;", c.b[m.ob:m.cb])
                if not a.inner[r.start()]]
    return lines(c, out)


rule("JAV-OPT-001", al=True)(opt001_impl)

PRIMS = {"void", "int", "long", "short", "byte", "char", "boolean", "float", "double"}


def opt002_impl(c, override=True, nullable=True):
    out = []
    for m in methods(c):
        if not m.ret or m.ret in PRIMS or re.match(r"(?:" + COLL + r"|Optional)\b", m.ret):
            continue
        sig = c.b[m.start:m.ob]
        if override and re.search(r"@Override\b", sig):
            continue
        if nullable and NULLABLE.search(sig):
            continue
        a = analyse(c, m)
        out += [m.ob + r.start() for r in re.finditer(r"\breturn\s+null\s*;", c.b[m.ob:m.cb])
                if not a.inner[r.start()]]
    return lines(c, out)


rule("JAV-OPT-002", al=True)(opt002_impl)
variant("JAV-OPT-002-none", opt002_impl, override=False, nullable=False)
variant("JAV-OPT-002-override", opt002_impl, override=True, nullable=False)
first_of("JAV-OPT-002-first", ALL["JAV-OPT-002"])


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
    return lines(c, out)


# ---- API ----
@rule("JAV-API-001")
def api001(c):
    out = []
    ov = [(m.start, m.ob) for m in methods(c) if re.search(r"@Override\b", c.b[m.start:m.ob])]
    for m in re.finditer(r"(?<![\w.])(Vector|Hashtable|Stack|Dictionary|StringBuffer)\b", c.b):
        if line(c, m.start()) in c.imp_lines:
            continue
        if any(s <= m.start() <= e for s, e in ov):
            continue
        if isjdk(c, m.group(1)):
            out.append(m.start())
    return lines(c, out)


@rule("JAV-API-002")
def api002(c):
    out = []
    for m in re.finditer(r"(?<![\w.])(Date|Calendar|GregorianCalendar)\b", c.b):
        if line(c, m.start()) not in c.imp_lines and isjdk(c, m.group(1)):
            out.append(m.start())
    out += [m.start() for m in re.finditer(r"\bjava\.util\.(?:Date|Calendar|GregorianCalendar)\b", c.b)
            if line(c, m.start()) not in c.imp_lines]
    return lines(c, out)


# ---- CONC-001 ----
@rule("JAV-CONC-001", al=True)
def conc001(c):
    out = []
    b = c.b
    nt = [m for m in methods(c) if m.name == "newThread"]
    if isjdk(c, "Thread"):
        for m in re.finditer(r"\bnew\s+Thread\s*\(", b):
            if any(x.ob < m.start() < x.cb for x in nt):
                continue
            pre = b[:m.start()]
            if re.search(r"addShutdownHook\s*\(\s*$", pre):
                continue
            mv = re.search(r"(\w+)\s*=\s*$", pre)
            if mv and re.search(r"addShutdownHook\s*\(\s*(?:this\.)?" + mv.group(1) + r"\s*\)", b):
                continue
            out.append(m.start())
        for t in types(c):
            if re.search(r"\bextends\s+Thread\b", t.header):
                x = re.escape(t.name)
                if "addShutdownHook" in b and re.search(r"\bnew\s+" + x + r"\b|\b" + x + r"\s+\w+\s*=", b):
                    continue
                out.append(t.kw)
    return lines(c, out)


# ---- DOC-003 / DOC-004 ----
def covered(c, m):
    if re.search(r"@Override\b", m.mods):
        return False
    t = owner(c, m.ob)
    if t is None or in_body(c, m.start) or not owner_ok(t):
        return False
    if re.search(r"\b(public|protected)\b", m.mods):
        return True
    return t.kind in ("interface", "@interface") and not re.search(r"\b(private|static)\b", m.mods)


def param_tags(doc):
    return [x for x in re.findall(r"@param\s+(\S+)", doc) if not x.startswith("<")]


@rule("JAV-DOC-003", al=True)
def doc003(c):
    out = []
    for m in methods(c):
        if not covered(c, m):
            continue
        d = javadoc_before(c, m.start)
        if d is None or "{@inheritDoc}" in d:
            continue
        if param_tags(d) != param_names(m.params):
            out.append(m.start)
    return lines(c, out)


@rule("JAV-DOC-004", al=True)
def doc004(c):
    out = []
    for m in methods(c):
        if m.ret is None or m.ret == "void" or not covered(c, m):
            continue
        d = javadoc_before(c, m.start)
        if d is None or "{@inheritDoc}" in d:
            continue
        if not re.search(r"@return\b|\{@return\b", d):
            out.append(m.start)
    return lines(c, out)


# ---- CLS ----
@rule("JAV-CLS-001", al=True)
def cls001(c):
    out = []
    for t in types(c):
        if t.kind not in ("class", "enum", "record"):
            continue
        names = set()
        for sg in members(c, t.open, t.close):
            if sg.kind == "block" and sg.sub == "method":
                if re.search(r"@Override\b", sg.head):
                    continue
                hm = re.search(r"([A-Za-z_]\w*)\s*\(", strip_ann(sg.head))
                if not hm or hm.group(1) == t.name:
                    continue
                if re.match(r"(?:get|is|set)[A-Z]", hm.group(1)) and sg.text.count(";") == 1:
                    continue
                names.add(hm.group(1))
        if len(names) > 15:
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
    return lines(c, [t.kw for t in types(c) if re.search(r"(?:Utils?|Helpers?|Misc)$", t.name)])


# ---- IDIOM-008 ----
@rule("JAV-IDIOM-008", al=True)
def idiom008(c):
    out = []
    for t in types(c):
        if t.kind != "class" or not re.search(r"\bfinal\b", t.mods) or "@" in t.mods:
            continue
        if re.search(r"\bextends\b", t.header):
            continue
        names, ctor, others = [], [], {}
        ok = True
        for sg in members(c, t.open, t.close):
            if sg.kind == "stmt":
                txt = strip_ann(sg.text)
                if "static" in txt.split():
                    continue
                if re.match(r"\s*private\s+final\s", txt) and stmt_kind(sg) == "field":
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
                    ctor.append(sg)
                else:
                    others[hm.group(1)] = sg
            elif sg.sub != "type":
                ok = False
        if not ok or not names or len(ctor) != 1:
            continue
        pm = re.search(r"\((.*)\)", strip_ann(ctor[0].head), re.S)
        if not pm or param_names(pm.group(1)) != names:
            continue
        if not all(re.search(r"\bthis\s*\.\s*" + n + r"\s*=\s*" + n + r"\s*;", ctor[0].text) for n in names):
            continue
        if not all(n in others and re.search(r"\breturn\s+(?:this\s*\.\s*)?" + n + r"\s*;", others[n].text)
                   for n in names):
            continue
        if all(n in names or n in ("equals", "hashCode", "toString") for n in others):
            out.append(t.kw)
    return lines(c, out)


# ---- NUM-001 ----
def arrayish(b, o):
    j = o - 1
    while j >= 0 and b[j].isspace():
        j -= 1
    return j >= 0 and b[j] in "=,{]("


def head_starts(c):
    if c.hs is not None:
        return c.hs
    b = c.b
    hs = [0] * (len(b) + 1)
    cur = 0
    stack = []
    for i, ch in enumerate(b):
        hs[i] = cur
        if ch == ";":
            cur = i + 1
        elif ch == "{":
            if arrayish(b, i):
                stack.append(False)
            else:
                stack.append(True)
                cur = i + 1
        elif ch == "}":
            kind = stack.pop() if stack else True
            if kind:
                cur = i + 1
    c.hs = hs
    return hs


def init_spans(c):
    if c.inits is None:
        res = []
        for t in types(c):
            for sg in members(c, t.open, t.close):
                if sg.kind == "block" and sg.sub == "init":
                    res.append((sg.s, sg.e))
        c.inits = res
    return c.inits


DECL = re.compile(r"\s*(?:@[\w.]+(?:\([^)]*\))?\s+|(?:public|protected|private|final|transient|volatile)\s+)*"
                  r"[\w.]+(?:\s*<[^;=]*>)?(?:\s*\[\s*\])*\s+\w+\s*=")
LIT = re.compile(r"(?<![\w.$])(0[xX][0-9a-fA-F_]+[lL]?|0[bB][01_]+[lL]?|"
                 r"(?:\d[\d_]*\.?[\d_]*|\.\d[\d_]*)(?:[eE][+-]?\d+)?[fFdDlL]?)(?![\w.])")


def num_impl(c, dimexempt=False, cats=False):
    out = []
    b = c.b
    hs = head_starts(c)
    for m in LIT.finditer(b):
        raw = m.group(1).replace("_", "")
        try:
            if raw[:2].lower() == "0x":
                v = int(raw.rstrip("lL"), 16)
            elif raw[:2].lower() == "0b":
                v = int(raw.rstrip("lL")[2:], 2)
            else:
                v = float(raw.rstrip("lLfFdD"))
        except ValueError:
            continue
        if v in (0, 1, 2):
            continue
        pos = m.start()
        head = b[hs[pos]:pos]
        if re.search(r"\bstatic\s+final\b|\bfinal\s+static\b", head) or re.match(r"\s*final\b", head):
            continue
        if re.match(r"\s*[A-Z][A-Z0-9_]*\s*\(", head):
            continue
        if re.search(r"@\w+\s*\([^)]*$", head):
            continue
        j = pos - 1
        while j >= 0 and b[j].isspace():
            j -= 1
        k = m.end()
        while k < len(b) and b[k].isspace():
            k += 1
        if j >= 0 and b[j] == "[" and k < len(b) and b[k] == "]":
            before = b[:j].rstrip()
            if re.search(r"\bnew\s+[\w.<>?, ]+?(?:\s*\[\s*\])*$", before) and not re.search(r"[\w)\]]\s*$", b[:j].rstrip()[:-0 or None][-0:]) is None:
                pass
            isdim = bool(re.search(r"\bnew\s+[\w.]+(?:\s*<[^;>]*>)?(?:\s*\[[^\]]*\])*$", before))
            if not isdim:
                continue
            if dimexempt:
                continue
        if not in_body(c, pos):
            t = owner(c, pos)
            if t is not None and not any(s < pos < e for s, e in init_spans(c)) \
                    and "static" not in head.split() and DECL.match(head):
                continue
        out.append(pos)
    return lines(c, out)


rule("JAV-NUM-001", al=True)(num_impl)
variant("JAV-NUM-001-dimexempt", num_impl, dimexempt=True)
first_of("JAV-NUM-001-first", ALL["JAV-NUM-001"])
first_of("JAV-NUM-001-dimexempt-first", ALL["JAV-NUM-001-dimexempt"])
