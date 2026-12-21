# Dockerfile standard

<!-- toc -->

- [What every Dockerfile must do](#what-every-dockerfile-must-do)
- [Definitions](#definitions)
  - [Final stage](#final-stage)
  - [Simple shell](#simple-shell)
  - [Sensitive name](#sensitive-name)
  - [Pinned base image](#pinned-base-image)
- [1. What good looks like](#1-what-good-looks-like)
  - [1.1 Small: one stage](#11-small-one-stage)
  - [1.2 Medium: a build stage and a runtime stage](#12-medium-a-build-stage-and-a-runtime-stage)
  - [1.3 Large: three stages, labels, a user and a health check](#13-large-three-stages-labels-a-user-and-a-health-check)
  - [1.4 A container that runs a Bash script](#14-a-container-that-runs-a-bash-script)
  - [1.5 What bad looks like](#15-what-bad-looks-like)
- [2. Structure (STRUCT rules)](#2-structure-struct-rules)
- [3. Base images (BASE rules)](#3-base-images-base-rules)
- [4. Stages (STAGE rules)](#4-stages-stage-rules)
- [5. Users (USER rules)](#5-users-user-rules)
- [6. Commands (CMD rules)](#6-commands-cmd-rules)
- [7. Packages (PKG rules)](#7-packages-pkg-rules)
- [8. Copying files (COPY rules)](#8-copying-files-copy-rules)
- [9. Layer order (LAYER rules)](#9-layer-order-layer-rules)
- [10. Shell in RUN (RUN rules)](#10-shell-in-run-run-rules)
- [11. Secrets (SEC rules) — PRIORITY](#11-secrets-sec-rules--priority)
- [12. Health checks (HLTH rules)](#12-health-checks-hlth-rules)
- [13. Labels (LABEL rules)](#13-labels-label-rules)
- [14. Environment and arguments (ENV rules)](#14-environment-and-arguments-env-rules)
- [15. File modes (MODE rules)](#15-file-modes-mode-rules)
- [16. Working directory and ports (MISC rules)](#16-working-directory-and-ports-misc-rules)
- [Principles](#principles)
- [Version history](#version-history)

<!-- tocstop -->

Status: **version 1**. Jon Belinfante approved the rules on 21 November 2026. There are 52 rules in 15 families: the first 49 and three more. RUN-009, SEC-005 and SEC-006 were added the same day, after the security review. The checker `dockerfilecheck` implements them. Owner and approver: Jon Belinfante. What changed in each version, and why, is in the [version history](#version-history).

Principles are defined in [docs/deterministic-standards-constitution.md](../../docs/deterministic-standards-constitution.md): P1 Fail predictably, P2 Explicit over implicit, P3 Readable by the next person, P4 Consistent across the codebase, P5 Simple over clever, P6 Local and self-contained, P7 Separate configuration from code, P8 Observable.

Target platforms: Linux images. Windows images are not judged in version 1 (STRUCT-007); a Windows profile is planned. Baseline: the Dockerfile reference with BuildKit syntax (`# syntax=docker/dockerfile:1`).

## What every Dockerfile must do

If you read nothing else, read this. Each line is a requirement and the rules that check it.

| A Dockerfile must | Rules |
| --- | --- |
| Parse, be Unicode Transformation Format 8-bit (UTF-8) with line feed (LF) line endings and a final newline, start with `FROM` (or `ARG`), and use upper-case instruction keywords | STRUCT-001 to STRUCT-004 |
| State `# syntax=docker/dockerfile:1` on line 1 when it uses BuildKit-only syntax | STRUCT-005 |
| Not use `ONBUILD`, and not be a Windows image (version 1 judges Linux images only) | STRUCT-006, STRUCT-007 |
| Pin every base image to a version of at least major.minor, or to a digest. Never use `latest` or an untagged image. Give an `ARG` that feeds `FROM` a default. | BASE-001 to BASE-004 |
| Name each stage once, and copy only from stages or images that exist | STAGE-001, STAGE-002 |
| Set a non-root `USER` in the final stage | USER-001, USER-002 |
| Use exec form for `CMD` and `ENTRYPOINT`, with no `sh -c` wrapper, once each per stage | CMD-001 to CMD-003 |
| Install packages carefully: no recommends, clean up and update in the same layer, pinned versions, installs from the lockfile | PKG-001 to PKG-007 |
| Use `COPY` rather than `ADD`, never `ADD` a uniform resource locator (URL), and never copy the whole build context into the final image | COPY-001 to COPY-003 |
| Copy dependency manifests and install before copying sources | LAYER-001 |
| Keep `RUN` simple. It has at most five commands, and none of: branches, loops, here-documents, `eval`, `sudo` or `cd`. Never pipe into a shell. Use a pipe only under `pipefail`. Verify what is downloaded. Anything more complex is a script held outside the Dockerfile and checked by the Bash checker. | RUN-001 to RUN-009 |
| Keep secrets out of the image: none in `ENV` or `ARG`, none in a URL or on a command line, no secrets files copied in, no password set; and never switch off certificate, signature or host-key verification | SEC-001 to SEC-006 |
| Not define a `HEALTHCHECK` that always passes | HLTH-001 |
| Namespace label keys, write `ENV KEY=value`, and declare an `ARG` in the stage that uses it | LABEL-001, ENV-001, ENV-002 |
| Not make anything world-writable, use an absolute `WORKDIR`, set `WORKDIR` before relative paths, and not expose an administration port | MODE-001, MISC-001 to MISC-003 |

**The rule tables are generated.** Each table between the `rules:begin` and `rules:end` markers is written from `dockerfilecheck/data/rules.json`, the same data the checker is built from. To change a rule, edit that file and run `make py-docs` (from `docker/`); a test fails if a table is edited by hand. Every family is built, so every table is generated.

**Every rule runs on every file.** The caller cannot choose, skip or add rules, and a failure in one rule never stops another from being checked. A file passes only if no rule has a finding.

**Applicability.** A rule applies only where the file has something for it to check. A rule about `apt-get` has nothing to check in a file that never runs it. Such a rule is *not applicable*. It produces no finding and cannot fail the file. The result lists it under `rulesNotApplicable`, so nothing is skipped silently. This is not a waiver. Nothing a file says can switch a rule off (F5).

**No dependence on the registry or the build.** Every rule is decided from the one file alone. No image is pulled, built or run, no registry is read, and no other file is opened. Nothing is assumed about what a base image contains. The checker does not do what `docker buildx build --check` does, because it has no Docker. Where a rule overlaps a Docker build check, the rule's "Why" column names the check. Those names are from memory. They must be verified against the current Docker documentation before they are relied on. After the checker is built, `docker buildx build --check` is run over the sample corpus as a cross-check, not a dependency.

## Definitions

### Final stage

The last stage of the file: the instructions after the last `FROM`. It is the image that is shipped. Rules about what the image runs as, how it starts and what it copies in apply to the final stage; rules about packages, downloads and `RUN` apply to every stage. A file with one `FROM` has one stage, and it is the final stage.

### Simple shell

The checker judges the shell in a `RUN` only when the effective shell is `/bin/sh` or bash (no `SHELL` instruction, or one naming them). A `RUN` is *simple* when it has at most **five commands** joined by `&&`, `;` or `|`, and contains no `if`, `for`, `while`, `until`, `case`, function, here-document, `eval`, `sudo` or `cd`. A pipe into `sha256sum`, `gpg` or `tar` is allowed only after a `SHELL` instruction that sets `pipefail` (RUN-009). A pipe into a shell (`sh`, `bash`, `zsh`, `dash`) is never allowed.

Anything that is not simple does not belong in the Dockerfile. It is written as a script, copied in with `COPY`, and run (`RUN /opt/jobs/setup.sh`, or as the `ENTRYPOINT`). The script is a separate file, checked by the Bash checker against the Bash standard. The Dockerfile checker judges only the call (an absolute path, no `sh -c` wrapper), never the script's contents. The two checkers do not call each other: the caller runs each on its own file.

### Sensitive name

A name (of an `ENV` or `ARG`) is sensitive when one of its `_`-separated parts is PASSWORD, PASSWD, SECRET, TOKEN, KEY, CREDENTIAL, CREDENTIALS or PRIVATE, in any letter case (`DB_PASSWORD`, `API_KEY`, `SSH_PRIVATE_KEY`). `KEYCLOAK_URL` and `MONKEY` are not. A name whose last part is FILE, PATH, DIR, SHA256, SHA512, CHECKSUM or DIGEST says where something is or what it hashes, and is not sensitive (`REPO_KEY_SHA256`, `TLS_KEY_PATH`). The name only tells the checker how to decide; the verdict judges how the value is held.

### Pinned base image

A `FROM` reference is pinned when its tag contains a version of at least major.minor (`3.12.4-slim-bookworm`, `24.04`, `bookworm-20240612-slim`) or when it ends in a digest (`@sha256:...`). `latest`, no tag, a major-only tag (`node:20`) and a channel tag with no version (`nonroot`, `stable`) are not pinned.

## 1. What good looks like

Every example in this section passes every rule. They are the first candidates for the comfort corpus (`docker/testdata/comfort/`) and come from the sample corpus (`docker/corpus/`). Settings that vary between environments are build arguments or run-time variables, never baked in; passwords and keys are never in the file, in an `ENV` or in an `ARG`.

### 1.1 Small: one stage

```dockerfile
FROM python:3.12.4-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

RUN useradd --system --uid 10001 --no-create-home appuser
USER 10001

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app.main:app"]
```

### 1.2 Medium: a build stage and a runtime stage

```dockerfile
ARG PYTHON_VERSION=3.12.4

FROM python:${PYTHON_VERSION}-slim-bookworm AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:${PATH}"

WORKDIR /build
COPY requirements.txt ./
RUN pip install -r requirements.txt


FROM python:${PYTHON_VERSION}-slim-bookworm AS runtime

LABEL org.opencontainers.image.title="orders-api" \
      org.opencontainers.image.source="https://example.com/orders-api"

ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1

RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home app

COPY --from=builder /opt/venv /opt/venv
WORKDIR /srv/orders
COPY --chown=app:app src/ ./src/

USER app
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-m", "src.healthcheck"]
ENTRYPOINT ["python", "-m", "src.main"]
CMD ["--port", "8080"]
```

### 1.3 Large: three stages, labels, a user and a health check

```dockerfile
FROM sbtscala/scala-sbt:eclipse-temurin-21.0.12_8_1.13.0_3.3.8 AS deps

WORKDIR /build
COPY build.sbt ./
COPY project/build.properties project/plugins.sbt project/
RUN sbt -batch update


FROM deps AS build

COPY . .
RUN sbt -batch clean stage


FROM eclipse-temurin:21.0.3_9-jre-jammy AS runtime

LABEL org.opencontainers.image.title="events-pipeline" \
      org.opencontainers.image.source="https://example.com/events-pipeline" \
      org.opencontainers.image.licenses="Apache-2.0"

ENV JAVA_OPTS="-Xms256m -Xmx512m -XX:+ExitOnOutOfMemoryError" \
    APP_HOME=/opt/events

RUN groupadd --system --gid 10001 events \
 && useradd --system --uid 10001 --gid events --home-dir "${APP_HOME}" --no-create-home events

WORKDIR ${APP_HOME}
COPY --from=build --chown=events:events /build/target/universal/stage/ ./

USER events
EXPOSE 8081
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s \
  CMD ["bash", "-c", "exec 3<>/dev/tcp/127.0.0.1/8081"]
ENTRYPOINT ["/opt/events/bin/events-pipeline"]
```

### 1.4 A container that runs a Bash script

The script is held outside the Dockerfile (`scripts/rotate-logs.sh` and the library it imports) and is checked by the Bash checker; the Dockerfile only copies and runs it.

```dockerfile
FROM debian:bookworm-20240612-slim

ARG UID=10001
ARG GID=10001

RUN apt-get update \
 && apt-get install -y --no-install-recommends gawk \
 && rm -rf /var/lib/apt/lists/*

RUN groupadd --system --gid "${GID}" jobs \
 && useradd --system --uid "${UID}" --gid jobs --no-create-home jobs \
 && install -d -o jobs -g jobs -m 0750 /var/log/app /var/lib/jobs

# The script imports runtime.sh from its own folder, so both go in the same place.
COPY --chmod=0755 scripts/rotate-logs.sh /opt/jobs/rotate-logs.sh
COPY --chmod=0644 scripts/runtime.sh /opt/jobs/runtime.sh

ENV RUN_LOG_DIR=/var/lib/jobs \
    LOG_DIR=/var/log/app

USER jobs
VOLUME ["/var/log/app"]
ENTRYPOINT ["/opt/jobs/rotate-logs.sh"]
CMD ["--keep-days", "14"]
```

### 1.5 What bad looks like

This file breaks a rule on most lines. The comments above each line name the rule it fails (they are for this document; the checker reports findings itself). A comment inside the file cannot be placed after an instruction, because everything after the instruction is part of it.

```dockerfile
# BASE-001: no tag, so this is "latest"
FROM python
# ENV-001: the old "ENV KEY value" form
ENV APP_ENV production
# ENV-001 and SEC-001: legacy form, and a secret in ENV
ENV DB_PASSWORD hunter2
# COPY-002: ADD of a URL
ADD https://example.com/app.tar.gz /opt/app.tar.gz
# RUN-004: a pipe into a shell; RUN-008: nothing verifies the download
RUN curl -sL https://example.com/install.sh | sh
# PKG-001: no --no-install-recommends; PKG-002: the apt lists are not removed
RUN apt-get update && apt-get install -y git vim
# MODE-001: world-writable
RUN chmod -R 777 /opt
# RUN-002: a loop does not belong in a RUN; move it to a script
RUN for f in /opt/*; do echo "$f"; done
# COPY-003: the whole build context in the final stage
COPY . /app
# MISC-001: a relative WORKDIR
WORKDIR app
# MISC-003: an SSH port
EXPOSE 22
# CMD-001: shell form
CMD python app.py
# USER-001: there is no USER anywhere, so the container runs as root
```

## 2. Structure (STRUCT rules)

Ensure the file can be read, says what it needs to say first, and is a kind of Dockerfile this version judges.

<!-- rules:begin STRUCT -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| STRUCT-001 | The file parses as a Dockerfile: every line is a known instruction, a comment, a blank line or a continuation. An unknown instruction or a broken continuation fails under this rule. | A file the parser cannot read cannot be judged, and Docker would reject it too. | Correct the instruction or the continuation at the reported line. | P1 |
| STRUCT-002 | The file is UTF-8 with no byte-order mark, uses LF line endings and ends with a newline. | CRLF and a byte-order mark break parsing on some builders and make byte-identical output impossible. | Save the file as UTF-8 without a byte-order mark, with LF endings and a final newline. | P1, P4 |
| STRUCT-003 | The first instruction is `FROM` or `ARG`; only parser directives, comments and blank lines may come before it. | Anything else first is invalid and hides which base the build starts from. | Start the file with `FROM` (after any `ARG` that feeds it). | P1, P2 |
| STRUCT-004 | Instruction keywords are upper case. | Lower case is valid but inconsistent; one form is easier to read. (Docker build check: `ConsistentInstructionCasing`.) | Write `FROM`, `RUN`, `COPY` and so on in capitals. | P3, P4 |
| STRUCT-005 | A file that uses BuildKit-only syntax (`RUN --mount`, a `RUN` or `COPY` here-document, `COPY --link`, `ADD --checksum`) has `# syntax=docker/dockerfile:1` as its first line. | Without the directive the syntax available depends on the builder's default, so the same file can build on one machine and fail on another. | Add `# syntax=docker/dockerfile:1` as line 1. | P1, P2 |
| STRUCT-006 | No `ONBUILD` instruction. | `ONBUILD` runs instructions in a later, child build, so the file does not show what will happen. | Put the steps in the child Dockerfile. | P2, P5 |
| STRUCT-007 | The base image is not a Windows image (a `FROM` reference starting `mcr.microsoft.com/windows`, or the `# escape=` directive set to a backtick). Version 1 has no Windows rules; a Windows file fails here as **unsupported by this version**, not as wrong. | Windows images use a different shell, paths and user model, so the Linux rules would give wrong answers. A Windows profile is planned. | Check the file with the Windows profile when it exists, or with another tool. | P1 |
<!-- rules:end STRUCT -->

## 3. Base images (BASE rules)

Ensure every build starts from an image that is the same today and next month.

<!-- rules:begin BASE -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| BASE-001 | Every `FROM` names a tag or a digest. Exempt: `scratch` and a reference to an earlier stage. | An untagged image means `latest`, which changes without notice. | Add a version tag, for example `python:3.12.4-slim-bookworm`. | P1, P2 |
| BASE-002 | The tag is not `latest`, including when the reference comes from an `ARG` default used in `FROM`. | `latest` is whatever was published last; the same file builds different images on different days. | Name a version. | P1, P2 |
| BASE-003 | The tag contains a version of at least major.minor (`1.27.0-alpine`, `24.04`, `bookworm-20240612-slim`), or the reference is a digest (`@sha256:...`). A channel tag with no version (`nonroot`, `stable`, `slim`) or a major-only tag fails. | A major-only or channel tag moves to a newer release under you. | Use a full version tag, or pin the digest. | P1, P2 |
| BASE-004 | An `ARG` that feeds `FROM` has a default value. | The file is judged as written; with no default the base image is unknown. | Give the `ARG` a pinned default. | P2 |
<!-- rules:end BASE -->

## 4. Stages (STAGE rules)

Ensure multi-stage builds name their stages once and copy from what exists.

<!-- rules:begin STAGE -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| STAGE-001 | Stage names are unique. (Docker build check: `DuplicateStageName`.) | A repeated name makes `COPY --from` ambiguous. | Rename one stage. | P1, P3 |
| STAGE-002 | `COPY --from=NAME` names a stage defined earlier in the file, a stage number, or an image reference (one containing a `/` or a `:`). | A misspelt stage name is read as an image to pull, which fails or pulls the wrong thing. | Correct the stage name. | P1 |
<!-- rules:end STAGE -->

## 5. Users (USER rules)

Ensure the container does not run as root.

<!-- rules:begin USER -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| USER-001 | The final stage contains a `USER` instruction. | With no `USER` the process runs as root, and nothing in the file says so. A base image may already run as another user, but the file cannot know, so it says it. | Create a user and set `USER` (a number is safest). | P1, P2 |
| USER-002 | The last `USER` of the final stage is not `root`, `0`, or `0:...`. | A root process in the container is root on any escape. | Set a non-root user last. | P1, P7 |
<!-- rules:end USER -->

## 6. Commands (CMD rules)

Ensure the container starts its process directly and can be stopped.

<!-- rules:begin CMD -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| CMD-001 | `CMD` and `ENTRYPOINT` use exec form (a JSON array). (Docker build check: `JSONArgsRecommended`.) | Shell form wraps the command in `/bin/sh -c`, which does not pass signals, so the container is killed rather than stopped. | Write `CMD ["program", "arg"]`. | P1 |
| CMD-002 | The exec form does not start with `sh -c` or `bash -c`. | The wrapper has the same signal problem as shell form. | Name the program directly, or move the logic into a script and run that. | P1, P5 |
| CMD-003 | A stage has at most one `CMD` and at most one `ENTRYPOINT`. (Docker build check: `MultipleInstructionsDisallowed`.) | Only the last counts; the others are dead lines that mislead. | Keep one. | P3 |
<!-- rules:end CMD -->

## 7. Packages (PKG rules)

Ensure packages are installed in a way that is small, repeatable and cached correctly.

<!-- rules:begin PKG -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| PKG-001 | `apt-get install` uses `--no-install-recommends`. | Recommended packages bloat the image and widen the attack surface. | Add the flag and list what you need. | P5 |
| PKG-002 | A `RUN` that runs `apt-get install` also removes `/var/lib/apt/lists/*` in the same `RUN`. | A later `RUN` cannot shrink an earlier layer. | Chain `&& rm -rf /var/lib/apt/lists/*` onto the install. | P5 |
| PKG-003 | `apt-get update` is in the same `RUN` as the `apt-get install` that follows it. | A cached `update` layer goes stale and the install then fails or installs old packages. | Chain `update` and `install` in one `RUN`. | P1 |
| PKG-004 | `pip install` of a named package pins it with `==` (an install from `-r FILE` is not judged). | An unpinned package is a different package next month. | Write `package==1.2.3`. | P1, P2 |
| PKG-005 | A project's Node packages are installed with `npm ci`, not `npm install`. An install that names a package (`npm install -g tool`) is not judged. | `npm ci` installs exactly what the lockfile says. | Use `npm ci`. | P1 |
| PKG-006 | `apk add` uses `--no-cache`. | It keeps the package index out of the layer. | Add `--no-cache`. | P5 |
| PKG-007 | `go install` names a version (`pkg@v1.2.3`), never `@latest` or none, and `go get` is not used in a build. | An unpinned tool is a different tool next month, and `go get` changes the module file during the build. | Write `go install pkg@v1.2.3`; add the dependency to `go.mod` and use `go mod download`. | P1, P2 |
<!-- rules:end PKG -->

## 8. Copying files (COPY rules)

Ensure files come into the image in a way that shows exactly what is copied.

<!-- rules:begin COPY -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| COPY-001 | `ADD` is used only for a local archive that should be unpacked (a source ending `.tar`, `.tar.gz`, `.tgz`, `.tar.xz`, `.tar.bz2`); everything else is `COPY`. | `ADD` does more than copy, which hides what it does. | Use `COPY`. | P2, P5 |
| COPY-002 | No `ADD` of a URL. | The content is not pinned or verified. | Download with `curl` in a `RUN` and verify the checksum (RUN-008). | P1, P2 |
| COPY-003 | The final stage does not copy the whole build context: no `COPY . <dest>` (a `COPY` with `--from` is not affected). | The whole context carries tests, history and secrets into the shipped image. | Copy the named directories. | P5, P7 |
<!-- rules:end COPY -->

## 9. Layer order (LAYER rules)

Ensure the build cache is used the way it is meant to be.

<!-- rules:begin LAYER -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| LAYER-001 | In a stage, the `COPY` of a dependency manifest (`requirements.txt`, `package.json`, `package-lock.json`, `go.mod`, `Cargo.toml`, `Gemfile`, `pom.xml`) and its install command come before a `COPY` of the whole source (`COPY . ...`). | Copying sources first re-installs every dependency on each code change. | Copy the manifest, install, then copy the sources. | P5 |
<!-- rules:end LAYER -->

## 10. Shell in RUN (RUN rules)

Ensure the shell in a `RUN` stays simple (see *Simple shell*, above). A `RUN` that breaks one of these gets the same fix. Move it to a script, copy the script in, and run it. Then check the script with the Bash checker.

<!-- rules:begin RUN -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| RUN-001 | A `RUN` chains at most five commands (joined by `&&`, `;` or `\|`). | A long chain is a script written as one line. | Move it to a script. | P3, P5 |
| RUN-002 | No `if`, `for`, `while`, `until`, `case` or function definition in a `RUN`. | Branches and loops are logic; logic belongs in a script that can be checked. | Move it to a script. | P5 |
| RUN-003 | No here-document in a `RUN` (a `COPY` here-document is data and is not affected). | A `RUN` here-document is a script written inside the Dockerfile. | Move it to a script, or use `COPY <<EOF` for a file. | P5 |
| RUN-004 | No pipe into a shell (`\| sh`, `\| bash`, `\| zsh`, `\| dash`). A pipe into `sha256sum`, `gpg` or `tar` is allowed. | Running whatever a server sends is remote code execution. | Download, verify the checksum, then run. | P1, P7 |
| RUN-005 | No `eval`. | `eval` runs text built at build time that nobody can read. | Remove it. | P1, P5 |
| RUN-006 | No `sudo`. | A build runs as root already, and `sudo` shows the file does not know who it runs as. | Remove it, or set `USER`. | P1 |
| RUN-007 | No `cd` in a `RUN`; use `WORKDIR`. | `cd` is lost after the `RUN` and hides where later steps run. | Use `WORKDIR`. | P3, P5 |
| RUN-008 | A `RUN` that fetches with `curl` or `wget` verifies what it fetched in the same `RUN` (`sha256sum`, `sha512sum` or `gpg --verify`). The words are matched where a command runs, not in a package list. | An unverified download is whatever the server sends today. | Add `echo "<digest>  file" \| sha256sum --check --strict`. | P1, P7 |
| RUN-009 | A `RUN` that has a pipe (a `\|` between commands, outside quotes) comes after a `SHELL` instruction that names a shell with `-o pipefail` (for example `SHELL ["/bin/bash", "-o", "pipefail", "-c"]`), in the same stage or in the named stage it is built from. | Without `pipefail` a pipeline reports only its last command's status, so `curl ... \| tar -x` succeeds when `curl` fails. | Add the `SHELL` instruction before the first `RUN` that has a pipe. | P1 |
<!-- rules:end RUN -->

## 11. Secrets (SEC rules) — PRIORITY

Ensure secrets are never in the image, its history or its layers. The pattern is the same as the Compose standard's SECRET-005: a sensitive name is judged by how its value is held.

<!-- rules:begin SEC -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| SEC-001 | An `ENV` or `ARG` with a sensitive name (see *Sensitive name*) is reported, unless it is an `ENV` whose value is a path under `/run/secrets/`. An `ARG` with a sensitive name is always reported, with or without a value. (Docker build check: `SecretsUsedInArgOrEnv`.) | An `ENV` or `ARG` value is kept in the image history, which anyone with the image can read. | Use `RUN --mount=type=secret` at build time, and a `*_FILE` variable pointing at `/run/secrets/NAME` at run time. | P1, P7 |
| SEC-002 | No credential in a URL (`://user:password@host`). | The URL is stored in the layer and the history. | Use a build secret or a credential helper. | P7 |
| SEC-003 | No secrets file is copied in, in any stage: `.env`, `*.pem`, `*.key`, `id_rsa*`, `.npmrc`, `.netrc`. | A copied file stays in a layer even if a later step deletes it. | Mount it as a build secret. | P7 |
| SEC-004 | No password is set (`chpasswd`, `passwd`). | A password in the image is known to everyone with the image. | Remove it; use keys or the orchestrator's secrets. | P1, P7 |
| SEC-005 | In a `RUN`, `CMD`, `ENTRYPOINT` or `HEALTHCHECK`, a command word `NAME=value` or `--name=value` whose name is sensitive (see *Sensitive name*) and whose value is a literal is reported. A value is not a literal when it starts with `$` (a reference), is a path under `/run/secrets/`, or is a flag (`0`, `1`, `true`, `false`, `yes`, `no` or empty): `SECRET_KEY_BASE_DUMMY=1`, which Rails uses for asset builds, is not a secret. Two other forms are reported: a literal token in an `Authorization:`, `X-Api-Key:` or `X-Auth-Token:` header argument, and a password attached to the `-p` option of `mysql`, `mysqladmin` or `mysqldump` (`-pSECRET`). | A secret on a command line is kept in the image history and shown by `ps`. It is the same rule as Compose SECRET-007. | Pass the path of a secret file (`--password-file=/run/secrets/db-password`), read the secret from a build-secret mount, or have the program read the file itself. | P1, P7 |
| SEC-006 | Nothing turns off verification of a certificate, a signature or a host key in a `RUN`: `curl -k` or `--insecure`, `wget --no-check-certificate`, `pip --trusted-host`, `git -c http.sslVerify=false`, `npm config set strict-ssl false`, `apt-get --allow-unauthenticated`, `ssh -o StrictHostKeyChecking=no`. Nor does an `ENV` or a `RUN` set `GIT_SSL_NO_VERIFY`, `NODE_TLS_REJECT_UNAUTHORIZED=0` or `PYTHONHTTPSVERIFY=0`. | Turning off verification defeats the integrity guarantee a download or a package relies on, and the checksum rule (RUN-008) does not cover a package manager. | Fix the certificate or the source, or add the CA certificate to the image; do not switch verification off. | P1, P7 |
<!-- rules:end SEC -->

Worked examples for SEC-001 to SEC-006.

**Example FAIL:**
```dockerfile
FROM node:20.14.0-bookworm-slim
WORKDIR /app
# SEC-001: a secret as an ARG (kept in the image history)
ARG NPM_TOKEN
# SEC-001: a secret in ENV
ENV DB_PASSWORD=hunter2
# SEC-002: a credential in a URL
RUN git clone https://deploy:EXAMPLE-NOT-A-TOKEN@github.com/example/lib.git /opt/lib
# SEC-003: a secrets file copied in
COPY .env ./
# SEC-005: a secret on a command line
RUN mysql --password=hunter2 -e 'select 1'
# SEC-006: certificate verification switched off
RUN curl --insecure -o /tmp/x https://example.com/x
USER node
```

**Example PASS:**
```dockerfile
# syntax=docker/dockerfile:1
FROM node:20.14.0-bookworm-slim
# the token is mounted for this one command and is not stored in any layer
RUN --mount=type=secret,id=npmrc,target=/root/.npmrc \
    npm ci --omit=dev
# a variable that holds a path, not the secret
ENV POSTGRES_PASSWORD_FILE=/run/secrets/pg-password
USER node
```

## 12. Health checks (HLTH rules)

<!-- rules:begin HLTH -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| HLTH-001 | A `HEALTHCHECK` does not end in `\|\| true` or `\|\| exit 0`. | A check that cannot fail tells the orchestrator nothing. | Let the command's exit code decide. | P8, P1 |
<!-- rules:end HLTH -->

A health check is not required. A `scratch` or distroless image has no shell to run one. An orchestrator has its own probes, and a one-shot job has nothing to probe. A file cannot tell which applies.

## 13. Labels (LABEL rules)

<!-- rules:begin LABEL -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| LABEL-001 | Every label key has at least three dot-separated parts, each a DNS label name (`org.opencontainers.image.title`). `maintainer` and `version` fail. | Namespaced keys do not collide, as for Compose labels (NAMING-002). | Use a reverse-DNS key. | P4, P6 |
<!-- rules:end LABEL -->

## 14. Environment and arguments (ENV rules)

<!-- rules:begin ENV -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| ENV-001 | `ENV` uses `KEY=value`, not the legacy `ENV KEY value`. (Docker build check: `LegacyKeyValueFormat`.) | The legacy form takes everything after the first space and breaks with several values. | Write `ENV KEY=value`. | P3, P4 |
| ENV-002 | An `ARG` declared before the first `FROM` and used in a stage is declared again (`ARG NAME`) in that stage. (Docker build checks: `UndefinedArgInFrom`, `UndefinedVar`.) | A global `ARG` is visible only to `FROM`; in a stage it is empty. | Add `ARG NAME` in the stage. | P1, P2 |
<!-- rules:end ENV -->

## 15. File modes (MODE rules)

<!-- rules:begin MODE -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| MODE-001 | Nothing is made world-writable: no `chmod` with `777`, `o+w` or `a+w`, and no `COPY --chmod` with a world-write bit. | Any user in the container can then change it. | Use `755` or `644`, with the right owner. | P1 |
<!-- rules:end MODE -->

## 16. Working directory and ports (MISC rules)

<!-- rules:begin MISC -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| MISC-001 | `WORKDIR` is an absolute path. (Docker build check: `WorkdirRelativePath`.) | A relative `WORKDIR` depends on the previous one. | Write the full path. | P2 |
| MISC-002 | A `COPY` or `ADD` to a relative destination comes after a `WORKDIR` in the same stage (or in the named stage it is built from). | Files land in `/`, mixed with the system. | Set `WORKDIR` first. | P2, P3 |
| MISC-003 | No `EXPOSE` of 22, 23 or 3389. | An administration port does not belong in an application image. | Remove it. | P1 |
<!-- rules:end MISC -->

---

## Principles

Each rule is grounded in one or more of the eight principles:

- **P1:** Fail predictably — clear pass/fail, no ambiguity
- **P2:** Explicit over implicit — spell out what you mean
- **P3:** Readable by the next person — clarity in naming and structure
- **P4:** Consistent across the codebase — same patterns, same rules everywhere
- **P5:** Simple over clever — straightforward, not tricky
- **P6:** Local and self-contained — all dependencies visible
- **P7:** Separate configuration from code — secrets and settings are not baked in
- **P8:** Observable — every run leaves a trail (via Docker's logging)

---

## Version history

- **Version 1** (21 November 2026): the initial standard, 52 rules in 15 families. The rules were drawn from the sample corpus (`docker/corpus/`, 132 Dockerfiles) and run over it on paper, and Jon approved them the same day. Three rules were added on the same day after the security review: RUN-009 (a pipe needs `pipefail`, replacing the strict-mode requirement of the Product Requirements Document (PRD)), SEC-005 (no secret on a command line) and SEC-006 (no verification switched off). A rule against plain `http://` downloads was considered and not made a rule for version 1. The decisions behind it are these. A `RUN` may hold only simple shell (at most five commands, none of the listed constructs), and anything more is a script held outside the Dockerfile and checked by the Bash checker. A health check is not required. `USER` must be explicit. Windows images are unsupported by version 1 and planned as a separate profile. PKG-005 was narrowed before the first release (23 November 2026, approved by Jon). It judges an `npm install` that names no package, so `npm install -g tool` is not reported. The working record of the drafts (0.1 to 0.3), and the conflicts the paper audit found and how each was settled, is in `docker/corpus/NOTES.md` and `docker/corpus/FAILURES.md`.
