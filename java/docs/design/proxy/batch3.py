"""Throwaway rough detectors, batch 3. Not checker code. A detector that raises returns [0]."""
import bisect
import re
from functools import lru_cache
from types import SimpleNamespace as NS

KW = {"if", "for", "while", "switch", "catch", "synchronized", "try", "return",
      "new", "else", "do", "throw", "assert", "super", "this", "case", "default", "yield"}
PKG = {"Exception": "java.lang", "Throwable": "java.lang"}
COLL = ("Collection|List|Set|Map|Queue|Deque|ArrayList|LinkedList|HashMap|LinkedHashMap|"
        "TreeMap|HashSet|LinkedHashSet|TreeSet|ArrayDeque|SortedMap|NavigableMap|SortedSet|"
        "NavigableSet|ConcurrentMap|ConcurrentHashMap")
PRIMS = {"void", "int", "long", "short", "byte", "char", "boolean", "float", "double"}
HDR = re.compile(r"""(?:(?<=[;{}])|\A)\s*
 (?P<mods>(?:(?:@[\w.]+(?:\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))?|public|protected|private|static|final|abstract|synchronized|native|default|strictfp|sealed|non-sealed)\s+)*)
 (?P<tp><[^<>]*(?:<[^<>]*>[^<>]*)*>\s*)?
 (?:(?P<ret>[\w.]+(?:\s*<(?:[^<>]|<(?:[^<>]|<[^<>]*>)*>)*>)?(?:\s*\[\s*\])*(?:\s*\.\.\.)?)\s+)?
 (?P<name>[A-Za-z_]\w*)\s*\((?P<params>(?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)
 (?:\s*\[\s*\])*\s*(?:throws\s+(?P<throws>[\w.\s,]+?)\s*)?\{""", re.X)
CTRL = re.compile(r"^(?:else|if|for|while|do|switch|try|catch|finally|synchronized)\b")


def _scan(text):
    n = len(text)
    code = list(text)
    com = [c if c in "\r\n" else " " for c in text]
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
    return "".join(code), "".join(com)


@lru_cache(maxsize=3)
def ctx(text):
    c = NS()
    c.raw = text
    c.b, c.com = _scan(text)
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
    c.test = bool(re.search(r"import\s+(?:static\s+)?(?:org\.junit|org\.testng|junit\.framework)", b)
                  or re.search(r"@Test\b", b))
    c.app = bool(re.search(r"\bpublic\s+static\s+void\s+main\s*\(", b))
    c.typenames = set(re.findall(r"\b(?:class|interface|enum|record)\s+(\w+)", b))
    c.ms = None
    return c


def line(c, off):
    return bisect.bisect_right(c.ls, off)


def lines(c, offs):
    return sorted({line(c, o) for o in offs})


def isjdk(c, name):
    pkg = PKG.get(name)
    if pkg is None or name in c.typenames:
        return False
    for s, f, _ in c.imports:
        if not s and f.endswith("." + name):
            return f == pkg + "." + name
    return True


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


def strip_ann(t):
    return re.sub(r"@[\w.]+(?:\((?:[^()]|\([^()]*\))*\))?", " ", t)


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
                      throws=m.group("throws"), start=m.start("mods"), ob=ob, cb=cb, an=None))
    c.ms = res
    return res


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
            kind = classify(" ".join(b[head:i].split()))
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


@rule("JAV-FUNC-002")
def func002(c):
    return lines(c, [m.start for m in methods(c) if line(c, m.cb) - line(c, m.start) + 1 > 40])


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
        n = sum(1 for r in re.finditer(r"\breturn\b", c.b[m.ob:m.cb]) if not a.inner[r.start()])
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


@rule("JAV-ERR-004", al=True)
def err004(c):
    return lines(c, [m.start for m in methods(c) if m.throws and "@Override" not in m.mods
                     and any(x.strip().split(".")[-1] in ("Exception", "Throwable")
                             for x in m.throws.split(","))])


@rule("JAV-CONC-002", al=True)
def conc002(c):
    return lines(c, [m.start for m in methods(c)
                     if re.search(r"\bpublic\b", m.mods) and re.search(r"\bsynchronized\b", m.mods)])


@rule("JAV-OPT-001", al=True)
def opt001(c):
    out = []
    for m in methods(c):
        if m.ret and re.match(r"(?:" + COLL + r"|Optional)\b", m.ret):
            a = analyse(c, m)
            out += [m.ob + r.start() for r in re.finditer(r"\breturn\s+null\s*;", c.b[m.ob:m.cb])
                    if not a.inner[r.start()]]
    return lines(c, out)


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
