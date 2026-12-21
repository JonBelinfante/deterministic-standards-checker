# Patterns observed in the corpus

> **Phase B update (21 November 2026).** The questions at the end of this file and the open items were settled by Jon's decisions D1 to D9; see `docs/decisions/001-phase-b-rule-decisions.md`. Files 54 and 55 moved to `failures/`; files 22, 09, 56, 30, 31, 40, 04 and 50 were changed. The text below is kept as the record of what the first sets showed.

What the first 17 files show, so the standard (phase B) is drawn from them. Nothing here is a rule yet; each item is a candidate to confirm with Jon.

## Constructs the parser must handle

- **Parser directive** `# syntax=docker/dockerfile:1` on line 1 (files 03, 07, 08). A comment before the directive turns it into a plain comment; the corpus header comment therefore comes after it.
- **Line continuation** with a trailing backslash in nearly every file; a continued line may itself contain a comment line in the middle (not yet seen; add a sample).
- **`ARG` before `FROM`** and used in `FROM` (02, 08, 12 no longer), then not visible inside the stage unless redeclared.
- **Multi-stage** with named stages, `COPY --from=NAME`, and a stage based on another stage (`FROM deps AS build`, 12).
- **BuildKit flags**: `RUN --mount=type=cache` (03, 07, 08), `COPY --chmod`, `COPY --chown`, `HEALTHCHECK` flags.
- **Exec form and shell form** for `RUN`, `CMD`, `ENTRYPOINT`, `HEALTHCHECK CMD`; shell form `HEALTHCHECK` appears in 08.
- **Variable expansion** in `FROM`, `COPY`, `WORKDIR`, `ENV` values (`${BUNDLE_PATH}`, `${APP_HOME}`, `${PYTHON_VERSION}`), and shell expansion inside `RUN` (`$(nproc)`, `${UID}`).
- **`ENV` with several values** joined by backslashes (01, 06, 21, 22).
- **Heredocs** (`RUN <<EOF`): none in the first set; add a sample before phase B closes.

## Candidate rule families (from what is here)

