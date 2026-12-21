# Bash checker: definition of done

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

Release 1.2.0 (Bash standard version 9), 10 December 2026. Numbers re-run on 10 December 2026. The AC16 comparison was repeated on 10 December 2026 and the clean-runner build of `v1.2.0` (`release.yml`) passed. Owner and approver: Jon Belinfante.

## Objective

This document checks that the Bash checker delivers the **scope** that was expected, at the **quality** that was expected. It does that by walking the [requirements](../../docs/prd-deterministic-standards-checker.md) (PRD v1.6: F1 to F11 and AC1 to AC22) and the levels of the [test strategy](design/bash-checker-test-strategy.md), and for each one giving the evidence, the command that re-checks it and the result. A line is **Met** only when the evidence exists and passes. Anything else is named in "Open items", with what would close it. The checker is done when every line is Met or Not applicable (with its reason), and the owner has accepted each open item in writing.

Re-check everything with `make py-release` from `bash/` (about 4 minutes), then the commands named below.

## 1. Scope delivered

| Expected | Delivered | Evidence |
| --- | --- | --- |
| A Bash standard with rules grouped by family, each with an ID, principle, reason and fix | 177 rules in 30 families, one class per rule, all in `bashcheck/data/rules.json`; the tables of [bash-standard.md](bash-standard.md) are generated from it | `tests/test_catalogue.py`, `tests/test_registry.py`, `tests/test_standard_docs.py`; `make py-docs` leaves no diff |
| Every rule proved on examples | 1,355 clauses, each with a passing and a failing golden sample (1,465 sample scripts) | `tests/test_golden.py`, `tests/test_clauses.py` |
| Whole scripts that conform | Six reference scripts (one interactive) and the libraries `runtime.sh` and `interactive.sh` pass all 177 rules | `make py-run` reports "rules checked 177 of 177" and every script conforming |
| Awkward real-world shapes | Six sets of hand-written awkward files with reviewed verdicts | `tests/test_snapshots.py` (`tools/snapshot.py` refreshes them) |
| A command line and verdict contract | `check`, `rules`, `explain`, `version`; text and JSON; exit codes 0, 1, 2, 3; optional `--trail FILE` | `tests/test_cli.py`, `tests/test_verdict.py`, `tests/test_trail.py` |
| Safe on hostile input | A 5-second limit per file (exit 3, no verdict) and a nesting limit of 64 (fails under PRS-001) | `tests/test_limits.py` |
| One file to ship, with a checksum | `bashcheck.pyz` and `bashcheck.pyz.sha256`, reproducible | `tests/test_build.py`; `make py-build` twice gives the same bytes |
| A Claude plugin | `bash-standard`: two skills, an optional hook, the checker built in and pinned by digest; no rules of its own | `tests/test_plugin.py` |
| A repeatable release | `make ship-release`, the release pack, the clean-runner rebuild | `tests/test_release_tools.py`, `tests/test_release_pack.py`, `tests/test_bump_version.py`; `.github/workflows/release.yml` |
| The standard's own library | `runtime.sh` with a run log and signal handling; `use_runtime.py` converts scripts | `tests/test_runtime_library.py`, `tests/test_runtime_signals.py`, `tests/test_use_runtime.py` |

## 2. Quality gates

| Gate | Required | Result (10 December 2026) | Command |
| --- | --- | --- | --- |
| The whole suite | Every test passes, none skipped by the product's state | 1,625 tests pass | `make py-test` |
| Line coverage of `bashcheck/` | 100 per cent | 12,032 of 12,032 lines | `make py-branch` |
| Branch coverage of `bashcheck/` | 100 per cent | 3,083 of 3,083 arcs | `make py-branch` |
| Comfort corpus | No findings | 177 of 177 rules checked, every script conforms | `make py-run` |
| Verdict unchanged by a refactor | Byte-identical JSON on every sample | 1,445 sample files identical across the refactor of 27 to 28 November | `tools/refactor_check.py` |
| Code complexity | No function over 8 | 0 of 2,304 functions over 8 | `python3 tools/complexity.py` |
| Rule tables current | The standard matches the data | no diff | `make py-docs` |
| Reproducible build | The same bytes twice | identical | `make py-build` |
| Documents current | Counts and versions in the documents are right | pass | `tests/test_docs_current.py`, `make versions` |
| Release gate | Every level, in order | passed for `v1.1.0` | `make py-release` |
| An internal error is never a verdict | A rule that raises leaves `incomplete`, exit 3, no trail, and the other rules still run (AC9, F4) | pass | `tests/test_orchestrator.py`, `tests/test_cli.py`, `tests/test_trail.py` (decision 028) |
| The crash sweep | Every rule runs on every ordered pair of 37 statement kinds in three places without an internal error (F4, AC12) | pass | `tests/test_crash_sweep.py` |
| Temporary files are cleaned up | The rules on `CLEANUP_PATHS` and `mktemp` hold, and the sample that leaks fails (P1) | pass | `tests/test_temporary_cleanup.py` (decision 029) |
| Interactive scripts | The interactive reference script and library pass; each INT and LIB-006/007 clause has its samples (F7, AC13) | pass | `tests/test_golden.py`, `tests/rules/test_interactive.py`, `make py-run` (decision 030) |
| Report layout is stable | The text groups findings by principle, P1 first; the same bytes on every run; the JSON is unchanged (AC1, AC9) | pass | `tests/test_verdict.py`, `tests/test_determinism.py` (decision 031) |

