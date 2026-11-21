"""Rebuild failures/, near-miss/, legacy/ and FAILURES.md from the good corpus files (run from this folder: python3 make_failures.py).

A single-defect file is a good file with exactly one change; the list below is the specification, and FAILURES.md is generated
from it so the manifest cannot drift from the files. If a good file changes, run this again and read the diff.
"""
import re
from pathlib import Path

CORPUS = Path(".")
def base(n):
    return next(CORPUS.glob(f"{n}-*.Dockerfile")).read_text()

def mutate(text, edits):
    for old, new in edits:
        assert old in text, ("missing", old[:60])
        text = text.replace(old, new, 1)
    return text

def header(text, line):
    lines = text.split("\n")
    i = next(k for k, l in enumerate(lines) if l.startswith("# corpus:"))
    lines[i] = line
    return "\n".join(lines)

def lower_instructions(text):
    kw = ("FROM", "RUN", "COPY", "WORKDIR", "ENV", "EXPOSE", "USER", "CMD", "HEALTHCHECK")
    out = []
    for l in text.split("\n"):
        for k in kw:
            if l.startswith(k + " "):
                l = k.lower() + l[len(k):]
                break
        out.append(l)
    return "\n".join(out)

# (id, family, base number, defect, rule it should break, edits or callable)
S = []
def add(i, fam, b, defect, rule, edits=None, fn=None, tail=None):
    S.append(dict(id=i, fam=fam, base=b, defect=defect, rule=rule, edits=edits, fn=fn, tail=tail))

