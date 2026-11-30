"""Throwaway paper audit of the nine proxy rules over a set of Python files."""
import ast
import collections
import re
import sys
from pathlib import Path

RULES = ["DATA-002", "DATA-004", "DATA-005", "FLOW-003", "FLOW-004",
         "SEC-004", "SEC-007", "SCOPE-006", "DYN-006"]
SECRET = re.compile(r"password|secret|token|key|salt|nonce", re.I)


def is_dataclass(c):
    for d in c.decorator_list:
        n = d.func if isinstance(d, ast.Call) else d
        if (isinstance(n, ast.Name) and n.id == "dataclass") or (
                isinstance(n, ast.Attribute) and n.attr == "dataclass"):
            return d
    return None


def data002(t):
    for c in ast.walk(t):
        if not isinstance(c, ast.ClassDef):
            continue
        body = [b for b in c.body if not (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant))]
        if len(body) != 1 or not isinstance(body[0], ast.FunctionDef) or body[0].name != "__init__":
            continue
        f = body[0]
        params = {a.arg for a in f.args.args[1:]}
        stmts = [s for s in f.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
        if stmts and all(isinstance(s, ast.Assign) and isinstance(s.value, ast.Name)
                         and s.value.id in params and isinstance(s.targets[0], ast.Attribute)
                         for s in stmts):
            yield c.lineno, c.name


def data004(t):
    attrs_set = {n.attr for n in ast.walk(t) if isinstance(n, (ast.Attribute,))
                 and isinstance(n.ctx, ast.Store)}
    for c in ast.walk(t):
        if isinstance(c, ast.ClassDef):
            d = is_dataclass(c)
            if d is None:
                continue
            frozen = isinstance(d, ast.Call) and any(
                k.arg == "frozen" and getattr(k.value, "value", False) for k in d.keywords)
            fields = {b.target.id for b in c.body if isinstance(b, ast.AnnAssign)
                      and isinstance(b.target, ast.Name)}
            if not frozen and not (fields & attrs_set):
                yield c.lineno, c.name


def data005(t):
    names = [s.targets[0].id for s in t.body if isinstance(s, ast.Assign)
             and isinstance(s.targets[0], ast.Name) and s.targets[0].id.isupper()
             and "_" in s.targets[0].id]
    pre = collections.Counter(n.split("_")[0] for n in names)
    for p, k in pre.items():
        if k >= 3:
            yield 1, f"{p}_* x{k}"


def flow003(t):
    for n in ast.walk(t):
        if isinstance(n, ast.For) and not n.orelse and len(n.body) == 1:
            b = n.body[0]
            if isinstance(b, ast.If) and not b.orelse and len(b.body) == 1:
                b = b.body[0]
            if (isinstance(b, ast.Expr) and isinstance(b.value, ast.Call)
                    and isinstance(b.value.func, ast.Attribute) and b.value.func.attr == "append"):
                yield n.lineno, "for-append"


def _subject(test):
    if isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], (ast.Eq, ast.Is)) \
            and isinstance(test.left, ast.Name) and isinstance(test.comparators[0], ast.Constant):
        return test.left.id
    if isinstance(test, ast.Call) and getattr(test.func, "id", "") == "isinstance" and isinstance(test.args[0], ast.Name):
        return test.args[0].id
    return None


def flow004(t):
    seen = set()
    for n in ast.walk(t):
        if isinstance(n, ast.If) and id(n) not in seen:
            subj, depth, cur = _subject(n.test), 1, n
            while subj and len(cur.orelse) == 1 and isinstance(cur.orelse[0], ast.If):
                cur = cur.orelse[0]
                seen.add(id(cur))
                if _subject(cur.test) != subj:
                    subj = None
                    break
                depth += 1
            if subj and depth >= 4:
                yield n.lineno, f"chain on {subj} x{depth}"


def sec004(t):
    for n in ast.walk(t):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call):
            f = n.value.func
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "random":
                tg = n.targets[0]
                nm = tg.id if isinstance(tg, ast.Name) else getattr(tg, "attr", "")
                if SECRET.search(nm):
                    yield n.lineno, nm


def sec007(t):
    for n in ast.walk(t):
        mods = []
        if isinstance(n, ast.Import):
            mods = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom) and n.module:
            mods = [n.module]
        for m in mods:
            if re.match(r"xml\.(etree|dom|sax)", m):
                yield n.lineno, m


def scope006(t):
    for f in ast.walk(t):
        if not isinstance(f, ast.FunctionDef):
            continue
        if f.name.startswith("__") or any(
                getattr(d, "id", getattr(d, "attr", "")) in ("override", "abstractmethod") for d in f.decorator_list):
            continue
        a = f.args
        params = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
        params += [a.vararg.arg] if a.vararg else []
        params += [a.kwarg.arg] if a.kwarg else []
        used = {n.id for n in ast.walk(f) if isinstance(n, ast.Name)}
        for p in params:
            if p in ("self", "cls") or p.startswith("_") or p in used:
                continue
            yield f.lineno, f"{f.name}({p})"


def dyn006(t):
    for c in ast.walk(t):
        if isinstance(c, ast.ClassDef):
            for k in c.keywords:
                if k.arg == "metaclass" and getattr(k.value, "id", getattr(k.value, "attr", "")) != "ABCMeta":
                    yield c.lineno, c.name
            for b in c.body:
                if isinstance(b, ast.FunctionDef) and b.name == "__init_subclass__":
                    yield b.lineno, c.name


CHECK = dict(zip(RULES, [data002, data004, data005, flow003, flow004, sec004, sec007, scope006, dyn006]))


def main(label, root):
    files = [p for p in Path(root).rglob("*.py")
             if not any(x in p.parts for x in ("site-packages", "test", "tests", "lib2to3", "idlelib",
                                               "vendor", "corpus", "testdata", "tkinter"))]
    hits = {r: [] for r in RULES}
    n = 0
    for p in sorted(files):
        try:
            t = ast.parse(p.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError, ValueError):
            continue
        n += 1
        for r, fn in CHECK.items():
            for ln, what in fn(t):
                hits[r].append(f"{p}:{ln} {what}")
    print(f"== {label}: {n} files")
    for r in RULES:
        print(f"{r}: {len(hits[r])}")
        for h in hits[r][:6]:
            print("    ", h)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