## 3. Requirements

Status: **Met** (automated), **Met, by hand** (a documented check run by a person), **N/A** (with the reason), **Open**.

### Functional requirements

| ID | Requirement | Evidence | Status |
| --- | --- | --- | --- |
| F1 | Accept declared input files and a configuration | `tests/test_cli.py`, `tests/test_config.py` | Met |
| F2 | Rules read a syntax tree, not text | the parser in `bashcheck/outline/`; `tests/test_architecture.py` and `tests/test_architecture_determinism.py` keep rules pure (no file, clock, environment or other rule) but allows `re`, so text patterns are limited to the stated exceptions (layout, comments, byte-level input) by review | Met, by review |
| F3 | A structured verdict and a human rendering of the same findings | `tests/test_verdict.py`, `tests/test_cli.py` | Met |
| F4 | No warning tier; unparseable input fails under its own rule | `tests/test_parse_cases.py`, `tests/test_gaps_inputs.py` (PRS-001) | Met |
| F5 | No inline waivers | `TheNoWaivers` in `tests/test_safety.py` (a disable comment, before or after the line, does not hide a finding) | Met |
| F6 | Construct-level and file-level rules | rules in the families HDR, STX, TIR, REQ (structure) and the construct families | Met |
| F7 | A file declares its own kind | `# script-kind:` rules (HDR); `tests/test_foundations.py` | Met |
| F8 | Checker and constitution version in every verdict | `tests/test_verdict.py` | Met |
| F9 | Never execute, source or evaluate input | `tests/test_safety.py` | Met |
| F10 | Each rule carries its ID, principle, reason and fix in the binary | `tests/test_catalogue.py` | Met |
| F11 | An optional trail, written only to the file the caller names | `tests/test_trail.py`, `tests/test_trail_*.py` | Met |

### Acceptance criteria