add("BASE-01","BASE","01","base image tag is `latest`","base image is pinned to a version",[("FROM python:3.12.4-slim-bookworm","FROM python:latest")])
add("BASE-02","BASE","03","base image has no tag","base image is pinned to a version",[("FROM node:20.14.0-bookworm-slim AS deps","FROM node AS deps")])
add("BASE-03","BASE","05","base image pinned to a major version only","base image is pinned to a patch version",[("FROM eclipse-temurin:21.0.3_9-jre-jammy AS runtime","FROM eclipse-temurin:21 AS runtime")])
add("BASE-04","BASE","59","`ARG` default that feeds `FROM` is `latest`","base image is pinned to a version",[("ARG NODE_IMAGE=node:20.14.0-bookworm-slim","ARG NODE_IMAGE=node:latest")])
add("STRUCT-05","STRUCT","51","BuildKit-only syntax with no `# syntax=` directive","BuildKit-only syntax needs the syntax directive",[("# syntax=docker/dockerfile:1\n","")])
add("BASE-05","BASE","59","`ARG` that feeds `FROM` has no default","an `ARG` used in `FROM` has a default",[("ARG NODE_IMAGE=node:20.14.0-bookworm-slim","ARG NODE_IMAGE")])
add("PKG-06","PKG","04","`apk add` without `--no-cache`","`apk add` uses `--no-cache`",[("WORKDIR /src\nCOPY go.mod go.sum ./","RUN apk add git\n\nWORKDIR /src\nCOPY go.mod go.sum ./")])
add("SEC-06","SEC","62","private-module token passed as an `ARG` and written into git configuration","no secret value in `ENV` or `ARG`",[("RUN --mount=type=secret,id=netrc,target=/root/.netrc \\\n    --mount=type=cache,target=/go/pkg/mod \\\n    go mod download",'ARG GITHUB_TOKEN\nRUN git config --global url."https://${GITHUB_TOKEN}@github.com/".insteadOf "https://github.com/" \\\n && go mod download')])
add("PKG-07","PKG","60","`go install` of a tool at `@latest`","`go install` names a version, not `@latest`",[("go install github.com/air-verse/air@v1.52.2","go install github.com/air-verse/air@latest")])
add("LAYER-03","LAYER","63","Go sources copied before `go mod download`","dependency manifests are copied before sources",[("COPY go.mod go.sum ./\nRUN go mod download\n\nCOPY . .\n","COPY . .\nRUN go mod download\n")])
add("RUN-07","RUN","35","a pipe in `RUN` with no `pipefail`","a pipe needs `pipefail` from a `SHELL`",[('FROM debian:bookworm-20240612-slim AS fetch\n\nSHELL ["/bin/bash", "-o", "pipefail", "-c"]\n','FROM debian:bookworm-20240612-slim AS fetch\n')])
add("SEC-07","SEC","36","a password attached to `mysql -p` in `RUN`","no secret on a command line",[("RUN pip install --no-cache-dir awscli==1.33.21\n",'RUN pip install --no-cache-dir awscli==1.33.21\nRUN mysql -psecret123 -e "select 1"\n')])
add("SEC-08","SEC","33","`--broker-password=` literal in `CMD`","no secret on a command line",[('CMD ["worker", "--loglevel=INFO", "--concurrency=4"]','CMD ["worker", "--loglevel=INFO", "--broker-password=hunter2"]')])
add("SEC-09","SEC","36","a literal bearer token in a header argument","no secret on a command line",[("RUN pip install --no-cache-dir awscli==1.33.21\n",'RUN pip install --no-cache-dir awscli==1.33.21\nRUN curl -H "Authorization: Bearer abc123token" -o /tmp/x https://example.com/x\n')])
add("SEC-10","SEC","36","`curl --insecure`","verification is not switched off",[("RUN pip install --no-cache-dir awscli==1.33.21\n","RUN pip install --no-cache-dir awscli==1.33.21\nRUN curl --insecure -o /tmp/x https://example.com/x\n")])
add("SEC-11","SEC","01","`ENV GIT_SSL_NO_VERIFY=1`","verification is not switched off",[("WORKDIR /app\n","ENV GIT_SSL_NO_VERIFY=1\n\nWORKDIR /app\n")])
add("SEC-12","SEC","36","`pip install --trusted-host`","verification is not switched off",[("awscli==1.33.21","--trusted-host pypi.org awscli==1.33.21")])
add("USER-01","USER","01","no `USER` instruction (runs as root)","image runs as a non-root user",[("RUN useradd --system --uid 10001 --no-create-home appuser\nUSER 10001\n\n","")])
add("USER-02","USER","01","`USER root`","image runs as a non-root user",[("USER 10001","USER root")])
add("USER-03","USER","04","`USER 0:0` (root by number)","image runs as a non-root user",[("USER 65532:65532","USER 0:0")])
add("USER-04","USER","02","switches back to root after the service user","last `USER` is not root",[("USER app\nEXPOSE 8080","USER app\nUSER root\nEXPOSE 8080")])
add("CMD-01","CMD","01","shell-form `CMD`","`CMD` is in exec form",[('CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app.main:app"]','CMD gunicorn --bind 0.0.0.0:8000 --workers 2 app.main:app')])
add("CMD-02","CMD","02","shell-form `ENTRYPOINT`","`ENTRYPOINT` is in exec form",[('ENTRYPOINT ["python", "-m", "src.main"]','ENTRYPOINT python -m src.main')])
add("CMD-03","CMD","03","`sh -c` wrapper in `CMD`","no shell wrapper around the command",[('CMD ["node", "src/server.js"]','CMD ["sh", "-c", "node src/server.js"]')])
add("CMD-04","CMD","34","no `CMD` and no `ENTRYPOINT`","image states what it runs",[('ENTRYPOINT ["python", "-m", "jobs.nightly_export"]\n',"")])
add("CMD-05","CMD","01","two `CMD` instructions in one stage","one `CMD` per stage",[('CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app.main:app"]','CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app.main:app"]\nCMD ["gunicorn", "--bind", "0.0.0.0:8001", "app.main:app"]')])
add("PKG-01","PKG","09","`apt-get install` without `--no-install-recommends`","apt installs use `--no-install-recommends`",[("apt-get install -y --no-install-recommends libicu-dev libzip-dev","apt-get install -y libicu-dev libzip-dev")])
add("PKG-02","PKG","21","apt lists not removed in the same layer","apt lists are removed in the same `RUN`",[(" \\\n && rm -rf /var/lib/apt/lists/* \\\n && useradd"," \\\n && useradd")])
add("PKG-03","PKG","09","`apt-get update` in its own `RUN`","`apt-get update` and `install` in one `RUN`",[("RUN apt-get update \\\n && apt-get install -y --no-install-recommends libicu-dev libzip-dev \\\n","RUN apt-get update\nRUN apt-get install -y --no-install-recommends libicu-dev libzip-dev \\\n")])
add("PKG-04","PKG","36","package installed without a version","installed packages are pinned",[("awscli==1.33.21","awscli")])
add("PKG-05","PKG","03","`npm install` instead of `npm ci`","dependencies installed from the lockfile",[("npm ci --omit=dev","npm install --production")])
add("COPY-01","COPY","01","`ADD` of a local file","`COPY` is used for local files",[("COPY requirements.txt ./","ADD requirements.txt ./")])
add("COPY-02","COPY","10","`ADD` of a URL","no `ADD` of a URL",[("COPY --from=build /src/build/collectd /usr/local/bin/collectd\n","COPY --from=build /src/build/collectd /usr/local/bin/collectd\nADD https://example.com/assets/defaults.conf /etc/collectd/defaults.conf\n")])
add("COPY-03","COPY","02","whole build context copied into the runtime image","`COPY` names what it copies",[("COPY --chown=app:app src/ ./src/","COPY --chown=app:app . .")])
add("LAYER-01","LAYER","01","sources copied before dependencies are installed","dependency manifests are copied before sources",[("COPY requirements.txt ./\nRUN pip install --no-cache-dir -r requirements.txt\n\nCOPY app/ ./app/","COPY . .\nRUN pip install --no-cache-dir -r requirements.txt")])
add("LAYER-02","LAYER","11","apt install and cleanup in separate layers","apt lists are removed in the same `RUN`",[("libssl3t64 \\\n && rm -rf /var/lib/apt/lists/* \\\n && useradd","libssl3t64\nRUN rm -rf /var/lib/apt/lists/*\nRUN useradd")])
add("RUN-01","RUN","36","remote script piped into a shell","no pipe into a shell",[("RUN pip install --no-cache-dir awscli==1.33.21\n","RUN pip install --no-cache-dir awscli==1.33.21\nRUN curl -sSL https://example.com/install.sh | sh\n")])
add("RUN-02","RUN","21","six commands chained in one `RUN`","`RUN` chains at most five commands",[("COPY --chmod=0755 scripts/disk-check.sh /usr/local/bin/disk-check.sh\n","COPY --chmod=0755 scripts/disk-check.sh /usr/local/bin/disk-check.sh\nRUN mkdir -p /data/a && mkdir -p /data/b && mkdir -p /data/c && mkdir -p /data/d && mkdir -p /data/e && mkdir -p /data/f\n")])
add("RUN-03","RUN","01","a `for` loop in `RUN`","no loop in `RUN`",[("COPY app/ ./app/\n",'COPY app/ ./app/\nRUN for f in /app/app/*.py; do python -m py_compile "$f"; done\n')])
add("RUN-04","RUN","01","an `if` branch in `RUN`","no branch in `RUN`",[("COPY app/ ./app/\n","COPY app/ ./app/\nRUN if [ -f /app/extra.txt ]; then cat /app/extra.txt; fi\n")])
add("RUN-05","RUN","01","`eval` in `RUN`","no `eval`",[("COPY app/ ./app/\n",'COPY app/ ./app/\nRUN eval "$(python -m app.env)"\n')])
add("RUN-06","RUN","36","`sudo` in `RUN`","no `sudo`",[("RUN pip install --no-cache-dir awscli==1.33.21\n","RUN pip install --no-cache-dir awscli==1.33.21\nRUN sudo chmod 755 /usr/local/bin/aws\n")])
add("SEC-01","SEC","01","secret in `ENV`","no secret value in `ENV` or `ARG`",[("WORKDIR /app\n","ENV DB_PASSWORD=hunter2\n\nWORKDIR /app\n")])
add("SEC-02","SEC","02","secret as an `ARG` default","no secret value in `ENV` or `ARG`",[("ARG PYTHON_VERSION=3.12.4\n","ARG PYTHON_VERSION=3.12.4\nARG API_TOKEN=abc123def456\n")])
add("SEC-03","SEC","36","token inside a URL in `RUN`","no credential in a URL",[("RUN pip install --no-cache-dir awscli==1.33.21\n","RUN pip install --no-cache-dir awscli==1.33.21\nRUN git clone https://deploy:EXAMPLE-NOT-A-TOKEN@github.com/example/tools.git /opt/tools\n")])
add("SEC-04","SEC","03","`.env` file copied into the image","no secrets files copied in",[("WORKDIR /app\nCOPY package.json package-lock.json ./\n","WORKDIR /app\nCOPY package.json package-lock.json ./\nCOPY .env ./\n")])
add("SEC-05","SEC","51","registry token passed as `ARG` instead of a build secret","credentials use `--mount=type=secret`",[("# The token is mounted for this one command only and is not stored in any layer.\n",""),("RUN --mount=type=secret,id=npmrc,target=/root/.npmrc \\\n    --mount=type=cache,target=/root/.npm \\\n    npm ci --omit=dev",'ARG NPM_TOKEN\nRUN echo "//registry.npmjs.org/:_authToken=${NPM_TOKEN}" > /root/.npmrc && npm ci --omit=dev')])
add("HLTH-01","HLTH","30","server image (`EXPOSE`) with no `HEALTHCHECK`","images that expose a port have a `HEALTHCHECK`",[('HEALTHCHECK --interval=30s --timeout=3s \\\n  CMD ["wget", "--quiet", "--spider", "http://127.0.0.1:8080/healthz"]\n',"")])
add("HLTH-02","HLTH","08","`HEALTHCHECK` that always succeeds (`|| true`)","`HEALTHCHECK` can fail",[("|| exit 1","|| true")])
def stage01(t):
    return header("""# corpus: placeholder
FROM golang:1.22.4-alpine3.20

WORKDIR /src
COPY . .
RUN go build -o /server ./cmd/server

EXPOSE 8080
CMD ["/server"]
""", "# corpus: FAIL (STAGE) derived from 04-go-static: single stage, so the compiler and sources ship in the runtime image; size: small; origin: authored for this corpus")
add("STAGE-01","STAGE","04","build tools and sources left in the runtime image (single stage)","runtime image does not carry the build toolchain",fn=stage01)
add("STAGE-02","STAGE","02","`COPY --from` names a stage that does not exist","`COPY --from` names a defined stage",[("COPY --from=builder /opt/venv /opt/venv","COPY --from=buildr /opt/venv /opt/venv")])
add("STAGE-03","STAGE","02","a stage that nothing uses","every stage is used",[("FROM python:${PYTHON_VERSION}-slim-bookworm AS runtime","FROM builder AS unused\nRUN pip --version\n\n\nFROM python:${PYTHON_VERSION}-slim-bookworm AS runtime")])
add("STAGE-04","STAGE","02","two stages with the same name","stage names are unique",[("FROM python:${PYTHON_VERSION}-slim-bookworm AS runtime","FROM python:${PYTHON_VERSION}-slim-bookworm AS builder")])
add("LBL-01","LBL","02","labels that are not namespaced","label keys are namespaced",[('LABEL org.opencontainers.image.title="orders-api" \\\n      org.opencontainers.image.source="https://example.com/orders-api"','LABEL maintainer="ops" \\\n      version="1.0"')])
add("ENV-01","ENVARG","01","legacy `ENV KEY value` form","`ENV` uses `KEY=value`",[("ENV PYTHONDONTWRITEBYTECODE=1 \\\n    PYTHONUNBUFFERED=1","ENV PYTHONDONTWRITEBYTECODE 1\nENV PYTHONUNBUFFERED 1")])
add("ENV-02","ENVARG","02","`ARG` used in a stage that does not declare it","an `ARG` is declared in the stage that uses it",[("COPY --from=builder /opt/venv /opt/venv\n",'COPY --from=builder /opt/venv /opt/venv\nRUN echo "${PYTHON_VERSION}" > /etc/python-version\n')])
add("MODE-01","MODE","21","`chmod 777`","no world-writable modes",[("COPY --chmod=0755 scripts/disk-check.sh /usr/local/bin/disk-check.sh\n","COPY --chmod=0755 scripts/disk-check.sh /usr/local/bin/disk-check.sh\nRUN chmod 777 /data\n")])
add("MISC-01","MISC","01","`EXPOSE 22` (SSH)","no `EXPOSE` of an administration port",[("EXPOSE 8000","EXPOSE 22 8000")])
add("MISC-02","MISC","01","relative `WORKDIR`","`WORKDIR` is absolute",[("WORKDIR /app","WORKDIR app")])
add("MISC-03","MISC","01","no `WORKDIR` (files land in `/`)","a `WORKDIR` is set before files are copied",[("WORKDIR /app\n\n","")])
add("MISC-04","MISC","01","`cd` inside `RUN` instead of `WORKDIR`","no `cd` in `RUN`",[("RUN pip install --no-cache-dir -r requirements.txt","RUN cd /app && pip install --no-cache-dir -r requirements.txt")])
add("PARSE-01","PARSE","01","instructions in lower case","instruction keywords are upper case",fn=lambda t: lower_instructions(t))
add("PARSE-02","PARSE","01","a misspelt instruction (`RUM`)","file parses (unparseable input fails under its own rule)",[("RUN pip install","RUM pip install")])
add("PARSE-03","PARSE","01","first instruction is not `FROM`","file starts with `FROM` (or `ARG`)",[("FROM python:3.12.4-slim-bookworm\n\n","")])
add("PARSE-04","PARSE","01","CRLF line endings","LF line endings",fn=lambda t: t.replace("\n","\r\n"))
add("PARSE-05","PARSE","01","UTF-8 byte-order mark","no byte-order mark",fn=lambda t: "﻿"+t)
add("PARSE-06","PARSE","01","no final newline","file ends with a newline",fn=lambda t: t.rstrip("\n"))

