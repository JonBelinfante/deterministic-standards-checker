"""Paper audit for phase B: run the proposed rules (docs/dockerfile-standard.md) as rough checks over the corpus, before any
checker exists. A rule that fires on a good file is a conflict to settle (change the rule or the file); a rule that does
not fire on its failing file is a gap. Rough on purpose: this is a thinking tool, not the checker.   python3 paper_audit.py
"""
import glob
import re
from pathlib import Path

def logical_lines(text):
    """Instructions as Docker reads them: continuations joined, comment lines dropped."""
    out, cur = [], ""
    ending = None
    for raw in text.replace("\r\n", "\n").lstrip("\ufeff").split("\n"):
        s = raw.strip()
        if ending is not None:
            if s == ending:
                ending = None
            continue
        m = re.search(r"<<-?\s*[\'\"]?(\w+)[\'\"]?", raw)
        if m and re.match(r"\s*(RUN|COPY)\b", raw):
            out.append(raw.strip())
            ending = m.group(1)
            continue
        if not cur and (s.startswith("#") or not s):
            continue
        if cur and s.startswith("#"):
            continue
        if raw.rstrip().endswith("\\"):
            cur += " " + raw.rstrip()[:-1].strip()
            continue
        out.append((cur + " " + s).strip())
        cur = ""
    return out

def stages(lines):
    """[(name, [instructions])]; ARG before the first FROM is kept in stage None."""
    res, cur = [], (None, [])
    for l in lines:
        if l.upper().startswith("FROM "):
            res.append(cur)
            m = re.match(r"FROM\s+(?:--\S+\s+)?(\S+)(?:\s+AS\s+(\S+))?", l, re.I)
            cur = (m.group(2) if m else None, [l])
        else:
            cur[1].append(l)
    res.append(cur)
    return [s for s in res if s[1]]

SENSITIVE = ("PASSWORD", "PASSWD", "SECRET", "TOKEN", "KEY", "CREDENTIAL", "CREDENTIALS", "PRIVATE")

def kw(l):
    return l.split(None, 1)[0].upper() if l.split() else ""

