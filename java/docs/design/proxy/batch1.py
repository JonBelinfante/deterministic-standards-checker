"""Throwaway rough detectors, batch 1. Not checker code. A detector that raises returns [0]."""
import bisect
import re
from functools import lru_cache
from types import SimpleNamespace as NS

PKG = {}
for _p, _names in {
    "java.util": "Vector Hashtable Stack Dictionary Date Calendar GregorianCalendar",
    "java.lang": "StringBuffer Thread",
}.items():
    for _n in _names.split():
        PKG[_n] = _p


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
                   for m in re.finditer(r"^[ \t]*(?:import|package)\s[^;]*;", b, re.M)}
    c.full = {f for s, f, _ in c.imports if not s}
    c.test = bool(re.search(r"import\s+(?:static\s+)?(?:org\.junit|org\.testng|junit\.framework)", b)
                  or re.search(r"@Test\b", b))
    c.app = bool(re.search(r"\bpublic\s+static\s+void\s+main\s*\(", b))
    c.typenames = set(re.findall(r"\b(?:class|interface|enum|record)\s+(\w+)", b))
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
    return pkg == "java.lang" or (pkg + ".*") in c.full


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


@rule("JAV-API-001")
def api001(c):
    out = []
    for m in re.finditer(r"(?<![\w.])(Vector|Hashtable|Stack|Dictionary|StringBuffer)\b", c.b):
        if line(c, m.start()) not in c.imp_lines and isjdk(c, m.group(1)):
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
    mains = [(m.end() - 1, c.match.get(m.end() - 1, -1))
             for m in re.finditer(r"\bvoid\s+main\s*\([^)]*\)\s*(?:throws[^{]*)?\{", c.b)]
    for m in re.finditer(r"\bSystem\s*\.\s*exit\s*\(|\bRuntime\s*\.\s*getRuntime\s*\(\s*\)\s*\.\s*(?:exit|halt)\s*\(",
                         c.b):
        if c.app and any(a < m.start() < z for a, z in mains):
            continue
        out.append(m.start())
    return lines(c, out)


@rule("JAV-API-006", al=True)
def api006(c):
    return lines(c, [m.start() for m in re.finditer(r"\b(?:setAccessible|trySetAccessible)\s*\(", c.b)])


@rule("JAV-CONC-001", al=True)
def conc001(c):
    return lines(c, [m.start() for m in re.finditer(r"\bnew\s+Thread\s*\(|\bextends\s+Thread\b", c.b)])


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