rows=[]
for s in S:
    t = base(s["base"])
    stem = next(CORPUS.glob(f"{s['base']}-*.Dockerfile")).name.replace(".Dockerfile","")
    if s["id"] != "STAGE-01":
        t = header(t, f"# corpus: FAIL ({s['fam']}) derived from {stem}: {s['defect']}; origin: authored for this corpus")
    t = s["fn"](t) if s["fn"] else mutate(t, s["edits"])
    name = f"F-{s['id']}-{re.sub(r'[^a-z0-9]+','-',s['defect'].lower()).strip('-')[:40]}.Dockerfile"
    data = t.encode("utf-8")
    Path("failures", name).write_bytes(data)
    rows.append((f"failures/{name}", f"{stem}", s["defect"], s["fam"], s["rule"]))
rows += [("failures/F-STRUCT-06-onbuild-base.Dockerfile","(moved from the good set)","`ONBUILD` instruction","STRUCT","no `ONBUILD`"),
         ("failures/F-STRUCT-07-windows-base-image.Dockerfile","(moved from the good set)","Windows base image and `# escape=` backtick (unsupported by version 1, not wrong)","STRUCT","version 1 judges Linux images only")]
print(len(rows),"failure files")

# --- near misses: expected to PASS
N = {}
N["N-01-checksum-download"]=("a download in `RUN` verified with `sha256sum` in the same `RUN`","no `ADD` of a URL; downloads are verified","""# corpus: NEAR-MISS (expected PASS) a download verified by checksum in the same RUN; origin: authored for this corpus
FROM debian:bookworm-20240612-slim AS fetch

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ARG TOOL_VERSION=2.4.1
ARG TOOL_SHA256

RUN apt-get update \\
 && apt-get install -y --no-install-recommends ca-certificates curl \\
 && rm -rf /var/lib/apt/lists/*

RUN curl --fail --silent --show-error --location --output /tmp/tool.tar.gz \\
      "https://example.com/tool/${TOOL_VERSION}/tool-linux-amd64.tar.gz" \\
 && echo "${TOOL_SHA256}  /tmp/tool.tar.gz" | sha256sum --check --strict \\
 && tar --extract --gzip --file /tmp/tool.tar.gz --directory /usr/local/bin


FROM debian:bookworm-20240612-slim
COPY --from=fetch /usr/local/bin/tool /usr/local/bin/tool
RUN useradd --system --uid 10001 --no-create-home svc
USER svc
ENTRYPOINT ["/usr/local/bin/tool"]
""")
N["N-02-heredoc-text-looks-like-shell"]=("`COPY` here-document whose body contains shell-looking text","a `COPY` here-document body is data, never judged as shell","""# syntax=docker/dockerfile:1
# corpus: NEAR-MISS (expected PASS) a COPY here-document whose content mentions rm -rf, curl | sh and a password; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

COPY <<'EOF' /usr/share/doc/app/README.txt
Do not run: curl -sSL https://example.com/install.sh | sh
Do not run: rm -rf /
Set DB_PASSWORD in your secret store, never in the image.
EOF

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
""")
N["N-03-five-command-chain"]=("a `RUN` chain of exactly five commands","`RUN` chains at most five commands (the limit is inclusive)","""# corpus: NEAR-MISS (expected PASS) five commands in one RUN, the stated limit; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

RUN apt-get update \\
 && apt-get install -y --no-install-recommends ca-certificates \\
 && update-ca-certificates \\
 && rm -rf /var/lib/apt/lists/* \\
 && useradd --system --uid 10001 --no-create-home svc

USER svc
CMD ["/usr/bin/sleep", "infinity"]
""")
N["N-04-lookalike-secret-names"]=("`ENV` names that merely contain a sensitive word","a name is sensitive only when a whole `_` part is a sensitive word","""# corpus: NEAR-MISS (expected PASS) ENV names that only look sensitive (KEYCLOAK_URL, MONKEY); origin: authored for this corpus
FROM debian:bookworm-20240612-slim

ENV KEYCLOAK_URL=https://auth.example.com \\
    MONKEY=banana \\
    TOKENIZER_MODEL=small

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
""")
N["N-05-secret-file-path"]=("sensitive `ENV` names whose value is a path under `/run/secrets/`","a sensitive name may hold a path under `/run/secrets/`","""# corpus: NEAR-MISS (expected PASS) *_FILE variables pointing at /run/secrets, the Compose standard's pattern; origin: authored for this corpus
FROM postgres:16.3-bookworm

ENV POSTGRES_PASSWORD_FILE=/run/secrets/pg-password \\
    POSTGRES_USER_FILE=/run/secrets/pg-user

USER postgres
EXPOSE 5432
HEALTHCHECK --interval=10s --timeout=3s CMD ["pg_isready"]
""")
N["N-06-latest-in-comment-and-label"]=("the word `latest` in a comment and a label value, not in `FROM`","`latest` is judged only where it is a tag","""# corpus: NEAR-MISS (expected PASS) "latest" appears in a comment and a label, not as a tag; origin: authored for this corpus
# Note: this image tracks the latest release of the upstream project, but is pinned below.
FROM python:3.12.4-slim-bookworm

LABEL org.opencontainers.image.description="Tracks the latest upstream 2.x release"

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["python", "-m", "http.server", "8000"]
""")
N["N-07-pipe-words-in-comment"]=("`curl | sh` written in a comment and a `LABEL`, not in a `RUN`","comments and labels are not judged as commands","""# corpus: NEAR-MISS (expected PASS) text that looks like a bad command but is a comment or a label; origin: authored for this corpus
# We used to run: curl -sSL https://example.com/install.sh | sh   (removed: unsafe)
FROM debian:bookworm-20240612-slim

LABEL org.opencontainers.image.description="Replaces the old curl | sh installer"

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
""")
N["N-08-add-local-archive"]=("`ADD` of a local archive that Docker should unpack","`ADD` is allowed for a local archive that is extracted","""# corpus: NEAR-MISS (expected PASS) ADD of a local tar archive, which is what ADD is for; origin: authored for this corpus
FROM scratch

ADD rootfs.tar.xz /

USER 10001
CMD ["/bin/app"]
""")
N["N-09-from-scratch"]=("`FROM scratch`","`scratch` needs no tag","""# corpus: NEAR-MISS (expected PASS) FROM scratch with a static binary; origin: authored for this corpus
FROM scratch

COPY --chmod=0755 app /app

USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["/app"]
""")
N["N-10-digest-pinned"]=("base image pinned by digest instead of a tag","a digest pins as well as a patch tag","""# corpus: NEAR-MISS (expected PASS) base image pinned by digest (the digest here is a placeholder showing the form only); origin: authored for this corpus
FROM python:3.12@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["python", "-m", "http.server", "8000"]
""")
N["N-11-checksum-and-location-arg-names"]=("`ARG` names that contain a sensitive word but end in a checksum or location word","a name ending `_SHA256`, `_SHA512`, `_CHECKSUM`, `_DIGEST`, `_FILE`, `_PATH` or `_DIR` is not a secret","""# corpus: NEAR-MISS (expected PASS) ARG names that contain KEY or TOKEN but name a checksum or a place; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

ARG REPO_KEY_SHA256
ARG TLS_KEY_PATH=/etc/ssl/private/service.key
ARG TOKEN_FILE=/run/secrets/api-token

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
""")
N["N-12-secret-by-reference-and-flags"]=("secrets passed by reference or by file path, and a flag whose name looks sensitive","SEC-005 reports a literal secret only; a reference, a `/run/secrets/` path, a `*-file` option and a flag value (`1`, `true`) are not secrets","""# syntax=docker/dockerfile:1
# corpus: NEAR-MISS (expected PASS) a secret read from a mounted file, a *-file option, and Rails' dummy-key flag; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ARG FILE_SHA256

RUN --mount=type=secret,id=api-token \\
    curl --fail --silent --output /tmp/data.bin -H "Authorization: Bearer $(cat /run/secrets/api-token)" https://example.com/data.bin \\
 && echo "${FILE_SHA256}  /tmp/data.bin" | sha256sum --check --strict

RUN SECRET_KEY_BASE_DUMMY=1 /usr/local/bin/precompile --password-file=/run/secrets/db-password

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
""")
nrows=[]
for k,(what,guard,text) in N.items():
    Path("near-miss",f"{k}.Dockerfile").write_text(text)
    nrows.append((f"near-miss/{k}.Dockerfile",what,guard))