def checks(text):
    f = {}
    lines = logical_lines(text)
    st = stages(lines)
    known = {"FROM", "RUN", "CMD", "LABEL", "MAINTAINER", "EXPOSE", "ENV", "ADD", "COPY", "ENTRYPOINT", "VOLUME", "USER", "WORKDIR", "ARG", "ONBUILD", "STOPSIGNAL", "HEALTHCHECK", "SHELL"}
    for l in lines:
        word = l.split(None, 1)[0] if l.split() else ""
        if word.upper() not in known:
            f.setdefault("STRUCT-001", []).append(word)
        elif word != word.upper():
            f.setdefault("STRUCT-004", []).append(word)
    if lines and kw(lines[0]) not in ("FROM", "ARG"):
        f["STRUCT-003"] = [lines[0][:30]]
    raw = text.encode("utf-8")
    if raw.startswith(b"\xef\xbb\xbf") or b"\r\n" in raw or not raw.endswith(b"\n"):
        f["STRUCT-002"] = ["BOM, CRLF or no final newline"]
    runs = [l for l in lines if kw(l) == "RUN"]
    for i, body in enumerate(runs):
        if "apt-get update" in body and "apt-get install" not in body and any("apt-get install" in b for b in runs[i + 1:]):
            f.setdefault("PKG-003", []).append(body[:50])
    froms = [l for l in lines if kw(l) == "FROM"]
    defaults = {}
    for l in lines:
        if kw(l) == "FROM":
            break
        if kw(l) == "ARG":
            nm, _, dv = l.split(None, 1)[1].partition("=")
            defaults[nm.strip()] = dv.strip()
            if "=" not in l and any(re.search(r"\$\{?" + re.escape(nm.strip()) + r"\b", fl) for fl in froms):
                f.setdefault("BASE-004", []).append(nm)
    for l in froms:
        m = re.match(r"FROM\s+(?:--\S+\s+)?(\S+)", l, re.I)
        ref = m.group(1)
        if "mcr.microsoft.com/windows" in ref:
            f.setdefault("STRUCT-007", []).append(ref)
        ref = re.sub(r"\$\{?(\w+)\}?", lambda mm: defaults.get(mm.group(1), mm.group(0)), ref)
        if ref.lower() == "scratch" or any(ref == s[0] for s in st if s[0]):
            continue
        if ref.startswith("${") or ref.startswith("$") or "$" in ref:
            continue
        if "@sha256:" in ref:
            continue
        if ":" not in ref.split("/")[-1]:
            f.setdefault("BASE-001", []).append(ref)
        elif ref.endswith(":latest"):
            f.setdefault("BASE-002", []).append(ref)
        elif not re.search(r"\d+\.\d+|\d{8}", ref.split(":", 1)[1]):
            f.setdefault("BASE-003", []).append(ref)
    for l in lines:
        if kw(l) == "ARG" and re.search(r"=.*:latest\b", l):
            f.setdefault("BASE-002", []).append(l)
    final = st[-1][1]
    users = [l.split(None, 1)[1] for l in final if kw(l) == "USER"]
    if not users:
        f["USER-001"] = ["no USER in the final stage"]
    elif re.match(r"(root|0)(:|$)", users[-1]):
        f["USER-002"] = [users[-1]]
    for l in lines:
        if kw(l) in ("CMD", "ENTRYPOINT") and not l.split(None, 1)[1].lstrip().startswith("["):
            f.setdefault("CMD-001", []).append(l[:50])
        if kw(l) in ("CMD", "ENTRYPOINT") and re.match(r'.*\[\s*"(sh|bash)"\s*,\s*"-c"', l):
            f.setdefault("CMD-002", []).append(l[:50])
    for s in st:
        for k in ("CMD", "ENTRYPOINT"):
            if sum(1 for l in s[1] if kw(l) == k) > 1:
                f.setdefault("CMD-003", []).append(k)
    for l in lines:
        if kw(l) != "RUN":
            continue
        body = l[4:]
        if "apt-get install" in body and "--no-install-recommends" not in body:
            f.setdefault("PKG-001", []).append(body[:50])
        if "apt-get install" in body and "/var/lib/apt/lists" not in body:
            f.setdefault("PKG-002", []).append(body[:50])
        if re.search(r"pip3? install", body) and "-r " not in body and "--requirement" not in body:
            pk = re.sub(r".*pip3? install", "", body).split()
            pk = [p for p in pk if not p.startswith("-")]
            if pk and any("==" not in p for p in pk):
                f.setdefault("PKG-004", []).append(body[:50])
        if re.search(r"npm install", body):
            f.setdefault("PKG-005", []).append(body[:50])
        if len([c for c in re.split(r"&&|;", body) if c.strip()]) > 5:
            f.setdefault("RUN-001", []).append(body[:50])
        if re.search(r"(^|[;&|]\s*|\s)(if|for|while|case)\s", body) and not body.startswith("--mount"):
            f.setdefault("RUN-002", []).append(body[:50])
        if body.startswith("<<"):
            f.setdefault("RUN-003", []).append(body[:50])
        if re.search(r"\|\s*(sh|bash|zsh|dash)\b", body):
            f.setdefault("RUN-004", []).append(body[:50])
        if re.search(r"\beval\b", body):
            f.setdefault("RUN-005", []).append(body[:50])
        if re.search(r"\bsudo\b", body):
            f.setdefault("RUN-006", []).append(body[:50])
        if re.search(r"(^|&&|;)\s*cd\s", body):
            f.setdefault("RUN-007", []).append(body[:50])
        if re.search(r"\bgo install\b", body) and re.search(r"go install\s+\S+(@latest|\s|$)", body.replace("&&", " && ").split("&&")[0]) and "@v" not in body.split("go install", 1)[1].split("&&")[0]:
            f.setdefault("PKG-007", []).append(body[:50])
        if re.search(r"\bgo get\b", body):
            f.setdefault("PKG-007", []).append(body[:50])
        if "apk add" in body and "--no-cache" not in body:
            f.setdefault("PKG-006", []).append(body[:50])
        if re.search(r"(^|&&|;|\|)\s*(curl|wget)\b", body) and not re.search(r"sha256sum|sha512sum|gpg --verify|--checksum", body):
            f.setdefault("RUN-008", []).append(body[:50])
        if re.search(r"chmod\s+(-R\s+)?(0?777|a\+w|o\+w)|chpasswd", body):
            f.setdefault("MODE-001" if "chmod" in body else "SEC-005", []).append(body[:50])
        if re.search(r"://[^/\s:@]+:[^/\s@]+@", body):
            f.setdefault("SEC-002", []).append(body[:50])
    for l in lines:
        if kw(l) == "ADD":
            src = l.split()[1:-1]
            src = [x for x in src if not x.startswith("--")]
            if any(x.startswith("http") for x in src):
                f.setdefault("COPY-002", []).append(l[:50])
            elif not any(re.search(r"\.(tar|tgz|tar\.gz|tar\.xz|tar\.bz2)$", x) for x in src):
                f.setdefault("COPY-001", []).append(l[:50])
    for l in final:
        if kw(l) == "COPY" and "--from" not in l and re.search(r"^COPY\s(--\S+\s+)*\.\s", l + " "):
            f.setdefault("COPY-003", []).append(l[:50])
    for l in lines:
        if kw(l) in ("COPY", "ADD") and re.search(r"(\.env|\.pem|id_rsa|\.npmrc|\.netrc|\.key)(\s|$)", l):
            f.setdefault("SEC-003", []).append(l[:50])
    for l in lines:
        if kw(l) in ("ENV", "ARG"):
            for name in re.findall(r"(?:^|\s)([A-Za-z_][A-Za-z0-9_]*)(?:=|\s|$)", l.split(None, 1)[1] if len(l.split()) > 1 else ""):
                parts = name.upper().split("_")
                if any(p in SENSITIVE for p in parts) and parts[-1] not in ("FILE", "PATH", "DIR", "SHA256", "SHA512", "CHECKSUM", "DIGEST"):
                    val = re.search(re.escape(name) + r"=(\S*)", l)
                    if kw(l) == "ARG" or not (val and val.group(1).startswith("/run/secrets/")):
                        f.setdefault("SEC-001", []).append(l[:50])
                    break
        if kw(l) == "ENV" and re.match(r"ENV\s+[A-Za-z_][A-Za-z0-9_]*\s+[^=\s]", l) and "=" not in l.split()[1]:
            f.setdefault("ENV-001", []).append(l[:50])
        if kw(l) == "WORKDIR" and not re.match(r"WORKDIR\s+([/$]|[A-Za-z]:|\"?\$)", l):
            f.setdefault("MISC-001", []).append(l[:50])
        if kw(l) == "EXPOSE" and re.search(r"\b(22|23|3389)\b", l):
            f.setdefault("MISC-003", []).append(l[:50])
        if kw(l) == "ONBUILD":
            f.setdefault("STRUCT-006", []).append(l[:50])
        if kw(l) == "HEALTHCHECK" and re.search(r"\|\|\s*(true|exit 0)", l):
            f.setdefault("HLTH-001", []).append(l[:50])
        if kw(l) == "LABEL" and re.search(r"(?:^|\s)(maintainer|version)=", l):
            f.setdefault("LBL-001", []).append(l[:50])
    global_args = {l.split(None, 1)[1].split("=")[0].strip() for l in st[0][1] if kw(l) == "ARG"} if st and st[0][0] is None and not st[0][1][0].upper().startswith("FROM") else set()
    predefined = {"PATH", "HOME", "TARGETOS", "TARGETARCH", "TARGETPLATFORM", "BUILDPLATFORM", "TARGETVARIANT", "BUILDOS", "BUILDARCH"}
    for name, ins in st[1:] if global_args or (st and not st[0][1][0].upper().startswith("FROM")) else st:
        declared = set(); used = []
        for l in ins[1:]:
            if kw(l) == "ARG":
                declared.add(l.split(None, 1)[1].split("=")[0].strip())
            elif kw(l) == "ENV":
                declared |= set(re.findall(r"([A-Za-z_][A-Za-z0-9_]*)=", l))
            elif kw(l) in ("RUN", "COPY", "WORKDIR", "LABEL", "ADD"):
                used += re.findall(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)", l) if "--mount" not in l else []
        for u in used:
            if u in global_args and u not in declared and u not in predefined:
                f.setdefault("ENV-002", []).append(f"{u} used in stage {name or ''} without ARG")
    for name, ins in st:
        wd = False
        for l in ins:
            if kw(l) == "FROM":
                m = re.match(r"FROM\s+(?:--\S+\s+)?(\S+)", l, re.I)
                if m and any(m.group(1) == s[0] for s in st if s[0]):
                    wd = True
            if kw(l) == "WORKDIR":
                wd = True
            if kw(l) in ("COPY", "ADD") and "--from" not in l:
                dest = l.split()[-1]
                if not wd and not dest.startswith(("/", "$", "<<", "\"")) and not re.match(r"[A-Za-z]:", dest):
                    f.setdefault("MISC-002", []).append(l[:50])
    bk = re.search(r"--mount|^(RUN|COPY)\s+(--\S+\s+)*<<|COPY\s+--link|ADD\s+--checksum", "\n".join(lines), re.M)
    first = text.lstrip("\ufeff").split("\n", 1)[0]
    if bk and not first.startswith("# syntax=docker/dockerfile"):
        f["STRUCT-005"] = ["BuildKit-only syntax without the directive"]
    if re.search(r"(?m)^\s*#\s*escape\s*=\s*`", text):
        f.setdefault("STRUCT-007", []).append("escape=`")
    install = re.compile(r"pip3? install -r|pip3? install --no-cache-dir -r|npm ci|npm install|go mod download|bundle install|mvn -B -q dependency|composer install|dotnet restore|cargo build")
    for name, ins in st:
        copied_all = False
        for l in ins:
            if kw(l) == "COPY" and "--from" not in l:
                parts = [x for x in l.split()[1:] if not x.startswith("--")]
                if parts and parts[0] == ".":
                    copied_all = True
            if kw(l) == "RUN" and copied_all and install.search(l):
                f.setdefault("LAYER-001", []).append(l[:50])
                break
    # RUN-009: a pipe needs pipefail from a SHELL in this stage or in the stage it is built from
    pf = {}
    for name, ins in st:
        has = False
        base = ins[0] if ins else ""
        m0 = re.match(r"FROM\s+(?:--\S+\s+)?(\S+)", base, re.I)
        if m0 and m0.group(1) in pf:
            has = pf[m0.group(1)]
        for l in ins:
            if kw(l) == "SHELL" and "pipefail" in l:
                has = True
            if kw(l) == "RUN" and not has:
                body = re.sub(r"'[^']*'|\"[^\"]*\"", "", l[4:]).replace("||", "")
                if "|" in body:
                    f.setdefault("RUN-009", []).append(l[:50])
        if name:
            pf[name] = has
    cmd = re.compile(r"(?:^|[\s\"',\[])(?:--)?([A-Za-z][A-Za-z0-9_.-]*)=([^\s\",\]]+)")
    for l in lines:
        if kw(l) in ("RUN", "CMD", "ENTRYPOINT", "HEALTHCHECK"):
            for m in cmd.finditer(l[len(kw(l)):]):
                name, val = m.group(1), m.group(2).strip("\"'")
                parts = re.split(r"[_.-]", name.upper())
                if any(x in SENSITIVE for x in parts) and parts[-1] not in ("FILE", "PATH", "DIR", "SHA256", "SHA512", "CHECKSUM", "DIGEST") and not val.startswith(("$", "/run/secrets/", "[", "]")) and val.lower() not in ("", "0", "1", "true", "false", "yes", "no") and kw(l) != "ENV":
                    f.setdefault("SEC-005", []).append(l[:50])
            for hm in re.finditer(r"(?:Authorization|X-Api-Key|X-Auth-Token):\s*(?:(?:Bearer|Basic|Token)\s+)?(\S+)", l):
                if not hm.group(1).startswith(("$", '"', "'")):
                    f.setdefault("SEC-005", []).append(l[:50])
            if re.search(r"\b(mysql|mysqladmin|mysqldump)\b[^;&|]*\s-p\S", l):
                f.setdefault("SEC-005", []).append(l[:50])
        verif = re.search(r"curl\b[^;&|]*\s(-k|--insecure)\b|wget\b[^;&|]*--no-check-certificate|--trusted-host|sslVerify=false|strict-ssl\s+false|--allow-unauthenticated|StrictHostKeyChecking=no|GIT_SSL_NO_VERIFY|NODE_TLS_REJECT_UNAUTHORIZED=0|PYTHONHTTPSVERIFY=0", l)
        if verif and kw(l) in ("RUN", "ENV"):
            f.setdefault("SEC-006", []).append(l[:50])
    names = [s[0] for s in st if s[0]]
    if len(names) != len(set(names)):
        f["STAGE-001"] = ["duplicate stage name"]
    for l in lines:
        m = re.search(r"--from=(\S+)", l)
        if m and not m.group(1).isdigit() and m.group(1) not in names and "/" not in m.group(1) and ":" not in m.group(1):
            f.setdefault("STAGE-002", []).append(m.group(1))
    return f

