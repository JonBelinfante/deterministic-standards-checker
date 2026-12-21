# Dockerfile checker: cross-check with Docker

<!-- toc -->

- [What was done](#what-was-done)
- [Docker's checks, as named in the standard](#dockers-checks-as-named-in-the-standard)
- [Agreement](#agreement)
- [What the run found about the corpus and the standard's examples](#what-the-run-found-about-the-corpus-and-the-standards-examples)
- [Does SHELL reset at each FROM? (PRD section 19, question 2)](#does-shell-reset-at-each-from-prd-section-19-question-2)

<!-- tocstop -->

Version 1.0, 23 November 2026. Delivery plan task P10-3; test strategy sections 7 and 11 (gap 4).

## What was done

`docker buildx build --check` (buildx 0.38.1, Docker 29.9.2, Docker Desktop) was run by hand over every file of the sample corpus (132) and the four reference Dockerfiles (136 files), by `tools/docker_cross_check.py`, which records the result in `corpus/docker-check.json`. `--check` evaluates Docker's own build checks and builds nothing; it loads each base image's metadata from the registry. The checker itself never runs Docker. The suite never runs it either: `tests/test_docker_cross_check.py` reads the record and requires the agreement below to stay exactly as reviewed.

## Docker's checks, as named in the standard

All nine names the standard (or this comparison) uses are real Docker checks, verified by making each one fire: `ConsistentInstructionCasing`, `DuplicateStageName`, `MultipleInstructionsDisallowed`, `JSONArgsRecommended`, `LegacyKeyValueFormat`, `SecretsUsedInArgOrEnv`, `UndefinedArgInFrom`, `UndefinedVar`, `WorkdirRelativePath`. `InvalidDefaultArgInFrom` (fired by the `ARG` with no default that feeds `FROM`) is the check closest to BASE-004 and is now named in the comparison; the standard's text for BASE-004 names no Docker check and is unchanged.

## Agreement

| Docker check | This checker's rule | Both | Only Docker | Only this checker |
| --- | --- | --- | --- | --- |
| `JSONArgsRecommended` | CMD-001 | 10 | 0 | 0 |
| `LegacyKeyValueFormat` | ENV-001 | 3 | 0 | 0 |
| `DuplicateStageName` | STAGE-001 | 1 | 0 | 0 |
| `MultipleInstructionsDisallowed` | CMD-003 | 1 | 0 | 0 |
| `WorkdirRelativePath` | MISC-001 | 1 | 0 | 0 |
| `SecretsUsedInArgOrEnv` | SEC-001 | 7 | 2 | 2 |
| `ConsistentInstructionCasing` | STRUCT-004 | 0 | 0 | 1 |
| `UndefinedArgInFrom` | BASE-004 | 0 | 0 | 1 |
| `UndefinedVar` | ENV-002 | 0 | 0 | 1 |

Where the two agree they agree on every file. Every difference is settled, none is a defect of the checker:

1. **STRUCT-004, F-PARSE-01 (all lower case).** Docker asks only that the case is the same throughout; STRUCT-004 asks for upper case, as its text says. Settled by the text.
2. **SEC-001, `56-shell-pipefail` and `N-11` (only Docker).** Both hold `ARG REPO_KEY_SHA256`. Docker flags any name with a secret word; SEC-001 exempts a name that ends in a location or checksum word (Dockerfile decision 001, D6, and the standard's definition). Settled by the decision.
3. **SEC-001, `F-SEC-02` and `F-SEC-06` (only this checker).** The secret is an `ARG` before the first `FROM`. Docker does not judge it. SEC-001 judges it, because the value is in the file. (`F-SEC-06` also stops Docker early; see below.) Settled by the text ("An `ARG` with a sensitive name is always reported").
4. **BASE-004, `F-BASE-05`.** Docker reports this defect as `InvalidDefaultArgInFrom`, not `UndefinedArgInFrom`; the two agree on it. Settled: the comparison now maps both names to BASE-004.
5. **ENV-002, `F-ENV-02`.** The variable is used in a `RUN` (`echo "${PYTHON_VERSION}"`). The shell expands it, but Docker's `UndefinedVar` reads only the Dockerfile's own expansions. ENV-002 judges both, as its text says ("used in a stage").

No Docker check fired anywhere that has no counterpart rule except `InvalidDefaultArgInFrom`, which is mapped.

## What the run found about the corpus and the standard's examples

The first run stopped Docker before its checks finished on 18 of the 136 files. None was a defect of the checker. Two were findings for the corpus and the standard, and Jon asked for both to be fixed on 23 November 2026:

- **A tag that does not exist** (`sbtscala/scala-sbt:eclipse-temurin-jammy-21.0.3_9_1.10.0_3.4.2`) in the standard's large example (section 1.3, so `testdata/comfort/large.Dockerfile`) and in corpus file `12`. Both now use `eclipse-temurin-21.0.12_8_1.13.0_3.3.8`, which the registry has. Fixed.
- **`COPY --link --chown=node:node`** in `51-build-secret`, which Docker refuses ("use numeric uid[:gid] instead"). It and the files derived from it (`F-STRUCT-05`, `F-SEC-05`) now use `--chown=1000:1000`. Fixed, and `make_failures.py` regenerated the two derived files; nothing else changed.

All five files were run through Docker again: no error, and the checks that fire are the ones expected (`SecretsUsedInArgOrEnv` on `F-SEC-05`, agreeing with SEC-001).

13 files still stop Docker early, and none is a finding:

- **Placeholder digests** that do not exist in the registry (`04`, `50`, `62`, `F-PKG-06`, `F-USER-03`, `F-SEC-06` use `gcr.io/distroless/...@sha256:bbbb...`; `N-10` uses `python:3.12@sha256:aaaa...`). The checker judges text, so no verdict is affected. They are kept as placeholders because a digest is only an example of the form.
- **`F-STAGE-02`, `F-STAGE-04`, `F-PARSE-02`, `F-PARSE-03`, `F-STRUCT-07`, `F-BASE-05`**: Docker stops on the very defect each file is meant to show (a stage name read as an image, a circular stage name, an unknown instruction, a first instruction that is not `FROM`, a Windows base that has no Linux manifest, a blank base name). That is agreement.

This is the validation the plan describes as P10-3. The validation on real public Dockerfiles (P10-2) is not done, by Jon's decision of 23 November 2026, and remains open.

## Does `SHELL` reset at each `FROM`? (PRD section 19, question 2)

Run with a real build on 29 November 2026 (Docker 29.9.2, `debian:12-slim`, `--no-cache`). Each stage prints the shell that runs its commands, with `$0`:

```dockerfile
FROM debian:12-slim AS a
SHELL ["/bin/bash", "-c"]
RUN echo "stage a: $0"

FROM debian:12-slim AS b
RUN echo "stage b: $0"

FROM a AS c
RUN echo "stage c: $0"
```

| Stage | Starts from | Printed | Image config `Shell` |
| --- | --- | --- | --- |
| a | a fresh image, with a `SHELL` | `/bin/bash` | `["/bin/bash","-c"]` |
| b | a fresh image, no `SHELL` | `/bin/sh` | none |
| c | stage a | `/bin/bash` | `["/bin/bash","-c"]` |

So a `SHELL` does not carry across a `FROM` of another image, and a stage built from an earlier stage inherits it. The checker's `effective_shell` (`dockerfilecheck/stages.py`) does the same: the last `SHELL` in the stage, or in the stages it is built from, else `/bin/sh -c`. `tests/test_facts.py` (`test_effective_shell`) covers both. No rule changed. BuildKit skips a stage that the final stage does not need, so stage b had to be built with `--target b`.
