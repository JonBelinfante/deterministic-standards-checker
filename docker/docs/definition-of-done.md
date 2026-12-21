# Dockerfile checker: definition of done

<!-- toc -->

- [Objective](#objective)
- [1. Scope delivered](#1-scope-delivered)
- [2. Quality gates](#2-quality-gates)
- [3. Requirements](#3-requirements)
  - [Functional requirements](#functional-requirements)
  - [Acceptance criteria](#acceptance-criteria)
  - [Product integrity checks (PRD section 17)](#product-integrity-checks-prd-section-17)
- [4. The test strategy, level by level](#4-the-test-strategy-level-by-level)
- [5. Open items and accepted gaps](#5-open-items-and-accepted-gaps)
- [6. Sign-off](#6-sign-off)

<!-- tocstop -->

Version 1.0.0 (release `dockerfile-v1.0.0`, Dockerfile standard version 1, Linux images). Verified 29 November 2026. Owner and approver: Jon Belinfante.

## Objective

This document checks that the Dockerfile checker delivers the **scope** that was expected, at the **quality** that was expected. It walks the [requirements](../../docs/prd-deterministic-standards-checker.md) (PRD v1.6: F1 to F11 and AC1 to AC22) and the levels of the [test strategy](design/dockerfile-checker-test-strategy.md), and for each one gives the evidence, the command that re-checks it and the result. A line is **Met** only when the evidence exists and passes. Anything else is named in "Open items", with what would close it. The checker is done when every line is Met or Not applicable (with its reason), and the owner has accepted each open item in writing.

Re-check everything with `make py-release` from `docker/` (about 15 seconds), then the commands named below.

## 1. Scope delivered

| Expected | Delivered | Evidence |
| --- | --- | --- |
| A Dockerfile standard with rules grouped by family, each with an ID, principle, reason and fix | 52 rules in fifteen families, one class per rule, all in `dockerfilecheck/data/rules.json`; the tables of [dockerfile-standard.md](dockerfile-standard.md) are generated from it. Approved by Jon on 21 November 2026. | `tests/test_catalogue.py`, `tests/test_registry.py`, `tests/test_standard_docs.py`; `make py-docs` leaves no diff |
| Every rule proved on examples | 223 clauses, each with a passing and a failing golden sample | `tests/test_golden.py`, `tests/test_make_clauses.py`, `tests/test_clauses.py` |
| Whole files that conform | Four reference Dockerfiles (small, medium, large, and a Bash runner) pass all 52 rules | `tests/test_comfort.py`; `make py-run` |
| The standard agrees with a body of real shapes | 132 sample Dockerfiles behave as their recorded manifest says (good, poor, single-defect, near-miss and legacy-style) | `tests/test_corpus.py` (`corpus/expected.json`, `corpus/FAILURES.md`) |
| Agreement with Docker where the rules overlap | `docker buildx build --check` cross-check over 136 files, the agreement and each difference recorded | `docs/design/dockerfile-checker-docker-cross-check.md`, `tests/test_docker_cross_check.py` |
| Embedded shell judged by the standard's own rules | A `RUN` holds simple shell only (at most five commands; no branches, loops, functions, here-documents or `eval`; a pipe only under `pipefail`); the call to a script is judged, never its contents | golden RUN-001 to RUN-009; `tests/test_shell.py` |
| A Dockerfile parser | Continuations, parser directives, here-documents, exec and shell form, `ONBUILD`, `SHELL`; BuildKit syntax read | `tests/test_parser.py`, `tests/test_parser_corpus.py` (random input raises only `ParseError`) |
| Linux judged, Windows reported | A Windows file fails STRUCT-007 as unsupported; the generic rules still apply | `tests/test_orchestrator.py`, `tests/test_golden.py` |
| Secrets never echoed | No secret value is printed back in any output | `tests/test_no_secret_in_output.py` |
| A command line and verdict contract | `check`, `rules`, `explain`, `version`; text and JSON; exit codes 0, 1, 2, 3; no configuration | `tests/test_cli.py`, `tests/test_verdict.py` |
| One file to ship, with a checksum | `dockerfilecheck.pyz` and its checksum, reproducible | `tests/test_build.py` |
| A Claude plugin | `dockerfile-standard`: two skills and a wrapper that verifies the checker's checksum; no rules of its own | `tests/test_plugin.py`, `tests/test_plugin_skills.py` |
| A repeatable release | `make ship-release`, the release pack, the clean-runner rebuild | `tests/test_release_tools.py`; `.github/workflows/dockerfile-release.yml` |

## 2. Quality gates

| Gate | Required | Result (29 November 2026) | Command |
| --- | --- | --- | --- |
| The whole suite | Every test passes | 482 tests pass | `make py-test` |
| Line coverage of `dockerfilecheck/` | 100 per cent | 3,212 of 3,212 lines | `make py-branch` |
| Branch coverage of `dockerfilecheck/` | 100 per cent | 618 of 618 arcs | `make py-branch` |
| Comfort corpus | No findings | all four conform | `make py-run` |
| Sample corpus | Matches its manifest | 132 files as recorded | `tests/test_corpus.py` |
| Corpus scripts | The Bash checker passes the scripts the corpus copies in | pass | `make py-scripts` |
| Code complexity | No function over 8 | 0 of 1,895 functions over 8 | `python3 tools/complexity.py` |
| Rule tables current | The standard matches the data | no diff | `make py-docs` |
| Reproducible build | The same bytes twice | identical | `make py-build` |
| Release gate | Every level, in order | passed for `dockerfile-v1.0.0` | `make py-release` |

## 3. Requirements

Status: **Met** (automated), **N/A** (with the reason), **Open**.

### Functional requirements

| ID | Requirement | Evidence | Status |
| --- | --- | --- | --- |
| F1 | Accept declared input files | `tests/test_cli.py`, `tests/test_sources.py` | Met |
| F2 | Rules read a parsed tree, not text | `tests/test_architecture.py` bans `re` in `rules/` | Met |
| F3 | A structured verdict and a human rendering of the same findings | `tests/test_verdict.py` | Met |
| F4 | No warning tier; unparseable input fails under its own rule | `tests/test_struct.py`, `tests/test_parser.py` | Met |
| F5 | No inline waivers | `TheNoWaivers` in `tests/test_safety.py` (`# check=skip=` is read and never honoured) | Met |
| F6 | Construct-level and file-level rules | the STRUCT, STAGE and construct families | Met |
| F7 | A file declares its own kind | not applicable: a Dockerfile is judged as a Dockerfile; the caller chooses the file | N/A |
| F8 | Checker and constitution version in every verdict | `tests/test_verdict.py` | Met |
| F9 | Never execute, build, source or fetch input | `tests/test_safety.py`; the checker never opens a script a `RUN` calls | Met |
| F10 | Each rule carries its ID, principle, reason and fix in the binary | `tests/test_registry.py`, `tests/test_standard_docs.py` | Met |
| F11 | An optional trail | not built for Dockerfile in version 1 | N/A |

### Acceptance criteria

| ID | Criterion in brief | Evidence | Status |
| --- | --- | --- | --- |
| AC1 | Identical bytes on repeat, shuffled files, different working directory | `tests/test_determinism.py` | Met |
| AC2 | Unchanged by locale, folder, environment, host and time | `tests/test_determinism.py` | Met |
| AC3 | No network; no file outside the inputs; no writes | `tests/test_safety.py`; `tests/test_architecture.py` | Met |
| AC4 | Line endings and encodings handled on purpose | `tests/test_encoding.py`, `tests/test_sources.py`, golden STRUCT-002 | Met |
| AC5 | Every rule has an ID, principle, reason and fix, and can be listed | `tests/test_catalogue.py`, `tests/test_cli.py` | Met |
| AC6 | A passing and a failing case for every rule | `tests/test_golden.py` | Met |
| AC7 | Structure rules enforced | golden `DKF-STRUCT-*`, `DKF-STAGE-*`, `DKF-USER-*` samples | Met |
| AC8 | No suppression | `TheNoWaivers`; no option names a rule (decision 004) | Met |
| AC9 | Every finding complete, in two forms | `tests/test_verdict.py` | Met |
| AC10 | Versions in every verdict | `tests/test_verdict.py`, `tests/test_cli.py` | Met |
| AC11 | "conforms to standard X, version Y", no correctness claim | `tests/test_verdict.py` | Met |
| AC12 | Input is never run, built or fetched | `tests/test_safety.py` | Met |
| (security) | No secret value is printed back | `tests/test_no_secret_in_output.py` | Met |
| AC13 | The comfort corpus passes in full | `tests/test_comfort.py`, `tests/test_corpus.py`; `make py-run` | Met |
| AC14 | The checker meets its own standard, or not applicable | Not applicable: Python is outside the Dockerfile standard | N/A |
| AC15 | Runs on a clean machine with only Python | `tests/test_build.py`; the CI `clean` job | Met |
| AC16 | The plugin adds no rules and gives the same verdict as a hook | `tests/test_plugin.py`, `tests/test_plugin_skills.py` (the plugin carries the checker unchanged and verifies its checksum; every example the skills teach conforms to all 52 rules), and compared byte for byte on 29 November 2026: the installed plugin's `bin/check.py` against the checker file of the GitHub Release run as `check --format json`, one run per folder of samples; the bundled checker is byte-identical to the release file. 524 sample files in 109 runs, 1.2 MB of output, no difference in output or exit code | Met, by hand |
| AC17 | A checksum a user can verify | `tests/test_build.py` | Met |
| AC18 | A changed golden result needs a changelog entry | `tools/changelog_check.py`, run on every pull request by `changelog-check.yml` and tested in `tools/test_changelog_check.py` | Met |
| AC19 | A `RUN` beyond the simple limits is reported and the fix points to a script; the call to a script is judged, its contents never | golden RUN-001 to RUN-009; `tests/test_corpus.py`; the checker never opens a script | Met |
| AC20 | No nested location | no finding has one (`tests/test_verdict.py`) | N/A under decision 002 |
| AC21 | A comfort corpus of everyday Dockerfiles passes, including a pinned install with cleanup | `tests/test_comfort.py`, `tests/test_corpus.py` | Met |
| AC22 | The optional trail | not built for Dockerfile in version 1 | N/A |
| Decision 006 | Rules by target | `tests/test_golden.py` (target per rule), `tests/test_orchestrator.py` (a Windows file gets the generic rules only) | Met |

### Product integrity checks (PRD section 17)

| Check | Required | Evidence | Result |
| --- | --- | --- | --- |
| Determinism violations | zero | AC1 and AC2 tests | zero |
| Network or out-of-scope file access | zero | AC3 tests | zero |
| Findings with no rule, principle or reason | zero | `tests/test_verdict.py` | zero |
| Comfort corpus pass rate | 100% | AC13 and AC21 | 100% |
| A golden change with no changelog entry | zero | AC18 (the CI check) | zero, checked on every pull request |

## 4. The test strategy, level by level

| Level of the [test strategy](design/dockerfile-checker-test-strategy.md) | Planned | Done |
| --- | --- | --- |
| Unit (section 13) | each module and every error branch | 100 per cent line and branch coverage; `test_parser*`, `test_shell`, `test_facts`, `test_sources`, `test_catalogue` |
| Rule, golden (section 2) | every clause of 52 rules | 223 clauses with a passing and a failing sample |
| Integration | the rules with the orchestrator, verdict and registry | `test_orchestrator`, `test_verdict`, `test_registry`, `test_cli` |
| System | encodings, limits, determinism, safety, the comfort and sample corpora, the built file | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_comfort`, `test_corpus`, `test_build` |
| Architecture and quality gates | layering; 100 per cent coverage; tables match the data | `test_architecture`, `make py-branch`, `make py-docs` |
| Validation (section 5 and gap 2) | the checker agrees with Docker and does not over-fire on real files | the Docker cross-check is done; validation on real public Dockerfiles is not |
| Release acceptance | the built file runs on a clean machine with only the interpreter | CI `clean` job; `make py-release` |

## 5. Open items and accepted gaps

| # | Item | What would close it |
| --- | --- | --- |
| 1 | **Validation on real public Dockerfiles** (step P10-2). The 132-file corpus is authored, so it carries its authors' biases. | Run the finished checker over real files, with each source, commit and licence recorded, and review each finding for a false positive or a miss. A rule change that follows needs Jon's approval. |
| 2 | **AC16 byte comparison** of the plugin route with a plain hook. | Closed on 29 November 2026: identical on every run (see AC16). |
| 3 | **Platforms.** CI runs Ubuntu and Python 3.9 only. Windows is out of scope, by Jon's decision of 29 November 2026. | One run on macOS and on Python 3.13. |
| 4 | **Windows images** are not judged in version 1 (decision 006). | Out of scope by Jon's decision of 29 November 2026: no Windows profile is planned. |
| 5 | **Clause lists** (223 clauses, `tools/clauses/`) were written by the test author. | Closed: approved by Jon on 29 November 2026. |
| 6 | **Fix wording** is not checked against the standard by machine. | Tried on 29 November 2026 and not built as a test: only 26 of 52 Dockerfile fix texts contain code, and most snippets are single instructions or values (`WORKDIR`, `python:3.12.4-slim-bookworm`) that need a hand-written context. The worked examples that the skills teach are already tested to conform to all 52 rules. A curated list of snippets with their context would make it a real check. |
| 7 | **Mutation check** (optional). | Not planned. |
| 8 | **Plugin run live** in Claude Code. | Closed: done, as Jon confirmed on 29 November 2026. |
| 9 | **A pipe written inside a quoted string is not counted** by RUN-009 (the rule is name-and-keyword based). | Accepted as a limit of the rule. |
| 10 | **Does `SHELL` reset at each `FROM`?** (PRD section 19, question 2) | Closed on 29 November 2026 by a real build (Docker 29.9.2): it does not carry across a `FROM` of another image, and a stage built from an earlier stage inherits it, as `effective_shell` models. Record: `docs/design/dockerfile-checker-docker-cross-check.md`. |

Items 1, 3, 6, 7 and 9 are deferred, not planned or accepted by Jon's decision of 29 November 2026 (see [Repository decision 005](../../docs/decisions/005-version-1-0-0.md)).

## 6. Sign-off

| | |
| --- | --- |
| Verified against | release `dockerfile-v1.0.0`, 29 November 2026 |
| Result | every requirement is Met or Not applicable; validation on real files (open item 1) is the one step of the plan not done |
| Owner's decision on the open items | |
| Signed | Jon Belinfante, date: |