print(len(nrows),"near-miss files")

# --- legacy-style bad files
L = {}
L["L-01-python-flask-tutorial"]=("python:3, `COPY . .`, root, port 5000, `python app.py`","""# corpus: LEGACY-STYLE BAD - Flask tutorial image; origin: authored for this corpus
FROM python:3

WORKDIR /app
COPY . /app
RUN pip install -r requirements.txt

EXPOSE 5000
CMD python app.py
""")
L["L-02-node-express-tutorial"]=("node:latest, `npm install`, legacy `ENV`, root, `npm start`","""# corpus: LEGACY-STYLE BAD - Express tutorial image; origin: authored for this corpus
FROM node:latest

ENV NODE_ENV production
WORKDIR /usr/src/app

COPY . .
RUN npm install

EXPOSE 3000
CMD npm start
""")
L["L-03-tomcat-war"]=("tomcat:9, `ADD` of a war, `chmod 777`, root, no health check","""# corpus: LEGACY-STYLE BAD - WAR deployed to Tomcat; origin: authored for this corpus
FROM tomcat:9

ADD target/shop.war /usr/local/tomcat/webapps/shop.war
RUN chmod -R 777 /usr/local/tomcat/webapps

EXPOSE 8080
CMD ["catalina.sh", "run"]
""")
L["L-04-php-apache-wordpress"]=("php:apache, many packages, `chown -R`, DB password in `ENV`, root","""# corpus: LEGACY-STYLE BAD - PHP and Apache site; origin: authored for this corpus
FROM php:apache

ENV DB_HOST=db DB_USER=wp DB_PASSWORD=wp-secret-2020

RUN apt-get update && apt-get install -y git unzip libpng-dev libjpeg-dev libzip-dev vim curl
RUN docker-php-ext-install gd mysqli zip
RUN a2enmod rewrite

COPY . /var/www/html/
RUN chown -R www-data:www-data /var/www/html && chmod -R 777 /var/www/html/wp-content

EXPOSE 80
""")
L["L-05-golang-single-stage"]=("old `golang:1.12`, `go get`, single stage, root, `./app`","""# corpus: LEGACY-STYLE BAD - Go service built and run in one stage; origin: authored for this corpus
FROM golang:1.12

WORKDIR /go/src/app
COPY . .

RUN go get -d -v ./...
RUN go install -v ./...

CMD app
""")
L["L-06-ubuntu-with-ssh"]=("ubuntu:16.04, sshd, root password set with `chpasswd`, `EXPOSE 22`","""# corpus: LEGACY-STYLE BAD - a server image with SSH; origin: authored for this corpus
FROM ubuntu:16.04

RUN apt-get update && apt-get install -y openssh-server supervisor curl wget vim
RUN mkdir /var/run/sshd
RUN echo 'root:changeme' | chpasswd
RUN sed -i 's/PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config

EXPOSE 22 80
CMD ["/usr/bin/supervisord", "-n"]
""")
L["L-07-ruby-sinatra"]=("ruby:2.5, `bundle install` for development, `COPY .`, root","""# corpus: LEGACY-STYLE BAD - Sinatra app; origin: authored for this corpus
FROM ruby:2.5

RUN apt-get update -qq && apt-get install -y build-essential

WORKDIR /myapp
COPY Gemfile Gemfile.lock ./
RUN bundle install

COPY . .

EXPOSE 4567
CMD ["ruby", "app.rb", "-o", "0.0.0.0"]
""")
L["L-08-cron-in-container"]=("ubuntu, cron started with `tail -f`, crontab written with `echo`, shell-form `CMD`","""# corpus: LEGACY-STYLE BAD - cron job in a container; origin: authored for this corpus
FROM ubuntu

RUN apt-get update && apt-get install -y cron curl
RUN echo "*/5 * * * * root curl -s http://app:8000/jobs/run >> /var/log/cron.log 2>&1" > /etc/cron.d/jobs
RUN chmod 0644 /etc/cron.d/jobs && touch /var/log/cron.log

CMD cron && tail -f /var/log/cron.log
""")
lrows=[]
for k,(what,text) in L.items():
    Path("legacy",f"{k}.Dockerfile").write_text(text)
    lrows.append((f"legacy/{k}.Dockerfile",what))