| Family | Seen in good files | Seen in poor files |
| --- | --- | --- |
| Base image pinned (tag or digest, not `latest`, not missing) | all 15 | 90 (`latest`), 91 (none) |
| Non-root `USER` set, numeric where there is no `/etc/passwd` | 01 to 12, 20 to 22 | 90, 91 |
| Exec-form `ENTRYPOINT` and `CMD` | all | 90 (shell form), 91 (`sh -c`) |
| Package installs: `--no-install-recommends`, list cleanup in the same layer | 07, 08, 09, 11, 21, 22 | 90 |
| `COPY` over `ADD`; no `ADD` of a URL | all | 91 |
| No `curl \| sh`, no remote script piped to a shell | all | 91 |
| No secret in `ARG` or `ENV` | all | 91 |
| `HEALTHCHECK` present or explicitly `NONE` | 01, 02, 03, 08, 12, 21 | none |
| Dependency manifests copied before sources (layer cache) | 01 to 09 | none |
| Multi-stage: build tools not in the runtime | 02 to 09, 11, 12 | none |
| File modes: no `chmod 777` | all | 90, 91 |
| Complex shell inside `RUN` moved to a script (Jon's decision) | 20 to 22 | 90 |
| `LABEL` keys (reverse-DNS or OCI) | 02, 12, 21 | none |
| Layout and comments | all | all |

## Added by the second set (30 to 42, 92, 93)

- **`ADD` with a URL is wrong, but a checksum-verified download is the pattern.** 35 and 37 download with `curl`, check the digest with `sha256sum --check` in the same `RUN`, then unpack. The rule must distinguish this from 93 (`ADD` of a URL with no check, and `curl | bash`). Candidate: no `ADD` of a URL; a download in `RUN` needs a checksum check in the same `RUN`.
- **A five-command chain is already near the limit.** 35's fetch `RUN` has `curl`, `echo | sha256sum` and `unzip` (three commands, one pipe); 37's node `RUN` has `curl`, `echo | sha256sum`, `tar`, `rm` (four, one pipe). A pipe into `sha256sum` is not a pipe into a shell and must be allowed; a pipe into `sh`, `bash` or `eval` must not.
- **`ARG` with no default** (`TERRAFORM_SHA256`, `NODE_SHA256`) is a build-time input that must be supplied; the rule should not call it a missing default.
- **Images with no `USER` created** (`42` uses `nobody`; `32` and `41` rely on the user the official image provides). A rule for "runs as non-root" must accept a named user that the base image defines, which a file alone cannot prove; decide whether the rule judges `USER` being set to something other than `root` and `0`.
- **`HEALTHCHECK`:** present on servers (30, 31, 33, 40, 41), absent on a one-shot job (34) and on tool images (35, 36). Candidate: only images that `EXPOSE` a port are asked for one.
- **`ENV KEY value`** (legacy space form, 93) versus `ENV KEY=value`.
- **`STOPSIGNAL`** is set in 31, 32, 33 where the application is not signalled by `SIGTERM`; not a rule candidate on its own.
- **Secrets:** 40 sets `*_FILE` variables whose values are paths under `/run/secrets/` (the Compose standard's pattern); 93 puts a token in `ENV`. The Dockerfile rule is the same shape as Compose SECRET-005 (a sensitive name must not carry a literal value; a path under `/run/secrets/` is allowed).

## Added by the third set (50 to 59, 94, 95)

- **The two kinds of here-document.** `COPY <<EOF /path` (52) writes a file: its body is data. `RUN <<EOF` (95) is a script: its body is shell. The parser must keep both, report the `RUN` form as shell that exceeds the simple limit, and never judge the `COPY` body as shell.
- **Parser directives other than `syntax`.** 55 sets `# escape=` to a backtick, which changes what continues a line and what escapes a character for the whole file. The parser must read the directive before the first instruction, and must not read a directive that follows a comment or a blank line.
- **`SHELL` changes how `RUN` is read.** 56 sets bash with `pipefail`, which makes a pipe in a later `RUN` safe; 55 sets PowerShell, where `&&` and `$(...)` mean something else. Candidate: shell rules apply only when the effective shell is `/bin/sh` or bash; any other `SHELL` is reported once and `RUN` is not judged as POSIX shell.
- **Comment lines inside a continued instruction** (57) are removed before the instruction is read. A line-based rule would count them as instructions.
- **`ONBUILD`** (54) hides instructions that run in a child build. Candidate: ban `ONBUILD`, because its effect cannot be judged from the file.
- **`ARG` with no default** for `TARGETOS`/`TARGETARCH` (50) is correct and predefined by BuildKit; the same shape for a secret (94) is wrong. The rule on sensitive names must apply to `ARG` and `ENV` alike and judge the name, as Compose SECRET-005 does.
- **`RUN --mount=type=secret`** (51) is the allowed way to use a credential at build time; `COPY` of `.npmrc` or `.env` and a token in `ARG` (94) are not.
- **Several targets in one file** (53, 59): the standard judges the file, so a rule such as "the last stage is the one shipped" must not fire on a file whose last stage is a deliberate `prod` target after `dev`. Decide in phase B whether stage order is judged at all.
- **Unusual but valid:** two `EXPOSE` ports (59), `FROM` reusing an `ARG` twice (59), flags on `COPY` and `RUN` in any order (51, 53), Windows paths with backslashes in exec form (55).

## Questions for phase B

1. **How simple is "simple shell"? APPROVED by Jon, 21 November 2026.** The corpus's good files use `&&` chains of up to four commands and one or two redirections (07 has `echo > file`). 90 has a loop, a branch and command substitution. Proposed starting point: a `RUN` may chain up to **five** commands with `&&`, with no `if`, `for`, `while`, `case`, function, here-document or `eval`; anything else is reported and the fix is a script. Needs Jon's approval.
2. **Is the base image's lack of a shell a problem?** 04 uses a distroless image, so `RUN` and shell-form `CMD` do not exist in its runtime stage. The rules must not demand things that cannot apply (a `HEALTHCHECK` with `curl` there).
3. **`HEALTHCHECK` on every image, or only on those that serve?** 04, 05, 06, 07, 09, 10, 11 have none, and a worker or one-shot job should not need one.
4. **A tag is pinned, a digest is better.** The corpus uses tags with a patch version. Require a patch-level tag, or a digest?
5. **`ARG` default versions** (`ARG PYTHON_VERSION=3.12.4`) pin the version in one place; is a version in an `ARG` as good as one in `FROM`?

## Validation after the build

The corpus is authored by us, so it carries our biases. After phase D the finished checker is run over real public Dockerfiles (official images and well-known projects), each with its source URL, commit and licence recorded in `SOURCES.md`, and the findings are reviewed for false positives and missed problems. Any rule that over-fires or misses becomes a change request (a rule text change needs Jon's approval).
