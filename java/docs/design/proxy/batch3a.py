"""Throwaway rough detectors, batch 3a. Not checker code. A detector that raises returns [0]."""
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
CTRL = re.compile(r"^(?:else|if|for|while|do|switch|try|catch|finally|synchronized)\b")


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
    return c


def line(c, off):
    return bisect.bisect_right(c.ls, off)


def lines(c, offs):
    return sorted({line(c, o) for o in offs})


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
