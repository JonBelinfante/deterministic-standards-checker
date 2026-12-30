"""Throwaway rough detectors, batch 2. Not checker code. A detector that raises returns [0]."""
import bisect
import re
from functools import lru_cache
from types import SimpleNamespace as NS

PKG = {}
for _p, _names in {
    "java.util": "Collection List Set Map Queue Deque Iterator Optional Comparator ArrayList HashMap HashSet",
    "java.lang": "Iterable Comparable Class",
}.items():
    for _n in _names.split():
        PKG[_n] = _p
RAW = ("Collection|List|Set|Map|Queue|Deque|Iterable|Iterator|Optional|Comparable|Comparator|"
       "Class|ArrayList|HashMap|HashSet")
TA = r"(?:\s*<(?:[^<>;(){}]|<(?:[^<>;(){}]|<[^<>;(){}]*>)*>)*>)?"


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


@rule("JAV-STRUCT-010")
def struct010(c):
    n = len(c.raw.split("\n"))
    if c.raw.endswith("\n"):
        n -= 1
    return [501] if n > 500 else []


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


@rule("JAV-IDIOM-001")
def idiom001(c):
    return lines(c, [m.start() for m in re.finditer(
        r"\bcase\s+[^:;{}?\n]*?:(?!:)|\bdefault\s*:(?!:)", c.b)])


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
