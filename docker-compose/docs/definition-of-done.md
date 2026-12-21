# Docker Compose checker: definition of done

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

Version 1.0.0 (release `compose-v1.0.0`, Compose standard version 1). Verified 29 November 2026. Owner and approver: Jon Belinfante.

## Objective

This document checks that the Compose checker delivers the **scope** that was expected, at the **quality** that was expected. It walks the [requirements](../../docs/prd-deterministic-standards-checker.md) (PRD v1.6: F1 to F11 and AC1 to AC22) and the levels of the [test strategy](design/compose-checker-test-strategy.md), and for each one gives the evidence, the command that re-checks it and the result. A line is **Met** only when the evidence exists and passes. Anything else is named in "Open items", with what would close it. The checker is done when every line is Met or Not applicable (with its reason), and the owner has accepted each open item in writing.

Re-check everything with `make py-release` from `docker-compose/` (about 10 seconds), then the commands named below.

## 1. Scope delivered

| Expected | Delivered | Evidence |
| --- | --- | --- |
| A Compose standard with rules grouped by family, each with an ID, principle, reason and fix | 43 rules in 9 families (STRUCT, LAYOUT, SERVICE, NETWORK, VOLUME, SECRET, CONFIG, NAMING, ENV), one class per rule, all in `composecheck/data/rules.json`; the tables of [compose-standard.md](compose-standard.md) are generated from it. The standard was approved by Jon on 28 November 2026. | `tests/test_registry.py`, `tests/test_standard.py`, `tests/test_standard_docs.py`; `make py-docs` leaves no diff |
| Every rule proved on examples | 219 clauses, each with a passing and a failing golden sample (244 sample files) | `tests/test_golden.py`, `tests/test_make_clauses.py`, `tests/test_clauses.py` |
| Whole files that conform | Reference Compose files (small, medium, large, an override and a production file, two components) pass all 43 rules | `tests/test_comfort.py`; `make py-run` |
| Schema validation without Docker | The Compose Specification schema, pinned, with the checker's own validator (STRUCT-002); the same failing paths as the official JSON Schema validator on 30 invalid files | `tests/test_schema.py`, `tests/test_reference.py`; `make py-reference` repeats the official run |
| Secrets managed as files | the SECRET family (eight rules): a sensitive variable points at `/run/secrets/…`; no value is printed back in any finding | `tests/test_secrets.py`, `tests/test_no_secret_in_output.py` |
| A command line and verdict contract | `check`, `rules`, `explain`, `version`; text and JSON; exit codes 0, 1, 2, 3; no configuration | `tests/test_cli.py`, `tests/test_verdict.py` |
| Safe on hostile input | A 5-second limit per file (exit 3, no verdict); anchors, aliases, merge keys and extra documents reported, never resolved | `tests/test_limits.py`, `tests/test_parser.py` |
| One file to ship, with a checksum | `composecheck.pyz` and its checksum, reproducible | `tests/test_build.py` |
| A Claude plugin | `compose-standard`: two skills and a wrapper that verifies the checker's checksum; no rules of its own | `tests/test_plugin.py`, `tests/test_plugin_skills.py` |
| A repeatable release | `make ship-release`, the release pack, the clean-runner rebuild | `tests/test_release_tools.py`; `.github/workflows/docker-compose-release.yml` |

## 2. Quality gates

| Gate | Required | Result (29 November 2026) | Command |
| --- | --- | --- | --- |
| The whole suite | Every test passes | 450 tests pass | `make py-test` |
| Line coverage of `composecheck/` | 100 per cent | 3,320 of 3,320 lines | `make py-branch` |
| Branch coverage of `composecheck/` | 100 per cent | 808 of 808 arcs | `make py-branch` |
| Comfort corpus | No findings | every reference file conforms | `make py-run` |
| Official validator agreement | The same failing paths on 30 invalid files | agrees | `make py-reference` |
| Code complexity | No function over 8 | 0 of 1,895 functions over 8 | `python3 tools/complexity.py` |
| Rule tables current | The standard matches the data | no diff | `make py-docs` |
| Reproducible build | The same bytes twice | identical | `make py-build` |
| Release gate | Every level, in order | passed for `compose-v1.0.0` | `make py-release` |

