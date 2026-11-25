---
name: dockerfile-standard
description: Write a Dockerfile that conforms to the house Dockerfile standard (52 rules, checked by a deterministic checker). Use whenever you create, edit or review a Dockerfile (Dockerfile, *.Dockerfile, Dockerfile.*), before writing it, and when asked what the Dockerfile standard requires.
---

# Writing a Dockerfile to the standard

The standard is in `references/standard.md`. Read the section you need, not all of it. The examples in `references/examples/` conform: a small file, a medium two-stage file, a large three-stage file and a container that runs a Bash script. Copy their shape. Version 1 judges Linux images only.

## Before you write

1. Start with `FROM` (or an `ARG` that feeds it), upper-case keywords, UTF-8 with LF line endings and a final newline. If the file uses BuildKit-only syntax (`RUN --mount`, a here-document, `COPY --link`, `ADD --checksum`), line 1 is `# syntax=docker/dockerfile:1`.
2. Pin every base image to a version of at least major.minor (`python:3.12.4-slim-bookworm`) or to a digest. Never `latest`, never no tag. An `ARG` that feeds `FROM` has a default.
3. Run as a non-root user: create it, then `USER` (a number is safest) in the final stage.
4. Write `CMD` and `ENTRYPOINT` in exec form (`["program", "arg"]`), never `sh -c`.
5. Use `COPY`, never `ADD` except to unpack a local archive. Copy the dependency manifest, install, then copy the sources. Do not `COPY . .` into the final stage.

## Secrets: the one pattern (SEC-001 to SEC-006)

A password, key or token is never in the file, in an `ENV`, in an `ARG`, in a URL or on a command line. At build time it is a build secret mounted for one command; at run time it is a file whose path a `*_FILE` variable holds:

```dockerfile
# syntax=docker/dockerfile:1
FROM node:20.14.0-bookworm-slim
WORKDIR /app
COPY package.json package-lock.json ./
# the token is mounted for this one command and is not stored in any layer
RUN --mount=type=secret,id=npmrc,target=/root/.npmrc \
    npm ci --omit=dev
COPY src/ ./src/
# a variable that holds a path, not the secret
ENV DB_PASSWORD_FILE=/run/secrets/db-password
USER node
CMD ["node", "src/main.js"]
```

- A name is sensitive when a whole `_` part is PASSWORD, PASSWD, SECRET, TOKEN, KEY, CREDENTIAL, CREDENTIALS or PRIVATE. A name ending in FILE, PATH, DIR, SHA256, SHA512, CHECKSUM or DIGEST is not.
- An `ARG` with a sensitive name is always reported, even with no value. An `ENV` with one is reported unless its value is a path under `/run/secrets/`.
- Do not write `https://user:password@host`, `--password=x`, `TOKEN=x`, `Authorization: Bearer x` or `mysql -px` in a `RUN`, `CMD`, `ENTRYPOINT` or `HEALTHCHECK`. Pass the path of a secret file instead.
- Never switch verification off: no `curl -k`, `--insecure`, `--no-check-certificate`, `--trusted-host`, `sslVerify=false`, `--allow-unauthenticated`, `StrictHostKeyChecking=no`, `GIT_SSL_NO_VERIFY`.
- Do not copy `.env`, `*.pem`, `*.key`, `id_rsa*`, `.npmrc` or `.netrc` into the image.

## Simple shell, and what to do when it is not

A `RUN` may chain at most five commands (`&&`, `;`, `|`), with no `if`, `for`, `while`, `until`, `case`, function, here-document, `eval`, `sudo` or `cd`, and no pipe into a shell. A pipe needs `SHELL ["/bin/bash", "-o", "pipefail", "-c"]` before it. A download is verified in the same `RUN` (`sha256sum --check`). Anything more is a script held outside the Dockerfile: write it, check it with the Bash checker, copy it in and run it.

```dockerfile
FROM debian:bookworm-20240612-slim
RUN groupadd --system --gid 10001 jobs \
 && useradd --system --uid 10001 --gid jobs --no-create-home jobs
COPY --chmod=0755 scripts/setup.sh /opt/jobs/setup.sh
RUN /opt/jobs/setup.sh
USER jobs
ENTRYPOINT ["/opt/jobs/setup.sh"]
```

The Dockerfile judges only the call to the script (an absolute path, no `sh -c`), never the script's contents. This checker does not run the Bash checker: run each on its own file.

## The rules by family

- Structure (STRUCT): parses; UTF-8, LF, final newline; starts with `FROM` or `ARG`; upper-case keywords; the syntax directive when BuildKit syntax is used; no `ONBUILD`; not a Windows image.
- Base images (BASE), stages (STAGE): tagged or digest-pinned, not `latest`, a version of at least major.minor; an `ARG` in `FROM` has a default; unique stage names; `COPY --from` names an earlier stage, a number or an image.
- Users and commands (USER, CMD): a `USER` in the final stage that is not root; exec form; no `sh -c` wrapper; one `CMD` and one `ENTRYPOINT` per stage.
- Packages (PKG): `apt-get install --no-install-recommends`, with `update` and the list removal in the same `RUN`; `pip install` pinned with `==`; `npm ci` for a project install (an install that names a package is not judged); `apk add --no-cache`; `go install pkg@version`, never `go get`.
- Copying and layers (COPY, LAYER): `COPY` over `ADD`; no `ADD` of a URL; manifest and install before the sources.
- Shell in `RUN` (RUN): the limits above; no pipe into a shell; no `eval`, `sudo`, `cd`; verify downloads; `pipefail` for a pipe.
- Health checks, labels, environment, modes, working directory, ports (HLTH, LABEL, ENV, MODE, MISC): a `HEALTHCHECK` that can fail; reverse-DNS label keys of three or more parts; `ENV KEY=value`; a global `ARG` declared again in a stage that uses it; nothing world-writable; an absolute `WORKDIR` before a relative `COPY`; no `EXPOSE` of 22, 23 or 3389.

Do not invent other rules. If you are unsure of one, read its text in `references/standard.md` under its family.