| ID | Criterion in brief | Evidence | Status |
| --- | --- | --- | --- |
| AC1 | Identical bytes on repeat, shuffled files, two systems and interpreters | `SameBytes` in `tests/test_determinism.py`; CI on Ubuntu and macOS with Python 3.9; the build compared twice | Met |
| AC2 | Unchanged by locale, folder, environment, host and time | `tests/test_determinism.py` | Met |
| AC3 | No network; no file outside the inputs and the one named trail file | `NothingIsRun` in `tests/test_safety.py`; `tests/test_architecture_determinism.py` bans the modules | Met |
| AC4 | Line endings and encodings handled on purpose | `tests/test_determinism.py` (`LineEndingsAndEncodings`), `tests/test_every_rule_input.py` | Met |
| AC5 | Every rule has an ID, principle, reason and fix, and can be listed | `tests/test_catalogue.py`, `tests/test_cli.py` (`rules`, `explain`) | Met |
| AC6 | A passing and a failing case for every rule | `tests/test_golden.py` | Met |
| AC7 | Construct and structure rules; a missing element fails | negative samples for HDR, STX, TIR, REQ | Met |
| AC8 | No suppression from a script or the configuration | `tests/test_config.py` (`rule = off`, `disable = …` refused), `TheNoWaivers` in `tests/test_safety.py` | Met |
| AC9 | Every finding complete, in two forms | `tests/test_golden.py` (`EveryFindingIsComplete…`), `tests/test_verdict.py` | Met |
| AC10 | Versions in every verdict | `tests/test_verdict.py` | Met |
| AC11 | "conforms to standard X, version Y", no correctness claim | `tests/test_verdict.py` | Met |
| AC12 | Input is never run, sourced or evaluated | `tests/test_safety.py` (scripts that would write or connect if run) | Met |
| AC13 | The comfort corpus passes in full | `tests/test_golden.py` (`ComfortCorpus`); `make py-run` | Met |
| AC14 | The checker meets its own standard, or not applicable | Not applicable: Python is outside the Bash standard | N/A |
| AC15 | Runs on a clean machine with only Python | the single file run in clean `python:3.9` and `python:3.13` containers (decision 013) | Met, by hand |
| AC16 | The plugin adds no rules and gives the same verdict as a hook | `tests/test_plugin.py` (the build, the digest, the wrapper's bytes against the command line, the hook), run live in Claude Code, and compared byte for byte on 29 November 2026 and again on 10 December 2026 (now one command, `make plugin-compare`, `tools/plugin_compare.py`): the plugin's `bin/check.py` against the checker file as `check --format json`, one run per folder of samples; the bundled checker is byte-identical to the checker file. On 10 December 2026 the plugin built from `main` was compared with the `v1.2.0` Release file: 357 folders, no difference in output or exit code (29 November 2026: 1,445 sample files in 344 runs, 26.7 MB of output) | Met, by hand |
| AC17 | A checksum a user can verify | `tests/test_build.py`; the release carries `bashcheck.pyz.sha256` | Met |
| AC18 | A changed golden result needs a changelog entry | `tools/changelog_check.py`, run on every pull request by `changelog-check.yml` and tested in `tools/test_changelog_check.py` | Met |
| AC22 | The optional trail has a record for every rule on every file and never changes the verdict | `tests/test_trail.py`, `tests/test_trail_*.py` | Met |
| Section 10 | A file over five seconds ends the run with exit 3 and no verdict | `tests/test_limits.py`; only `deadline.py` reads a clock | Met |
| Decision 016 | More than 64 levels of nesting fails under PRS-001, never a traceback | `tests/test_limits.py` | Met |

AC19, AC20 and AC21 belong to the Dockerfile checker.

### Product integrity checks (PRD section 17)

| Check | Required | Evidence | Result |
| --- | --- | --- | --- |
| Determinism violations | zero | AC1 and AC2 tests | zero |
| Network or out-of-scope file access | zero | AC3 tests | zero |
| Findings with no rule, principle or reason | zero | `EveryFindingIsComplete…` | zero |
| Comfort corpus pass rate | 100% | AC13 | 100% |
| A golden change with no changelog entry | zero | AC18 (the CI check) | zero, checked on every pull request |

## 4. The test strategy, level by level

| Level of the [test strategy](design/bash-checker-test-strategy.md) | Planned | Done |
| --- | --- | --- |
| Rule: a passing and a failing sample per clause (section 4) | every clause of 177 rules | 1,355 clauses, `test_golden`, `test_clauses` |
| Whole script, compliant and not (section 5) | reference scripts and awkward files | five scripts and `runtime.sh`; six snapshot sets |
| Acceptance criteria (section 6) | AC1 to AC18 and AC22 | the table above |
| Constitution (section 7) | rules cite principles; five tests for admitting a rule | `test_catalogue.py`, `test_registry.py`; the owner reviewed every rule's clause list in eight rounds |
| Limits, trail, names, runtime library, run log (section 8) | each with its own tests | `test_limits`, `test_trail` and `test_trail_*`, `test_names_and_effects`, `test_runtime_library`, `test_runtime_signals` |
| Architecture | layering and determinism by test | `test_architecture.py`, `test_architecture_determinism.py` |
| Release | build, plugin, release tools, clean-runner rebuild | `test_build`, `test_plugin`, `test_release_tools`; `release.yml` |

## 5. Open items and accepted gaps

These are stated so that "done" is not larger than the evidence. Each needs the owner's decision at sign-off: accept, or close.

| # | Item | What would close it |
| --- | --- | --- |
| 1 | **AC16 byte comparison** of the plugin route with a plain hook. | Closed on 29 November 2026 and repeated for `v1.2.0` on 10 December 2026: identical on every run (see AC16). |
| 2 | **Clean-runner rebuild of `v1.0.0`.** Done: `release.yml` run on 29 November 2026 on a clean runner passed (`gh workflow run release.yml -f tag=v1.0.0`). | Closed. |
| 3 | **Python versions.** Python 3.9 to 3.14 were run on one date; CI runs 3.9 on Ubuntu and macOS (it also ran 3.13 on the date of verification). Windows (Git Bash) is out of scope, by Jon's decision of 29 November 2026. | Re-run the matrix. |
| 4 | **AC18** | Closed on 29 November 2026: the changelog check runs in CI. |
| 5 | **The path of `release.yml` that creates a Release itself.** | Closed on 29 November 2026: run in a throwaway repository with no Release present, it created one with the same `bashcheck.pyz` checksum. It then made the title "1.0.0" and attached no `LICENSE` or `NOTICE`; the workflows of all three flavours now title the Release like `release.py` and attach both files. That change passes a syntax check and has not been run end to end. |
| 6 | **Fix wording** is not checked against the standard by machine. | Tried on 29 November 2026 and not built as a test: 123 of 170 Bash fix texts contain code, but most snippets are keywords or placeholders, and some show the wrong form on purpose. Of the 53 complete, recommended Bash snippets, put on one line of a conforming script, 41 drew findings, almost all for their context (an undefined variable, a command not listed in `Requires`, an unused variable, the position of a `source` or `trap`). A machine cannot tell these from a real conflict without a hand-written context for each snippet. The worked examples that the skills teach are already tested to conform. A curated list of snippets with their context would make it a real check. |
| 7 | **Growth with file size** is not tested beyond a 2,000-line file. | Time a file and the same file doubled. |
| 8 | **Few whole compliant scripts** (five). Generated scripts were declined. | The owner supplies more. |

Items 3, 6, 7 and 8 are deferred by Jon's decision of 29 November 2026 (see [Repository decision 005](../../docs/decisions/005-version-1-0-0.md)).

## 6. Sign-off

| | |
| --- | --- |
| Verified against | release `v1.2.0`, 10 December 2026 |
| Result | every requirement is Met or Not applicable |
| Owner's decision on the open items | |
| Signed | Jon Belinfante, date: 10 December 2026 (version 1.2.0) |