## 3. Requirements

Status: **Met** (automated), **N/A** (with the reason), **Open**.

### Functional requirements

| ID | Requirement | Evidence | Status |
| --- | --- | --- | --- |
| F1 | Accept declared input files (and the env file) | `tests/test_cli.py`, `tests/test_env_selection.py` | Met |
| F2 | Rules read a parsed tree, not text | Rules read the tree from the checker's own YAML parser; `tests/test_architecture.py` keeps the layering and bans other modules. Some rules use `re` on a value (a name, a reference), never on the file text. | Met, by review |
| F3 | A structured verdict and a human rendering of the same findings | `tests/test_verdict.py` | Met |
| F4 | No warning tier; unparseable input fails under its own rule | STRUCT-001 golden samples; `tests/test_parser.py` | Met |
| F5 | No inline waivers | `TheNoWaivers` in `tests/test_safety.py` | Met |
| F6 | Construct-level and file-level rules | the STRUCT, LAYOUT and construct families | Met |
| F7 | A file declares its own kind (`# compose-kind:` on line 1) | STRUCT-005 golden samples; `tests/test_cli.py` | Met |
| F8 | Checker and constitution version in every verdict | `tests/test_verdict.py` | Met |
| F9 | Never execute, source or evaluate input; `include:` and `extends:` not followed | `tests/test_safety.py` (the env file and include targets are not read) | Met |
| F10 | Each rule carries its ID, principle, reason and fix in the binary | `tests/test_registry.py`, `tests/test_standard_docs.py` | Met |
| F11 | An optional trail | not built for Compose in version 1 | N/A |

### Acceptance criteria

| ID | Criterion in brief | Evidence | Status |
| --- | --- | --- | --- |
| AC1 | Identical bytes on repeat, shuffled files, different working directory | `tests/test_determinism.py` | Met |
| AC2 | Unchanged by locale, folder, environment, host and time | `tests/test_determinism.py` | Met |
| AC3 | No network; no file outside the inputs; no writes | `tests/test_safety.py`; `tests/test_architecture.py` (no network or process module) | Met |
| AC4 | Line endings and encodings handled on purpose | `tests/test_encoding.py`, `tests/test_sources.py`, golden STRUCT-004 | Met |
| AC5 | Every rule has an ID, principle, reason and fix, and can be listed | `tests/test_registry.py`, `tests/test_cli.py` (`rules`, `explain`: 43 rules) | Met |
| AC6 | A passing and a failing case for every rule | `tests/test_golden.py` | Met |
| AC7 | Structure rules enforced; a missing element fails | golden `CMP-STRUCT-*` samples | Met |
| AC8 | No suppression from a file or the configuration | there is no configuration (decision 004); `TheNoWaivers` | Met |
| AC9 | Every finding complete, in two forms | `tests/test_verdict.py` | Met |
| AC10 | Versions in every verdict | `tests/test_verdict.py`, `tests/test_cli.py` | Met |
| AC11 | "conforms to standard X, version Y", no correctness claim | `tests/test_verdict.py` | Met |
| AC12 | Input is never run, interpolated, sourced or evaluated | `tests/test_safety.py` | Met |
| AC13 | The comfort corpus passes in full | `tests/test_comfort.py`; `make py-run` | Met |
| AC14 | The checker meets its own standard, or not applicable | Not applicable: the Compose spec is not a standard for Python | N/A |
| AC15 | Runs on a clean machine with only Python | `tests/test_build.py` (from another folder, `python3 -I`); the CI `clean` job | Met |
| AC16 | The plugin adds no rules and gives the same verdict as a hook | `tests/test_plugin.py`, `tests/test_plugin_skills.py` (the plugin carries the checker unchanged and verifies its checksum; every example the skills teach conforms), and compared byte for byte on 29 November 2026: the installed plugin's `bin/check.py` against the checker file of the GitHub Release run as `check --format json`, one run per folder of samples; the bundled checker is byte-identical to the release file. 279 sample files in 88 runs, 599 KB of output, no difference in output or exit code | Met, by hand |
| AC17 | A checksum a user can verify | `tests/test_build.py`; the release carries the checksum | Met |
| AC18 | A changed golden result needs a changelog entry | `tools/changelog_check.py`, run on every pull request by `changelog-check.yml` and tested in `tools/test_changelog_check.py` | Met |
| AC22 | The optional trail | not built for Compose in version 1 | N/A |
| PRD section 10 | A file over five seconds ends the run with exit 3 and no verdict | `tests/test_limits.py` | Met |

