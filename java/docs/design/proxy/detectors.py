"""Throwaway rough detectors for the Java proxy test. Not checker code.

Each detector reads the text it is given and returns 1-based line numbers.
A detector that raises returns [0], so a bug shows as a hit on line 0.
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
    st = []
    for i, ch in enumerate(b):
        if ch == "{":
            st.append(i)
        elif ch == "}" and st:
            c.match[st.pop()] = i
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


def param_types(params):
    out = []
    for p in split_top(params):
        p = re.sub(r"\bfinal\b", " ", strip_ann(p)).strip()
        mm = re.match(r"(.*?)\s*[A-Za-z_]\w*\s*$", p, re.S)
        if mm:
            out.append(mm.group(1).strip())
    return out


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
    pushes = []
    stack, pstack = [], []
    head, par = s + 1, 0
    flag, depth = 0, 0

    def state():
        f = 1 if any(k in "lk" for k in stack) else 0
        d = 0
        for k in reversed(stack):
            if k == "k":
                break
            if k == "c":
                d += 1
        return f, d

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
            kind = classify(h)
            stack.append(kind)
            pstack.append(par)
            par = 0
            flag, depth = state()
            if kind == "c" and depth > 3:
                pushes.append(i)
            head = i + 1
        elif ch == "}":
            if stack:
                stack.pop()
                par = pstack.pop()
            flag, depth = state()
            head = i + 1
        inner[i - s] = flag
    m.an = NS(inner=inner, pushes=pushes)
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


# ---- STRUCT ----
@rule("JAV-STRUCT-007")
def struct007(c):
    n = [t for t in types(c) if t.parent is None]
    return [1] if len(n) != 1 else []


@rule("JAV-STRUCT-010")
def struct010(c):
    n = len(c.raw.split("\n"))
    if c.raw.endswith("\n"):
        n -= 1
    return [501] if n > 500 else []


# ---- LAY ----
@rule("JAV-LAY-005")
def lay005(c):
    out = []
    for i, ln in enumerate(c.raw.split("\n"), 1):
        if len(ln) <= 100 or i in c.imp_lines:
            continue
        off = c.ls[i - 1]
        if any(a < off < z for a, z in c.tb):
            continue
        body = re.sub(r"^\s*(?://+|/\*+|\*+)?\s*", "", ln).strip()
        if re.match(r"^<?https?://\S+>?$", body):
            continue
        out.append(i)
    return out


# ---- NAME ----
@rule("JAV-NAME-004")
def name004(c):
    out = []
    pat = (r"\b(?:static\s+final|final\s+static)\s+(?:int|long|short|byte|char|boolean|float|double|"
           r"Integer|Long|Short|Byte|Character|Boolean|Float|Double|String|BigInteger|BigDecimal|"
           r"Duration|Instant|LocalDate|LocalTime|LocalDateTime|Pattern|Path)\s+([A-Za-z_]\w*)\s*[=;]")
    for m in re.finditer(pat, c.b):
        if not re.fullmatch(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*", m.group(1)):
            out.append(m.start())
    return lines(c, out)


@rule("JAV-NAME-009")
def name009(c):
    out = []
    bad = {"return", "throw", "new", "case", "else", "yield", "assert", "break", "continue",
           "import", "package", "instanceof", "goto", "do", "extends", "super", "implements",
           "throws", "default"}
    pat = re.compile(r"(?<![\w.])([\w$.]+" + TA + r"(?:\s*\[\s*\])*)\s+([A-Za-z])\s*(?==|;|,|\)|:|\[)")
    for m in pat.finditer(c.b):
        if m.group(1) in bad:
            continue
        ln = c.b[c.ls[line(c, m.start()) - 1]:m.start()]
        v = m.group(2)
        if v in "ijk" and "for" in ln:
            continue
        if v == "e" and "catch" in ln:
            continue
        out.append(m.start(2))
    return lines(c, out)


# ---- IMP ----
@rule("JAV-IMP-002")
def imp002(c):
    out = []
    body = "".join(ch if line(c, i) not in c.imp_lines else (ch if ch == "\n" else " ")
                   for i, ch in enumerate(c.b))
    for s, full, off in c.imports:
        if full.endswith("*"):
            continue
        name = full.rsplit(".", 1)[1]
        if re.search(r"(?<![\w.])" + re.escape(name) + r"\b", body):
            continue
        if re.search(r"@(?:link|linkplain|see|throws|exception)\s+[\w.]*\b" + re.escape(name) + r"\b", c.com):
            continue
        out.append(off)
    return lines(c, out)


@rule("JAV-IMP-004")
def imp004(c):
    imps = [(s, f, line(c, o)) for s, f, o in c.imports]
    out = []
    for a, z in zip(imps, imps[1:]):
        blank = z[2] - a[2] - 1
        if a[0] == z[0]:
            if blank != 0 or a[1] > z[1]:
                out.append(z[2])
        elif a[0] and not z[0]:
            if blank != 1:
                out.append(z[2])
        else:
            out.append(z[2])
    return sorted(set(out))


# ---- TYPE ----
@rule("JAV-TYPE-001")
def type001(c):
    pat = re.compile(r"(?<![\w.])(ArrayList|LinkedList|HashMap|LinkedHashMap|TreeMap|HashSet|"
                     r"LinkedHashSet|TreeSet)" + TA + r"(?:\s*\[\s*\])*\s+\w+\s*(?:=|;|,|\)|\()")
    return lines(c, [m.start() for m in pat.finditer(c.b)
                     if isjdk(c, m.group(1)) and not in_body(c, m.start())])


RAW = ("Collection|List|Set|Map|Queue|Deque|Iterable|Iterator|Optional|Comparable|Comparator|"
       "Class|ArrayList|HashMap|HashSet")


@rule("JAV-TYPE-002")
def type002(c):
    out = []
    b = c.b
    for m in re.finditer(r"(?<![\w.])(" + RAW + r")\b(?!\s*[<.\w])\s+\w+\s*(?:=|;|,|\)|\(|:)", b):
        if re.search(r"instanceof\s+$", b[max(0, m.start() - 12):m.start()]):
            continue
        if isjdk(c, m.group(1)):
            out.append(m.start())
    for m in re.finditer(r"\bnew\s+(" + RAW + r")\s*(?=\()", b):
        if isjdk(c, m.group(1)):
            out.append(m.start())
    for m in re.finditer(r"\b(?:extends|implements)\s+([^{;]+?)\s*(?:\{|\bimplements\b|\bpermits\b|\bextends\b)", b):
        for el in split_top(m.group(1)):
            el = el.strip()
            if re.fullmatch(RAW, el) and isjdk(c, el):
                out.append(m.start())
    return lines(c, out)


# ---- FUNC ----
@rule("JAV-FUNC-002")
def func002(c):
    return lines(c, [m.start for m in methods(c)
                     if line(c, m.cb) - line(c, m.start) + 1 > 40])


@rule("JAV-FUNC-003")
def func003(c):
    return lines(c, [m.start for m in methods(c) if len(split_top(m.params)) > 5])


@rule("JAV-FUNC-004")
def func004(c):
    out = []
    for m in methods(c):
        out += analyse(c, m).pushes
    return lines(c, out)


@rule("JAV-FUNC-005")
def func005(c):
    out = []
    for m in methods(c):
        a = analyse(c, m)
        n = sum(1 for r in re.finditer(r"\breturn\b", c.b[m.ob:m.cb])
                if not a.inner[r.start()])
        if n > 4:
            out.append(m.start)
    return lines(c, out)


@rule("JAV-FUNC-006", al=True)
def func006(c):
    out = []
    for m in methods(c):
        if "@Override" in m.mods:
            continue
        for p in split_top(m.params):
            mm = re.search(r"\bboolean\s+(\w+)\s*$", strip_ann(p))
            if not mm:
                continue
            n = mm.group(1)
            body = c.b[m.ob:m.cb]
            if re.search(r"\b(?:if|while)\s*\(\s*!?\s*" + n + r"\s*\)", body) or \
               re.search(r"(?<![\w.])!?\s*" + n + r"\s*\?", body):
                out.append(m.start)
    return lines(c, out)


# ---- NUM ----
@rule("JAV-NUM-001", al=True)
def num001(c):
    out = []
    b = c.b
    pat = re.compile(r"(?<![\w.$])(0[xX][0-9a-fA-F_]+[lL]?|0[bB][01_]+[lL]?|"
                     r"(?:\d[\d_]*\.?[\d_]*|\.\d[\d_]*)(?:[eE][+-]?\d+)?[fFdDlL]?)(?![\w.])")
    for m in pat.finditer(b):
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
        i = m.start() - 1
        while i >= 0 and b[i] not in ";{}":
            i -= 1
        head = b[i + 1:m.start()]
        if re.search(r"\bstatic\s+final\b|\bfinal\s+static\b", head) or re.match(r"\s*final\b", head):
            continue
        if re.match(r"\s*[A-Z][A-Z0-9_]*\s*\(", head):
            continue
        if re.search(r"@\w+\s*\([^)]*$", head):
            continue
        out.append(m.start())
    return lines(c, out)


# ---- FLOW ----
@rule("JAV-FLOW-007")
def flow007(c):
    out = []
    lit = r"(?:\"[^\"]*\"|'[^']*'|\d+)"
    pat = re.compile(r"\bif\s*\(\s*(?:(\w+)\s*\.\s*equals\s*\(\s*\"[^\"]*\"\s*\)|\"[^\"]*\"\s*\.\s*equals\s*\(\s*(\w+)\s*\)|"
                     r"(\w+)\s*==\s*" + lit + r"|" + lit + r"\s*==\s*(\w+))\s*\)")
    chain, name, last = 0, None, 0
    for m in pat.finditer(c.b):
        nm = m.group(1) or m.group(2) or m.group(3) or m.group(4)
        is_else = re.search(r"\belse\s*$", c.b[max(0, m.start() - 12):m.start()])
        if is_else and nm == name:
            chain += 1
        else:
            chain, name, last = 1, nm, m.start()
        if chain == 4:
            out.append(last)
    return lines(c, out)


# ---- IDIOM ----
@rule("JAV-IDIOM-001")
def idiom001(c):
    return lines(c, [m.start() for m in re.finditer(
        r"\bcase\s+[^:;{}?\n]*?:(?!:)|\bdefault\s*:(?!:)", c.b)])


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
        dep = b.count("{", sw.ob, pos) - b.count("}", sw.ob, pos)
        if dep == 1:
            labs.append((pos, base + m.end(), m.group(0).endswith("->")))
    res = []
    for k, (ls_, le, arrow) in enumerate(labs):
        nxt = labs[k + 1][0] if k + 1 < len(labs) else sw.cb
        res.append((b[le:nxt].strip(), arrow, b[ls_:le]))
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
        if not full:
            continue
        ok = all(re.fullmatch(r"\{?\s*(?:return\s+[^;]+|throw\s+[^;]+)\s*;\s*\}?", a[0]) for a in full)
        if ok and any(a[0].lstrip("{ ").startswith("return") for a in full):
            out.append(sw.start)
    return lines(c, out)


@rule("JAV-IDIOM-003")
def idiom003(c):
    out = []
    for sw in switch_blocks(c):
        if not sw.stmt:
            continue
        ar = arms(c, sw)
        if not any(a[2].lstrip().startswith("default") for a in ar):
            continue
        full = [a for a in ar if a[0]]
        names = set()
        ok = bool(full)
        for a in full:
            mm = re.fullmatch(r"\{?\s*([\w.]+)\s*=(?!=)\s*[^;]+;\s*(?:break\s*;\s*)?\}?", a[0])
            if mm:
                names.add(mm.group(1))
            elif not re.fullmatch(r"\{?\s*throw\s+[^;]+;\s*\}?", a[0]):
                ok = False
        if ok and len(names) == 1:
            out.append(sw.start)
    return lines(c, out)


@rule("JAV-IDIOM-004")
def idiom004(c):
    out = []
    b = c.b
    for m in re.finditer(r"\b(\w+)\s+instanceof\s+([\w.]+)(?:\s*<[^<>]*>)?\s*(?=\)|&&|\|\||\?|;)", b):
        x, t = m.group(1), m.group(2)
        if re.search(r"!\s*\(?\s*$", b[max(0, m.start() - 6):m.start()]):
            continue
        in_if = re.search(r"\bif\s*\([^;{}]*$", b[max(0, m.start() - 200):m.start()])
        if in_if:
            ce = m.end()
            d = 0
            while ce < len(b):
                if b[ce] == "(":
                    d += 1
                elif b[ce] == ")":
                    if d == 0:
                        break
                    d -= 1
                ce += 1
            j = ce + 1
            while j < len(b) and b[j].isspace():
                j += 1
            if j < len(b) and b[j] == "{" and j in c.match:
                region = b[m.end():c.match[j]]
            else:
                region = b[m.end():b.find(";", j) + 1]
        elif re.match(r"\s*&&", b[m.end():m.end() + 6]):
            region = b[m.end():b.find(";", m.end()) + 1]
        else:
            continue
        simple = t.split(".")[-1]
        if re.search(r"\(\s*(?:[\w.]*\.)?" + re.escape(simple) + r"(?:\s*<[^<>]*>)?\s*\)\s*"
                     + re.escape(x) + r"\b", region):
            out.append(m.start())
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


@rule("JAV-IDIOM-009", al=True)
def idiom009(c):
    pat = re.compile(r"(\w+)\s*=\s*new\s+(?:ArrayList|LinkedList)\s*<[^;]*>\s*\(\s*\)\s*;\s*"
                     r"for\s*\([^:;)]*:[^)]*\)\s*\{?\s*"
                     r"(?:if\s*\([^{};]*\)\s*\{?\s*)?\1\s*\.\s*add\s*\([^;]*\)\s*;\s*(?:\}\s*)*")
    return lines(c, [m.start() for m in pat.finditer(c.b)])


@rule("JAV-IDIOM-010")
def idiom010(c):
    out = []
    b = c.b
    pat = re.compile(r"\bfor\s*\(\s*int\s+(\w+)\s*=\s*0\s*;\s*\1\s*<\s*(\w+)(?:\.length|\.size\(\))\s*;\s*"
                     r"(?:\1\+\+|\+\+\1|\1\s*\+=\s*1)\s*\)\s*\{")
    for m in pat.finditer(b):
        ob = m.end() - 1
        cb = c.match.get(ob)
        if cb is None:
            continue
        i, a = m.group(1), m.group(2)
        body = b[ob + 1:cb]
        if re.search(re.escape(a) + r"\s*\[\s*" + i + r"\s*\]\s*(?:[-+*/]?=(?!=)|\+\+|--)", body):
            continue
        rest = re.sub(re.escape(a) + r"\s*\[\s*" + i + r"\s*\]", " ", body)
        rest = re.sub(r"\b" + re.escape(a) + r"\s*\.\s*get\s*\(\s*" + i + r"\s*\)", " ", rest)
        if rest != body and not re.search(r"\b(?:" + i + "|" + re.escape(a) + r")\b", rest):
            out.append(m.start())
    return lines(c, out)


# ---- LAMBDA ----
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
        txt = strip_ann(ab[0].text)
        if re.match(r"\s*(?:(?:public|abstract)\s+)*<", txt):
            continue
        if "FunctionalInterface" not in t.mods:
            out.append(t.kw)
    return lines(c, out)


# ---- CLS ----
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


# ---- ERR ----
def catches(c):
    for m in re.finditer(r"\bcatch\s*\(\s*(?:final\s+)?([\w.|\s]+?)\s+(\w+)\s*\)\s*\{", c.b):
        ob = m.end() - 1
        cb = c.match.get(ob)
        if cb is not None:
            yield NS(start=m.start(), types=[x.strip() for x in m.group(1).split("|")],
                     var=m.group(2), ob=ob, cb=cb)


@rule("JAV-ERR-001")
def err001(c):
    return lines(c, [m.start() for m in re.finditer(r"\bcatch\s*\([^)]*\)\s*\{\s*\}", c.b)])


@rule("JAV-ERR-002", al=True)
def err002(c):
    out = []
    mains = [m for m in methods(c) if m.name == "main"]
    for k in catches(c):
        names = [t.split(".")[-1] for t in k.types]
        if not any(n in ("Throwable", "Exception") and isjdk(c, n) for n in names):
            continue
        if re.search(r"\bthrow\b", c.b[k.ob:k.cb]):
            continue
        if c.app and any(m.ob < k.start < m.cb for m in mains):
            continue
        out.append(k.start)
    return lines(c, out)


@rule("JAV-ERR-004", al=True)
def err004(c):
    return lines(c, [m.start for m in methods(c) if m.throws and "@Override" not in m.mods
                     and any(x.strip().split(".")[-1] in ("Exception", "Throwable")
                             for x in m.throws.split(","))])


@rule("JAV-ERR-005")
def err005(c):
    out = []
    for k in catches(c):
        for m in re.finditer(r"\bthrow\s+new\s+RuntimeException\s*\(", c.b[k.ob:k.cb]):
            op = k.ob + m.end() - 1
            ce = match_paren(c.b, op)
            if ce is not None and not re.search(r"\b" + k.var + r"\b", c.b[op:ce]):
                out.append(op)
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


# ---- IMM ----
@rule("JAV-IMM-001", al=True)
def imm001(c):
    out = []
    b = c.b
    ctor_spans = [(m.ob, m.cb) for m in methods(c) if m.ret is None]
    init_spans = []
    for t in types(c):
        for sg in members(c, t.open, t.close):
            if sg.kind == "block" and sg.sub == "init":
                init_spans.append((sg.s, sg.e))
    for m in re.finditer(r"(?:(?<=[;{}])|\A)\s*private\s+(?!static\b|final\b|volatile\b)"
                         r"([\w<>\[\],.? ]+?)\s+(\w+)\s*(=|;)", b):
        n = m.group(2)
        if in_body(c, m.start()):
            continue
        asg = re.compile(r"(?<![\w])(?:this\.|\w+\.)?" + n +
                         r"\s*(?:=(?!=)|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<=|>>=|\+\+|--)|(?:\+\+|--)\s*(?:this\.)?" + n + r"\b")
        init = m.group(3) == "="
        in_ctor = False
        other = False
        for a in asg.finditer(b):
            if m.start() <= a.start() < m.end():
                continue
            if any(s < a.start() < e for s, e in ctor_spans + init_spans):
                in_ctor = True
            else:
                other = True
        if (init or in_ctor) and not other:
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


# ---- OPT ----
@rule("JAV-OPT-001", al=True)
def opt001(c):
    out = []
    for m in methods(c):
        if m.ret and re.match(r"(?:" + COLL + r"|Optional)\b", m.ret):
            a = analyse(c, m)
            out += [m.ob + r.start() for r in re.finditer(r"\breturn\s+null\s*;", c.b[m.ob:m.cb])
                    if not a.inner[r.start()]]
    return lines(c, out)


PRIMS = {"void", "int", "long", "short", "byte", "char", "boolean", "float", "double"}


@rule("JAV-OPT-002", al=True)
def opt002(c):
    out = []
    for m in methods(c):
        if not m.ret or m.ret in PRIMS or "@Override" in m.mods \
                or re.match(r"(?:" + COLL + r"|Optional)\b", m.ret):
            continue
        a = analyse(c, m)
        out += [m.ob + r.start() for r in re.finditer(r"\breturn\s+null\s*;", c.b[m.ob:m.cb])
                if not a.inner[r.start()]]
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


# ---- API ----
@rule("JAV-API-001")
def api001(c):
    out = []
    for m in re.finditer(r"(?<![\w.])(Vector|Hashtable|Stack|Dictionary|StringBuffer)\b", c.b):
        if line(c, m.start()) in c.imp_lines:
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


@rule("JAV-API-004")
def api004(c):
    out = []
    mains = [m for m in methods(c) if m.name == "main"]
    for m in re.finditer(r"\bSystem\s*\.\s*exit\s*\(|\bRuntime\s*\.\s*getRuntime\s*\(\s*\)\s*\.\s*(?:exit|halt)\s*\(",
                         c.b):
        if c.app and any(x.ob < m.start() < x.cb for x in mains):
            continue
        out.append(m.start())
    return lines(c, out)


@rule("JAV-API-006", al=True)
def api006(c):
    return lines(c, [m.start() for m in re.finditer(r"\b(?:setAccessible|trySetAccessible)\s*\(", c.b)])


# ---- CONC ----
@rule("JAV-CONC-001", al=True)
def conc001(c):
    return lines(c, [m.start() for m in re.finditer(r"\bnew\s+Thread\s*\(|\bextends\s+Thread\b", c.b)])


@rule("JAV-CONC-002", al=True)
def conc002(c):
    return lines(c, [m.start for m in methods(c)
                     if re.search(r"\bpublic\b", m.mods) and re.search(r"\bsynchronized\b", m.mods)])


# ---- DOC ----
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


# ---- CMT ----
CODEISH = [
    r"[\w$.]+(?:\[[^\]]*\])?\s*[-+*/|&]?=(?!=)\s*[^=].*;",
    r"(?:[\w$.<>\[\]?,]+\s+)+[\w$]+\s*=[^=].*;",
    r"[\w$.]+\s*\(.*\)\s*;",
    r"(?:return|throw|break|continue)\b.*;",
    r"[\w$.]+(?:\+\+|--)\s*;",
    r"(?:if|for|while|switch|catch)\s*\(.*\)\s*\{",
    r"\}\s*(?:else|catch|finally)\b.*\{",
    r"(?:else|try|finally|do)\s*\{",
]


@rule("JAV-CMT-001")
def cmt001(c):
    out = []
    for i, ln in enumerate(c.com.split("\n"), 1):
        s = ln.strip()
        if s.startswith("//"):
            t = s.lstrip("/").strip()
        elif s.startswith("/*") and s.endswith("*/") and not s.startswith("/**"):
            t = s[2:-2].strip()
        else:
            continue
        if t and t[-1] in ";{}" and any(re.fullmatch(p, t) for p in CODEISH):
            out.append(i)
    return out


@rule("JAV-CMT-004")
def cmt004(c):
    return lines(c, [m.start() for m in re.finditer(r"@Suppress(?:Warnings|FBWarnings)\b", c.b)])
