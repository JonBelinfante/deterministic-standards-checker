# Dockerfile decision 001. Phase B: the rule decisions

<!-- toc -->

- [How the rules were made](#how-the-rules-were-made)
- [Decisions](#decisions)
- [Considered and not made rules](#considered-and-not-made-rules)
- [Overlap with Docker's own checks](#overlap-with-dockers-own-checks)

<!-- tocstop -->

Status: **agreed by Jon, 21 November 2026.** Decision numbers are per flavour; this is the first Dockerfile decision. It records the choices behind the rules in `docker/docs/dockerfile-standard.md` so the standard itself can stay a plain list of rules.

## How the rules were made

They were drawn from the sample corpus (`docker/corpus/`), then run over it on paper (`docker/corpus/paper_audit.py`). Every conflict between a draft rule and a good corpus file was either a change to the rule or a fix to the file. The audit now reports none on the good files and none on the near-misses. Every failing file maps to a rule, except the three whose rules were dropped.

## Decisions

| # | Decision | Why |
| --- | --- | --- |
| 1 | **Shell in `RUN` is simple or it is a script.** At most five commands, none of `if`, `for`, `while`, `until`, `case`, a function, a here-document, `eval`, `sudo` or `cd`; never a pipe into a shell. Anything more is a script held outside the Dockerfile, checked by the Bash checker; the Dockerfile only runs it. The Dockerfile checker does not call the Bash checker. | Logic belongs where it can be checked, and the two flavours stay independent. |
| 2 | **A health check is not required** (only one that cannot fail is reported). | It fired on ten good files; `scratch` and distroless images have no shell, and orchestrators have their own probes. |
| 3 | **`USER` must be explicit** in the final stage, even where the base image already runs as non-root. | A file cannot know what its base provides; explicit over implicit, and no list of trusted bases to maintain. |
| 4 | **`CMD` or `ENTRYPOINT` is not required.** | The base image may provide one. |
| 5 | **A base image is pinned to a version of at least major.minor, or to a digest.** A channel tag such as `nonroot` or a major-only tag fails. | Both move under you. |
| 6 | **`ONBUILD` is banned.** | Its effect is not visible in the file. |
| 7 | **Windows images are unsupported by version 1, not banned.** A Windows file fails STRUCT-007 as "unsupported by this version". A separate `dockerfile-windows` profile (for example .NET Framework on `servercore`) is planned, with its own rules and corpus; the design makes the rule set selectable by target. | Windows is a legitimate use, but its shell, paths and user model differ, and rules written without a way to verify them would be guesses. |
| 8 | **A download in `RUN` is verified in the same `RUN`**, and `ADD` of a URL is not allowed. | An unverified download is whatever the server sends today. |
| 9 | **`# syntax=docker/dockerfile:1` is required when BuildKit-only syntax is used.** | The file's meaning must not depend on the builder's default. |
| 10 | **Secret names ending in a location or checksum word are not secrets** (`FILE`, `PATH`, `DIR`, `SHA256`, `SHA512`, `CHECKSUM`, `DIGEST`). | Found when a good file used `REPO_KEY_SHA256`; the same idea as Bash decision 025. |
| 11 | **`go install` is pinned and `go get` is not used in a build** (PKG-007). | Found when the Go corpus group was added. |

| 12 | **A pipe needs `pipefail`** (RUN-009), set by a `SHELL` instruction in the stage or the stage it is built from. | The strict-mode requirement of the Product Requirements Document (PRD) would have covered a hidden failure on the left of a pipe; dropping it (decision 002) left that gap. Added after the security review. |
| 13 | **No secret on a command line** (SEC-005): a literal `NAME=value` or `--name=value` with a sensitive name, a literal token in an `Authorization:`, `X-Api-Key:` or `X-Auth-Token:` header, or `mysql -pSECRET`. A reference (`$VAR`), a `/run/secrets/` path and a flag value (`1`, `true`) are not secrets. | Compose has the same rule (SECRET-007). The flag-value exemption came from Rails' `SECRET_KEY_BASE_DUMMY=1`, found by the paper audit. |
| 14 | **Verification is never switched off** (SEC-006): `curl -k`, `wget --no-check-certificate`, `pip --trusted-host`, `GIT_SSL_NO_VERIFY` and the like. | It defeats the integrity guarantee that downloads and packages rely on. |

## Considered and not made rules

| Idea | Why not |
| --- | --- |
| Every stage is used | It fires on deliberate `--target` stages (`test`, `dev`). |
| The runtime stage carries no build toolchain | Needs judgement about what a command is for. |
| A health check on every server image | Decision 2. |
| `CMD` or `ENTRYPOINT` required | Decision 4. |
| A CGO binary must not go into `scratch` | Needs to know what the binary links, which the file does not say. |
| Plain `http://` downloads (a proposed rule C) | A checksum (RUN-008) and SEC-006 already cover the risk, and a rule would flag legitimate checksummed fetches from mirrors that serve only Hypertext Transfer Protocol (HTTP). Skipped for version 1 (Jon, 21 November 2026). |
| Pin by digest only | Too strict; a version tag is readable and repeatable enough. |
| `STOPSIGNAL`, `LABEL` content, image size, `.dockerignore` | Not decidable from one file, or a cross-file check (a later version). |

## Overlap with Docker's own checks

`docker buildx build --check` overlaps eight rules (STRUCT-004, CMD-001, CMD-003, ENV-001, ENV-002, STAGE-001, MISC-001, SEC-001). They are kept. This checker is deterministic and needs only Python. It passes or fails, and it has no waivers. The Docker rule names are from memory and to be verified. After the build, Docker's check is run over the corpus as a cross-check.