def main():
    good = sorted(p for p in glob.glob("[0-9][0-9]-*.Dockerfile") if not p.startswith("9"))
    print("GOOD / EDGE files that trip a proposed rule (each is a conflict to settle):")
    bad = 0
    for p in good:
        r = checks(Path(p).read_text())
        for rule, ex in sorted(r.items()):
            bad += 1
            print(f"  {p:42} {rule:10} {ex[0][:60]}")
    print(f"  -> {bad} conflicts in {len(good)} files\n")
    print("NEAR-MISS files (expected PASS) that trip a rule:")
    n = 0
    for p in sorted(glob.glob("near-miss/*.Dockerfile")):
        for rule, ex in sorted(checks(Path(p).read_text()).items()):
            n += 1
            print(f"  {p:48} {rule:10} {ex[0][:50]}")
    print(f"  -> {n}\n")
    print("FAILURE files whose own rule did not fire (gaps):")
    g = 0
    import re as _re
    manifest = Path("FAILURES.md").read_text()
    for p in sorted(glob.glob("failures/F-*.Dockerfile")):
        fam_id = _re.match(r"failures/F-([A-Z]+-\d+)-", p).group(1)
        hit = checks(Path(p).read_bytes().decode("utf-8"))
        print(f"  {fam_id:10} -> {', '.join(sorted(hit)) or 'NOTHING'}")
        g += not hit
    print(f"  -> {g} failure files trip no rule")

if __name__ == "__main__":
    main()
