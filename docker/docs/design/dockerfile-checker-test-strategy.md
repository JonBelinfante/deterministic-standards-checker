# Dockerfile checker: test strategy

<!-- toc -->

- [Overview](#overview)
- [1. Argument in six steps](#1-argument-in-six-steps)
- [2. Golden tests (the specification)](#2-golden-tests-the-specification)
- [3. Determinism tests](#3-determinism-tests)
- [4. Safety tests](#4-safety-tests)
- [5. Parser tests (tests/test_parser*.py)](#5-parser-tests-teststest_parserpy)
- [6. The sample corpus as a test](#6-the-sample-corpus-as-a-test)
- [7. Schema and external reference tests](#7-schema-and-external-reference-tests)
- [8. Limits](#8-limits)
- [9. Requirement mapping](#9-requirement-mapping)
- [10. CI](#10-ci)
- [11. Known gaps](#11-known-gaps)
- [12. Coverage: lines and branches](#12-coverage-lines-and-branches)
- [13. Test pyramid and release readiness](#13-test-pyramid-and-release-readiness)
- [References](#references)

<!-- tocstop -->

Version 1.0 (approved by Jon on 21 November 2026), released as 1.0.0 and now 1.1.0. The status of each requirement is in section 9; the verification against the requirements, with the open items, is in [definition-of-done.md](../definition-of-done.md). Follows the Bash test strategy (`bash/docs/design/bash-checker-test-strategy.md`), the Compose test strategy (`docker-compose/docs/design/compose-checker-test-strategy.md`) and the decisions in `docker/docs/decisions/`. Pass or fail only: there are no warnings in the tests. It rests on the Product Requirements Document (PRD) amendment of decision 002 (approved; PRD v1.6, 21 November 2026); the rows that changed are marked in section 9.

## Overview

The tests prove five things.

1. Every rule judges correctly on examples.
2. The output is byte-identical on every run.
3. The checker never builds, fetches or executes anything.
4. The parser reads a Dockerfile as Docker does for the parts the standard judges.
5. The sample corpus behaves as its manifest says.

Each rule has one passing and one failing sample per clause of its text (AC6).

Test names use the rule identifiers (IDs) of `dockerfilecheck/data/rules.json` (`DKF-BASE-001`), and the standard's bare IDs (`BASE-001`) in file and folder names, as the Bash tests do with `BSH-` and the Compose tests with `CMP-`.

## 1. Argument in six steps

1. The PRD says a file conforms only if no rule has a violation (section 11).
2. So the 52 rule results fully decide the verdict on a Dockerfile. There is nothing else to test at that level.
3. Each rule's text is split into **clauses**: single, separately checkable statements, listed in `docker/tools/clauses/`. There are 223.
4. Each clause has a **positive sample** (a Dockerfile that satisfies it, so the rule reports nothing). It also has a **negative sample** (one that breaks it, so the rule reports at least one finding). Exact lines, columns and wording are asserted by the rule tests (`test_struct.py`, `test_phase4_rules.py` to `test_phase7_rules.py`).
5. The whole-file verdict is correct by construction when two things hold. Every clause of every rule is proved this way. The rules are independent and all run on every file.
6. Whole-file tests then check the argument itself. Complete compliant Dockerfiles pass. A whole bad Dockerfile reports every problem. The 132-file sample corpus gives the result that its manifest records.

The weakest link is step 3, because a person decides what the clauses are. The owner of the standard reviewed and approved the clause lists (section 11, gap 1).

## 2. Golden tests (the specification)

**What:** each of the 52 rules has passing and failing samples, one pair per clause. The clauses are listed in `docker/tools/clauses/` in the Bash and Compose format: rule, clause text, pass case, fail case. The test `tests/test_clauses.py` checks that every rule has clauses. The tool `tools/make_clauses.py` (`make py-clauses`) writes `clauses.txt` per rule and stops if a named sample does not exist.

```text
docker/testdata/golden/DKF-BASE-001/
  clauses.txt                  # one clause per line
  pass/
    tagged.Dockerfile
    scratch.Dockerfile
  fail/
    untagged.Dockerfile
```

```mermaid
flowchart LR
    Src["tools/clauses/"] -->|"make py-clauses"| Man["testdata/golden/DKF-ID/clauses.txt"]
    Samples["pass/ and fail/ samples"] --> Man
    Src --> TC["test_clauses: every rule has clauses"]
    Src --> TG["test_golden: pass has no finding, fail has one"]
    Samples --> TG
    TG --> Orch["orchestrator running one rule"]
```

A golden sample is a complete small Dockerfile (the parser needs a whole file). It is written so that **only the rule under test can be affected**. The other rules may report on it, but the golden runner checks the named rule alone. A positive sample means that rule reports nothing; it does not mean the file is a compliant Dockerfile.

**Examples of cases** (the standard's examples and the corpus give many more):

| Input | Rule | Result |
| --- | --- | --- |
| `FROM python` | BASE-001 | fail (no tag) |
| `FROM scratch` | BASE-001 | pass (exempt) |
| `FROM build AS runtime` after `FROM x AS build` | BASE-001 | pass (an earlier stage) |
| `FROM python:latest`, or an `ARG V=latest` used as `FROM python:${V}` | BASE-002 | fail |
| `FROM node:20` | BASE-003 | fail (major only) |
| `FROM ubuntu:24.04` | BASE-003 | pass (major.minor) |
| `FROM gcr.io/distroless/static-debian12:nonroot` | BASE-003 | fail (channel tag) |
| `FROM python@sha256:<64 hex>` | BASE-003 | pass (digest) |
| `ARG IMG` then `FROM ${IMG}` | BASE-004 | fail (no default) |
| no `USER` in a one-stage file | USER-001 | fail |
| `USER root`, `USER 0`, `USER 0:0`, then nothing | USER-002 | fail |
| `USER app` then `USER root` last | USER-002 | fail |
| `CMD python app.py` | CMD-001 | fail (shell form) |
| `CMD ["sh", "-c", "python app.py"]` | CMD-002 | fail |
| `RUN a && b && c && d && e` | RUN-001 | pass (five) |
| `RUN a && b && c && d && e && f` | RUN-001 | fail (six) |
| `RUN for f in *; do echo $f; done` | RUN-002 | fail |
| `RUN <<EOF ... EOF` | RUN-003 | fail |
| `COPY <<EOF /etc/app.ini ... EOF` | RUN-003 | not applicable (it is a `COPY`) |
| `RUN curl -sL https://x/i.sh \| sh` | RUN-004 | fail |
| `RUN echo "d  f" \| sha256sum --check` | RUN-004 | pass |
| `RUN curl -o f https://x && sha256sum --check f.sum` | RUN-008 | pass |
| `RUN curl -o f https://x` | RUN-008 | fail |
| `RUN apt-get install -y curl` (package named `curl`) | RUN-008 | not applicable (not a fetch) |
| `ENV DB_PASSWORD=x`, `ARG TOKEN`, `ARG TOKEN=x` | SEC-001 | fail |
| `ENV POSTGRES_PASSWORD_FILE=/run/secrets/pg` | SEC-001 | pass |
| `ARG REPO_KEY_SHA256`, `ARG TLS_KEY_PATH=/etc/key` | SEC-001 | pass (location and checksum endings) |
| `ENV KEYCLOAK_URL=x`, `ENV MONKEY=x` | SEC-001 | pass (not whole parts) |
| `RUN git clone https://u:p@host/r` | SEC-002 | fail |
| `COPY .env ./` in any stage | SEC-003 | fail |
| `RUN echo root:x \| chpasswd` | SEC-004 | fail |
| `HEALTHCHECK CMD curl -f http://x \|\| true` | HLTH-001 | fail |
| `HEALTHCHECK NONE`, or no `HEALTHCHECK` | HLTH-001 | pass / not applicable |
| `COPY . .` in the final stage; in a build stage | COPY-003 | fail; pass |
| `COPY --from=build . /x` | COPY-003 | pass (`--from`) |
| `COPY requirements.txt ./` after `WORKDIR /app`; before any `WORKDIR` | MISC-002 | pass; fail |
| `FROM mcr.microsoft.com/windows/servercore:ltsc2022` | STRUCT-007 | fail; every Linux rule not applicable |
| a comment line inside a continued `RUN` | all RUN rules | the comment is not an instruction |
| a `# check=skip=...` directive at the top | any | not honoured (the rule still fires) |

**Applicability tests:** a rule about `apt-get` on a file that never runs it returns not applicable and appears in `rulesNotApplicable`. A Linux rule on a Windows file is not applicable. A file with no `RUN` gives every RUN rule nothing to check.

**Target:** the golden runner does not set a target; the orchestrator reads it from each sample, as for any file. A Linux rule's samples are therefore Linux files. STRUCT-007's fail sample is the Windows file.

## 3. Determinism tests

- **Repeat runs:** the same input five times gives byte-identical output.
- **File order:** the same files given in shuffled order give the same verdict (AC1).
- **Environment:** the same input under a different working directory, locale, `HOME`, hostname and `PWD` gives the same output (AC2). The test sets these to odd values.
- **Paths:** the root is declared; paths in the output are relative to it, with `/` separators (AC4).
- **Rule data:** the hash of the packed `rules.json` is the same on every build.

## 4. Safety tests

- **No execution:** a Dockerfile whose `RUN` would create a file, whose `ADD` names a Uniform Resource Locator (URL), and whose `FROM` names a registry image. The checker is run; no file exists afterwards and no connection was attempted. (AC12.)
- **Nothing is opened but the named files:** a Dockerfile with `COPY secrets.txt /` and `COPY ./script.sh /`: a file-access trace shows neither was opened (F9).
- **`# check=skip=` is not a waiver:** a Dockerfile with the directive still reports the rule it names skipped (F5, AC8).
- **No side effects:** no file is created, modified or deleted in the working directory, the root, or `$HOME` (AC3). The test lists the tree before and after.
- **No network or process:** the test replaces the socket and process functions with ones that fail (AC3).
- **No secret is printed back** (`tests/test_no_secret_in_output.py`; the same test exists for Bash and Compose): the test plants one marker string in every kind of value position (a sensitive `ENV` and `ARG`, a URL with a user and password, a `RUN` command line, a `LABEL`, a `CMD` argument, an unparseable line) and runs the whole checker with text and JavaScript Object Notation (JSON) output. The marker must appear in no standard output, no standard error and no exit 2 or 3 message, while the file does produce the findings that make the test meaningful.
- **Encoding:** Unicode Transformation Format 8-bit (UTF-8) with a byte-order mark fails STRUCT-002. A file with carriage return and line feed (CRLF) endings fails STRUCT-002. Invalid UTF-8 fails STRUCT-002 and does not crash (AC4).
- **Missing inputs:** an unreadable file and a file outside the root are exit 2, with no report.
- **No Bash:** `test_architecture.py` fails if any module imports `bashcheck` or `composecheck` (decision 003).

## 5. Parser tests (`tests/test_parser*.py`)

The parser is the part with no mature independent reference available here (no Docker in the build environment), so the tests check it against the format's written rules and against the corpus.

| What must be true | How it is proved |
| --- | --- |
| Continuations join lines; the escape character is `\` by default and a backtick when `# escape=` says so. | Cases for both characters, a continuation at the end of the file, a continuation followed by a blank line, an escaped final character |
| Comment lines inside a continued instruction are dropped. | The package-list case (corpus file 57) |
| Parser directives are read only at the top. | `# syntax=` on line 1 and after a comment (the second is a plain comment); `# escape=` with a value other than `\` or a backtick is a finding |
| The eighteen instructions are known; an unknown keyword is a finding at the keyword | One case each, and `RUM` |
| Keywords are case-insensitive to the parser. | Lower, upper and mixed case parse the same; STRUCT-004 judges the case |
| Flags are read in any order. | `COPY --from=x --chown=a:b`, `RUN --mount=... --mount=...`, `HEALTHCHECK --interval=... CMD` |
| The parser tells exec and shell form apart as Docker does. | A valid JSON array is exec form; a malformed array, an array of non-strings and a plain string are shell form |
| Here-documents: `<<EOF`, `<<-EOF`, `<<'EOF'` and `<<"EOF"`. The body ends at the delimiter line. A `COPY` body is data. A `RUN` body is shell. | Corpus files 52, 95, N-02 and a delimiter that appears inside the body text |
| `FROM` references resolve with `ARG` defaults only | `${V}`, `$V`, `${V:-d}`, an undefined name, a name declared after the first `FROM` |
| The effective shell follows `SHELL`. | Cases: the default, bash and PowerShell. A `SHELL` in one stage does not carry to the next. |
| `ONBUILD` parses one level and `ONBUILD ONBUILD` is a finding. | Both cases |
| Positions are line and column of the first character of the keyword, the flag or the word. | Positions asserted in `test_parser.py` and `test_shell.py`, and per rule in the rule tests |
| The shell tokeniser counts commands at `&&`, `\|\|`, `;`, `\|` and newline, reads quotes and `$(...)`, and finds the listed constructs. | A table of 60 or more command lines with the expected count and constructs, including quoted text that looks like a construct (`echo "for x"`), `$(...)` containing `eval`, and a `name()` definition |
| The tokeniser never expands, evaluates or sources. | The same table with `$(touch x)` and backticks: no file is created. |
| Nesting beyond 64 in `$(...)` is a finding, never a traceback. | `tests/test_limits.py` |
| Any bytes give either a tree or a `ParseError`, never another exception. | A seeded random-input test (gap 3 of section 11 is closed by it) |

**Cross-checks that need Docker** are not part of the suite (no Docker in the build environment). They are run once, by hand, on a machine that has it, after the build (section 11, gap 4): `docker buildx build --check` over the corpus, and `docker buildx build --print`/`--check` on the standard's examples, with the results recorded.

## 6. The sample corpus as a test

The corpus (`docker/corpus/`, 132 Dockerfiles) is an input to the tests, not only to the standard. The file `docker/corpus/expected.json` records, for each file that breaks a rule, the rule IDs it must trigger; a file that is not listed must break none. The script `docker/corpus/make_failures.py` rebuilds the single-defect, near-miss and legacy files and `FAILURES.md` from the good files. The test `tests/test_corpus.py` runs the real checker on every file and compares.

```mermaid
flowchart LR
    Good["good corpus files"] -->|"make_failures.py"| Derived["failures/, near-miss/, legacy/, FAILURES.md"]
    Good --> Run["test_corpus: run the checker on all 132"]
    Derived --> Run
    Oracle["expected.json"] --> Run
    Good -->|"make py-scripts"| Bash["corpus/scripts checked by bashcheck, as a separate process"]
    Good -.->|"by hand: tools/docker_cross_check.py"| Docker["corpus/docker-check.json"]
    Derived -.-> Docker
    Docker --> Cross["test_docker_cross_check"]
```

| Set | Count | Must |
| --- | --- | --- |
| Good and edge files (`01` to `63`) | 37 | Pass every rule (AC13, AC21) |
| Poor files (`90` to `95`) | 6 | Fail, with every rule the manifest names |
| Single-defect failures (`failures/`) | 69 | Fail with the rule named in the file's header and manifest row; the three whose rules were dropped (`F-CMD-04`, `F-HLTH-01`, `F-STAGE-03`) must report **no** finding for that defect and are listed in `expected.json` with an empty set and the reason. |
| Near-misses (`near-miss/`) | 12 | Pass every rule (the guard against over-firing) |
| Legacy-style (`legacy/`) | 8 | Fail, with every rule the manifest names |

The test also fails if a rule has no failing file or if a failing file maps to no rule (the phase B rule). This keeps the corpus and the standard from drifting apart. A change to a corpus file is a change to the standard's evidence and goes with a `CHANGELOG.md` entry.

The script `docker/corpus/paper_audit.py` is the rough script that did this on paper before the checker existed. It was deleted when `test_corpus.py` passed, so there is one source of truth.

## 7. Schema and external reference tests

There is no schema for a Dockerfile, so the Compose schema validator has no counterpart. The reference results come from the two cross-checks of section 5 and the validation step of section 11, gap 4.

## 8. Limits

- **Time:** a file that takes longer than 5 seconds gives exit 3 and no verdict (decision 015 for Bash; the same limit here).
- **Nesting:** `$(...)` nested deeper than 64 fails STRUCT-001 (test at the limit and one above, on every construct that nests).
- **Size:** the checker judges a Dockerfile of 3,000 instructions within the time limit. The tests measure this rather than assume it.
- **The clock.** The limit tests control it, as in Bash section 8.1, so none depends on real time. `test_exits_deadline.py` checks that the default clock is the system monotonic clock.

## 9. Requirement mapping

"Done" means the test exists and passes in `make py-test` (482 tests, 7 December 2026).

| AC / F | Requirement | Test | Status |
| --- | --- | --- | --- |
| AC1 | Deterministic | `test_determinism.py` (repeat runs, file order, working directory) | Done |
| AC2 | Locale, cwd, environment do not change output | `test_determinism.py` | Done |
| AC3 | No network, no files outside inputs, no writes | `test_safety.py`; `test_architecture.py` (no network or process module) | Done |
| AC4 | Line endings and encodings handled and tested | `test_encoding.py`, `test_sources.py`, golden STRUCT-002 | Done |
| AC5 | Rules live in the binary | `test_catalogue.py`. There is no configuration to test (decision 004) | Done |
| AC6 | Every rule has a pass and a fail golden case | `test_golden.py`, `test_make_clauses.py`, `test_clauses.py` | Done |
| AC7 | Structure rules enforced | golden `DKF-STRUCT-*`, `DKF-STAGE-*`, `DKF-USER-*` samples | Done |
| AC8 | No suppression | `test_safety.py` (`TheNoWaivers`, `# check=skip=` not honoured); no option names a rule | Done |
| AC9 | Verdict fields in text and JSON | `test_verdict.py` | Done |
| AC10 | Checker and constitution version in every verdict | `test_verdict.py`, `test_cli.py` | Done |
| AC11 | "Conforms to standard X, version Y"; no correctness claim | `test_verdict.py` | Done |
| AC12 | Never executes, builds or fetches input | `test_safety.py` | Done |
| (security) | No secret value is printed back in any output | `test_no_secret_in_output.py` (section 4) | Done |
| AC13 | Comfort corpus passes in full | `test_comfort.py` (the standard's examples), `test_corpus.py` (section 6); `make py-run` | Done |
| AC14 | The checker meets its own standard, or this is recorded as not applicable | Recorded as not applicable (Python is outside the Dockerfile standard) | Recorded |
| AC15 | Runs on a clean machine with only Python | `test_build.py`; the CI `clean` job | Done |
| AC16 | Plugin adds no rules and gives the same verdict as a hook | `test_plugin.py` and `test_plugin_skills.py` (decision 008): the plugin carries the checker unchanged and verifies its checksum; every example the skills teach conforms to all 52 rules. The plugin route and the plain route were compared byte for byte with the checker file of the GitHub Release on 29 November 2026 (output and exit codes identical on every run) | Done |
| AC17 | Checksum a user can verify | `test_build.py` | Done |
| AC18 | A changed golden result needs a changelog entry | `tools/changelog_check.py`, run on every pull request by `changelog-check.yml` | Done |
| AC19 | **Amended by decision 002 (PRD v1.6):** A `RUN` beyond the simple limits is reported, and the fix points to a script. The call to a script is judged. Its contents are never judged. | Golden RUN-001 to RUN-008; `test_corpus.py` (corpus files 22, 90, 95, F-RUN-*); a test that the checker never opens a script | Done. **PRD text before the amendment:** "same findings as the Bash checker under the fragment profile" |
| AC20 | **Not applicable under decision 002:** no nested location | The test `test_verdict.py` shows no finding has one. | Not applicable |
| AC21 | A comfort corpus of everyday Dockerfiles passes, including a simple pinned install with cleanup | `test_comfort.py`, `test_corpus.py` (files 01 to 63 and the near-misses) | Done |
| AC22 | The optional trail | Not applicable to version 1 | Not applicable |
| F2 | Rules parse, not grep | Rules read the parsed tree; the architecture test bans `re` in `rules/`. | Done |
| F5 | No inline waivers | `test_safety.py` | Done |
| F10 | Rule text from data only | `test_standard_docs.py`, `test_registry.py` | Done |
| F11 | Optional trail | Not applicable to version 1 | Not applicable |
| (coverage) | Line and branch coverage 100 per cent | `make py-coverage`, `make py-branch` | Done |
| Decision 001 (Dockerfile) | The corpus and the standard agree | `test_corpus.py` | Done |
| Decision 005 | Parser subset | section 5 | Done |
| Decision 006 | Rules by target | `test_golden.py` (target per rule), `test_orchestrator.py` (Windows file: generic rules only) | Done |

## 10. CI

`.github/workflows/dockerfile-test.yml`, on pull requests and pushes to `main` when `docker/`, `vendor/` or the workflow changes, and on demand:

1. Job `test` (Ubuntu, Python 3.9) runs `make py-test`. It then runs `make py-run` (the comfort corpus) and `make py-scripts` (the Bash checker on the corpus scripts). It runs `make py-docs` followed by `git diff --exit-code` (the standard's tables are unchanged). It runs `make py-build` twice, with the checksum checked (reproducible). The workflow uploads the file and the corpus as an artifact.
2. Job `clean` (a fresh Ubuntu runner, no Python setup step): the job checks the artifact's checksum and runs the built file with `python3 -I` on the comfort corpus (AC15).

```mermaid
flowchart LR
    subgraph test["Job test: Ubuntu, Python 3.9"]
        direction LR
        A["py-test"] --> C["py-run"] --> S["py-scripts"] --> D["py-docs, no diff"] --> E["py-build twice, checksum"] --> F["upload artifact"]
    end
    subgraph clean["Job clean: fresh runner"]
        direction LR
        G["checksum"] --> H["python3 -I on the comfort corpus"]
    end
    F --> G
```

The release workflow `dockerfile-release.yml` rebuilds on a `dockerfile-v*.*.*` tag and compares the checksum, as the Bash and Compose workflows do. It also runs the coverage gate (`make py-branch`), which the test workflow does not.

Acceptance: all golden tests pass. The corpus contract passes. Determinism and safety tests pass. The comfort corpus passes 100%. Line and branch coverage are 100 per cent. There are no file side effects and no network calls. A run takes under 5 seconds per file.

## 11. Known gaps

These are stated so that the claim "validated" is not larger than the evidence.

1. **Clause lists are written by the author of the tests.** Jon reviewed and approved them on 29 November 2026 (223 clauses, `tools/clauses/`), as for Bash and Compose. Step 3 of the argument therefore rests on the owner's reading, not only on the author's.
2. **The corpus is authored.** We wrote all 132 files for the corpus, so they carry our biases. The validation step after the build runs the finished checker over real public Dockerfiles, with their source, commit and licence recorded, and reviews each finding for a false positive or a miss. Rule changes that follow need Jon's approval.
3. **Parser robustness.** Closed by the random-input test in `test_parser_corpus.py` (section 5).
4. **Docker is not in the build environment or the suite.** The cross-check against `docker buildx build --check` was run by hand on 23 November 2026 over all 136 files (`docs/design/dockerfile-checker-docker-cross-check.md`). The test `tests/test_docker_cross_check.py` keeps the recorded agreement. A cross-check against a real build is not done.
5. **Pipes and `pipefail`.** Closed by RUN-009: a pipe needs a `SHELL` with `-o pipefail`. The rule is name-and-keyword based, so a pipe written inside a quoted string is not counted.
6. **Windows.** Not judged in version 1 (decision 006). The corpus has one Windows file, which only shows the unsupported result.
7. **Platforms.** Continuous integration (CI) runs Ubuntu and Python 3.9 only. macOS and Python 3.13 are run by hand before a release (as for Compose). Windows has no machine here.
8. **The PRD amendment.** Applied as PRD v1.6; AC19 and AC20 are tested against the amended text.
9. **Fix wording is not machine-checked** against the standard (as for Bash and Compose).
10. **Mutation check (optional).** Break a rule on purpose and check that the golden tests fail. Not planned.

## 12. Coverage: lines and branches

As for Compose (`docker-compose/docs/design/compose-checker-test-strategy.md`, section 12): `make py-coverage` (the vendored `covtrace`) must report 100 per cent of executable lines run by the suite, and `make py-branch` (the vendored `covtrace`) 100 per cent of the arcs of each `if`, `for` and `while`. Branch coverage shows that a path was walked, not that the outcome is right. The golden and unit tests judge the result. The two tools are the one vendored `covtrace`, shared by every flavour (Repository decision 004).

## 13. Test pyramid and release readiness

The checker is tested in layers, from the many small tests at the base to the few whole-system tests at the top. A level passes only when the levels beneath it pass.

```mermaid
flowchart BT
    U["Unit: one module at a time (139 tests)"] --> G["Rule: golden and per-rule tests (154)"]
    G --> I["Integration, plugin and release tools (124)"]
    I --> S["System: whole program (57)"]
    S --> R["Release acceptance: clean runner, by-hand validation"]
```

Beside the pyramid: the architecture tests (7) and the version test (1). In all, 482 tests.

| Level | What it proves | Where |
| --- | --- | --- |
| Unit | Each module does its job on small inputs; every error branch gives its message. | `test_parser*`, `test_shell`, `test_facts`, `test_sources`, `test_catalogue`, `test_rule_base`, `test_exits_deadline` |
| Rule (golden) | Each rule judges each clause: a pass sample passes, a fail sample fails. | `test_golden`, `test_make_clauses`, `test_clauses`, `test_struct`, `test_phase4_rules` to `test_phase7_rules`; `testdata/golden/` |
| Integration | The rules run together with the orchestrator, the verdict and the registry; the catalogue and the rule texts agree. | `test_orchestrator`, `test_verdict`, `test_registry`, `test_standard_docs`, `test_cli`, `test_plugin*`, `test_release*` |
| System | The whole program as a user runs it: encodings, limits, determinism, safety, the comfort corpus, the sample corpus, the built file | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_no_secret_in_output`, `test_comfort`, `test_corpus`, `test_docker_cross_check`, `test_build` |
| Architecture and quality gates | The layering holds. Line and branch coverage are 100 per cent. The standard's tables match the data. | `test_architecture`, `make py-coverage`, `make py-branch` and `make py-docs` |
| Validation (after the build) | The checker agrees with Docker on the overlapping rules and does not over-fire on real files. | by hand, section 5 and gap 2 |
| Release acceptance | The built file works on a clean machine with only the interpreter; the release is the one that was tested. | CI `clean` job; `docs/releasing.md` |

Before a release, `make py-release` must pass. It runs every level in order:

```mermaid
flowchart LR
    A["py-test"] --> B["py-branch"] --> C["py-run"] --> S["py-scripts"] --> D["py-build"] --> E["release-check"] --> F["plugin-build"]
```
 For version 1.0.0 the platform runs of gap 7, the validation on real files and the fix-wording check (gap 9) are deferred by Jon's decision of 29 November 2026, and Windows (gap 6) is out of scope; the clause lists (gap 1) are approved. The record is [Repository decision 005](../../../docs/decisions/005-version-1-0-0.md).

## References

- Bash test strategy: `bash/docs/design/bash-checker-test-strategy.md`
- Compose: `docker-compose/docs/design/compose-checker-test-strategy.md`
- Standard: `docker/docs/dockerfile-standard.md`
- Decisions: `docker/docs/decisions/`
- Corpus: `docker/corpus/` (`SOURCES.md`, `NOTES.md`, `FAILURES.md`)
- Solution design: [dockerfile-checker-solution-design.md](dockerfile-checker-solution-design.md)
- Delivery plan: [dockerfile-checker-delivery-plan.md](dockerfile-checker-delivery-plan.md)