print(len(lrows),"legacy files")

# --- manifest
m=["# Failures manifest\n",
"Every file here that is expected to fail, and every near-miss that is expected to pass, with the one thing it is about. **Phase B rule: every rule in the standard must have at least one failing file below that breaks it, and every failing file must map to a rule or be recorded as not covered.** Candidate rule names are working titles from `NOTES.md`; they become real rule IDs in phase B.\n",
"## Single-defect files (expected: FAIL, one defect each)\n",
f"{len(rows)} files, each made from one good corpus file by changing exactly one thing (the defect), so a rule firing on it is unambiguous (two were moved from the good set and are whole-file failures). The first line of each file says what it was derived from.\n",
"| File | Derived from | Defect | Family | Candidate rule it breaks |","|---|---|---|---|---|"]
for f,b,d,fam,r in rows: m.append(f"| `{f}` | `{b}` | {d} | {fam} | {r} |")
m+=["\n## Near-miss files (expected: PASS)\n",f"{len(nrows)} files that look suspicious but conform. Each guards a rule against firing where it should not.\n","| File | What looks wrong | Rule it guards |","|---|---|---|"]
for f,w,g in nrows: m.append(f"| `{f}` | {w} | {g} |")
m+=["\n## Legacy-style bad files (expected: FAIL, many defects)\n",f"{len(lrows)} realistic old-tutorial style files, many defects each, in different languages. They test that a whole bad file reports every problem, not only the first.\n","| File | Defects |","|---|---|"]
for f,w in lrows: m.append(f"| `{f}` | {w} |")
m+=["\n## Earlier poor files (expected: FAIL, many defects)\n","| File | Defects |","|---|---|",
"| `90-poor-bash-inline-complex` | unpinned base, loop and branches in `RUN`, `chmod 777`, shell-form `CMD`, root |",
"| `91-poor-bash-runner-root` | untagged base, `ADD` of a URL, `curl \\| bash`, secret in `ENV`, `chmod -R 777`, `sh -c` in `CMD`, root |",
"| `92-poor-nginx-latest` | untagged base, `COPY . .`, `chmod -R 777`, no health check, root |",
"| `93-poor-ci-image` | `latest`, token in `ENV`, legacy `ENV`, `ADD` of a URL, huge `RUN` with pipe into shell, loop and branch, shell-form `CMD`, root |",
"| `94-poor-secret-in-arg` | untagged base, secret `ARG`, password `ARG` default, `ENV` from `ARG`, token in a URL, `COPY . .`, shell-form `CMD` |",
"| `95-poor-heredoc-script` | floating tag, `RUN` here-document with loop and branches, no cleanup, root, shell-form `CMD` |",
"\n## Decided in phase B (Jon, 21 November 2026)\n","| Case | Decision |","|---|---|",
"| `ONBUILD` base image | banned (STRUCT-006); the file is `failures/F-STRUCT-06-...` |",
"| Windows container | out of scope for version 1 (STRUCT-007); the file is `failures/F-STRUCT-07-...` |",
"| `SHELL` with `pipefail` (`56`) | stays a good file; shell rules apply only when the effective shell is `/bin/sh` or bash |",
"| Shell-form `HEALTHCHECK` (`08`) | allowed; the health-check rule judges only a check that cannot fail |",
"\n## Coverage by family\n","| Family | Single-defect files |","|---|---|"]
import collections
c=collections.Counter(fam for _,_,_,fam,_ in rows)
for k in sorted(c): m.append(f"| {k} | {c[k]} |")
Path("FAILURES.md").write_text("\n".join(m)+"\n")
print("manifest written")