AC19, AC20 and AC21 belong to the Dockerfile checker.

### Product integrity checks (PRD section 17)

| Check | Required | Evidence | Result |
| --- | --- | --- | --- |
| Determinism violations | zero | AC1 and AC2 tests | zero |
| Network or out-of-scope file access | zero | AC3 tests | zero |
| Findings with no rule, principle or reason | zero | `tests/test_verdict.py` | zero |
| Comfort corpus pass rate | 100% | AC13 | 100% |
| A golden change with no changelog entry | zero | AC18 (the CI check) | zero, checked on every pull request |

## 4. The test strategy, level by level

| Level of the [test strategy](design/compose-checker-test-strategy.md) | Planned | Done |
| --- | --- | --- |
| Unit (section 13) | each module and every error branch | 100 per cent line and branch coverage; `test_parser`, `test_schema`, `test_interpolation`, `test_sources`, `test_definitions`, `test_names`, `test_branches_*` |
| Rule, golden (section 1) | every clause of 43 rules | 219 clauses, 244 sample files |
| Integration | the rules with the orchestrator, verdict and registry | `test_orchestrator`, `test_verdict`, `test_registry`, `test_standard`, `test_cli` |
| System | encodings, limits, determinism, safety, comfort corpus, the built file, the plugin | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_comfort`, `test_build`, `test_plugin` |
| Architecture and quality gates | layering; 100 per cent coverage; tables match the data | `test_architecture`, `make py-branch`, `make py-docs` |
| Reference | the validator agrees with the official one | `test_reference`, `make py-reference` |
| Release acceptance | the built file runs on a clean machine with only the interpreter | CI `clean` job; `make py-release` |

## 5. Open items and accepted gaps

| # | Item | What would close it |
| --- | --- | --- |
| 1 | **AC16 byte comparison** of the plugin route with a plain hook. | Closed on 29 November 2026: identical on every run (see AC16). |
| 2 | **Platforms.** CI runs Ubuntu and Python 3.9 only; macOS and Python 3.13 are not run regularly. Windows is out of scope, by Jon's decision of 29 November 2026. | One run on macOS and on Python 3.13 by hand or in a release job. |
| 3 | **Parser robustness.** | Closed on 29 November 2026: `tests/test_parser_fuzz.py` feeds the parser seeded random bytes, random pieces of YAML, mutated real files, every cut of a real file, and deep and long input (about 2,800 cases). Only a tree or a `ParseError` ever came out. |
| 4 | **Mutation check** (optional): breaking a rule on purpose to see the golden tests fail. | Not planned. |
| 5 | **The `compose-v1.0.0` plugin archive** was built before the standard was approved, so it probably carries the earlier "not yet approved" line (the repository text is approved). | Accepted by Jon on 29 November 2026; the next release carries the approved text. |
| 6 | **Plugin run live** in Claude Code. | Closed: done, as Jon confirmed on 29 November 2026. |
| 7 | **Branch coverage counts the arcs of each `if`, `for`, `while`, `try`** but not the parts of a boolean expression or the paths of an exception. | A tool that counts those would report differently. |

Items 2, 4 and 7 are deferred, not planned or accepted by Jon's decision of 29 November 2026 (see [Repository decision 005](../../docs/decisions/005-version-1-0-0.md)).

## 6. Sign-off

| | |
| --- | --- |
| Verified against | release `compose-v1.0.0`, 29 November 2026 |
| Result | every requirement is Met or Not applicable |
| Owner's decision on the open items | |
| Signed | Jon Belinfante, date: |
