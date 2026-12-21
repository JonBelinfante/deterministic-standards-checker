# Python checker: test strategy

<!-- toc -->

- [Overview](#overview)
- [1. Argument in six steps](#1-argument-in-six-steps)
- [2. Golden tests (the specification)](#2-golden-tests-the-specification)
- [3. Determinism tests](#3-determinism-tests)
- [4. Safety tests](#4-safety-tests)
- [5. Syntax tests (tests/test_syntax_*.py)](#5-syntax-tests-teststest_syntax_py)
- [6. The sample corpus as a test](#6-the-sample-corpus-as-a-test)
- [7. The checker's own source](#7-the-checkers-own-source)
- [8. Limits](#8-limits)
- [9. Requirement mapping](#9-requirement-mapping)
- [10. CI](#10-ci)
- [11. Known gaps](#11-known-gaps)
- [12. Coverage: lines and branches](#12-coverage-lines-and-branches)
- [13. Test pyramid and release readiness](#13-test-pyramid-and-release-readiness)
- [References](#references)

<!-- tocstop -->

Version 2.0, 5 December 2026. This describes the tests as built. It replaces version 1.0 of 30 November 2026, which was written before any code. Owner and approver: Jon Belinfante. On 8 December 2026 the suite held 1,128 tests, and coverage was 100 per cent of 1,296 branch arcs and 6,587 lines.

This strategy follows the Bash test strategy (`bash/docs/design/bash-checker-test-strategy.md`), the Compose test strategy (`docker-compose/docs/design/compose-checker-test-strategy.md`) and the Dockerfile test strategy (`docker/docs/design/dockerfile-checker-test-strategy.md`). The design is [python-checker-solution-design.md](python-checker-solution-design.md) and the rules are in [python-standard.md](../python-standard.md). Pass or fail only: there are no warnings in the tests.

## Overview

The tests prove six things.

1. Every rule judges correctly on examples.
2. The output is byte-identical on every run, on every supported interpreter and on both operating systems.
3. The checker never imports, runs or evaluates what it reads.
4. The syntax module reads a file as the standard requires, and rejects the three forms newer than 3.12 the same way on every interpreter.
5. The checker passes its own standard.
6. The sample corpus behaves as its record says.

Each rule has a passing and a failing sample for each clause of its text (acceptance criterion AC6). Test names and data use the rule identifiers of `pythoncheck/data/rules.json` (`PYT-DOC-001`); the standard writes them without the prefix (`DOC-001`).

## 1. Argument in six steps

1. The Product Requirements Document (PRD) says a file conforms only if no rule has a violation (section 11).
2. So the 189 rule results fully decide the verdict on a file.
3. Each rule's text is split into **clauses**: single, separately checkable statements, listed in `python/tools/clauses/`. There are 2,242.
4. Each clause names a **passing sample**, where the rule reports nothing, and a **failing sample**, where the rule reports the recorded lines and columns.
5. The whole-file verdict follows when two things hold: every clause is proved this way, and the rules are independent and all run on every file.
6. Whole-file tests then check the argument itself: the reference files conform, and the sample corpus and the checker's own source give the recorded results.

The weakest link is step 3, because a person decides what the clauses are (section 11, gap 1).

## 2. Golden tests (the specification)

```text
python/testdata/golden/PYT-DOC-001/
  clauses.txt               # clause identifier, text, passing sample, failing sample
  pass/documented.py
  pass/documented.expected  # empty: the rule reports nothing
  fail/a_function.py
  fail/a_function.expected  # one line:column for each finding of this rule
```

```mermaid
flowchart LR
    Src["tools/clauses/"] -->|"tools.make_clauses"| Man["testdata/golden/PYT-ID/clauses.txt"]
    Samples["pass/ and fail/: .py and .expected"] --> Man
    Src --> TC["test_clauses: every rule has clauses"]
    Samples --> TG["test_golden: line and column match .expected"]
    Man --> TG
    TG --> Both["the rule alone, and the same in a whole run"]
```

- A sample is a whole file, with its own `# python-kind:` declaration.
- The golden runner (`tests/test_golden.py`) judges the named rule alone. Other rules may report on a sample, so a passing sample does not mean a compliant file. The same test checks that a rule gives the same result in a whole run as it does alone.
- It fails on a missing `.expected` file, a passing sample that expects findings, a failing sample that expects none, and a folder that belongs to no rule.
- `tools/make_clauses.py` writes each `clauses.txt` from `tools/clauses/`. `tests/test_clauses.py` and `tests/test_make_clauses.py` check that every rule has clauses and that every named sample exists.
- A change to a golden result needs a changelog entry (AC18), checked on every pull request by `tools/changelog_check.py`.

The rules also have unit tests, one file for each family or topic (`tests/test_rules_*.py`).

## 3. Determinism tests

`tests/test_determinism.py` proves that repeat runs, shuffled file order, a file named twice, another working folder, another locale and environment, and another hash seed give the same bytes, in text and JavaScript Object Notation (JSON), and that a separate process gives what the command-line function gives.

Across interpreters:
- `tests/test_syntax_digest.py` compares the facts of the syntax module on each fixture with a recorded digest, on whichever Python runs the suite.
- The `compare` job of `python-test.yml` runs the corpus on Ubuntu and macOS with Python 3.12, 3.13 and 3.14, and fails unless all six verdicts are the same bytes.

```mermaid
flowchart LR
    C["corpus/"] --> M["6 cells: Ubuntu and macOS, each on 3.12, 3.13, 3.14"]
    M --> V["verdict.json from each cell"]
    V --> Cmp{"compare job: same bytes?"}
    Cmp -- yes --> OK["pass"]
    Cmp -- no --> Bad["fail (AC1)"]
```

## 4. Safety tests

| What is proved | Test |
| --- | --- |
| Nothing in a file is run, and an import is not followed (AC12, F9). | `test_safety.py` |
| No file is created, changed or deleted, only the named files are read, and there is no network use (AC3). | `test_safety.py` |
| A hostile literal pattern is compiled and never matched (Python decision 002). | `test_safety.py` |
| A suppression comment changes nothing, and every form of it is a finding (F5, AC8). | `test_safety.py` |
| No value is printed back, in any output or error message. A planted marker appears nowhere. | `test_no_secret_in_output.py`, `test_cli.py` |
| A byte-order mark, a carriage return, a null byte, invalid UTF-8, a missing final newline and an empty file give a verdict (AC4). | `test_encoding.py` |
| A missing file, a file outside the root and a root that is not a folder give exit 2 and no verdict. | `test_cli.py`, `test_sources.py` |
| The layering holds, with no banned call, and only the allowed modules read files or import `re`. | `test_architecture.py` |

## 5. Syntax tests (`tests/test_syntax_*.py`)

| File | What it proves |
| --- | --- |
| `test_syntax_decode` | Bytes become text, and each fault of the bytes is recorded. |
| `test_syntax_kind` | The declaration is read from its allowed place and nowhere else (AC23). |
| `test_syntax_tokens` | Tokens and character columns. |
| `test_syntax_newer` | The three newer forms are found from the tokens, and near-misses are not (AC24). |
| `test_syntax_tree` | The tree, the limits and the named errors. |
| `test_syntax_parse` | The one entry point and the state of each kind of file. |
| `test_syntax_errors` | The named errors. |
| `test_syntax_random` | Seeded random input gives a result and never an exception. |
| `test_syntax_digest` | The same facts on every interpreter (AC1). |

## 6. The sample corpus as a test

The corpus is in `python/corpus/`: 269 files, in five sets. `tools/make_corpus.py` runs the checker on them and writes `expected.json` and `manifest.md`. `tests/test_corpus.py` compares.

| Set | Files | Must |
| --- | --- | --- |
| `good` | 24 | Pass every rule (AC13). Eight each of scripts, libraries and tests. |
| `near-miss` | 40 | Pass every rule. Each names a rule that it guards against firing too often. |
| `failures` | 189 | One for each rule, which it breaks. 45 of them also break other rules. |
| `poor` | 8 | Fail. |
| `legacy` | 8 | Fail. |

The test also fails if the record or the manifest on disk is not what the tool writes. The record is what the checker gives now, so a change to it must be read before it is committed.

```mermaid
flowchart LR
    C["corpus/: 269 files in five sets"] -->|"make py-corpus"| Rec["expected.json and manifest.md"]
    C --> T["test_corpus"]
    Rec --> T
    T --> Q["record matches the checker; each set behaves as the table says"]
```

Four reference files in `testdata/comfort/` must conform (`test_comfort.py`, `make py-run`), and their verdict is recorded in `expected.json`.

## 7. The checker's own source

`tests/test_own_standard.py` runs every rule on `pythoncheck/`, `tools/` and `tests/` and compares the findings with `testdata/own_standard_baseline.json`, which is empty (AC14). The fixtures are not judged. A rule that the checker's own code cannot meet goes to Jon. It is never answered with a suppression.

## 8. Limits

`tests/test_limits.py` and `tests/test_syntax_tree.py` cover the limits of the checker (design, section 5). A file within a limit is judged, and a file past it fails STRUCT-001 at the token that passes it. A file of 3,000 lines is judged. A file that takes more than five seconds gives exit 3 and no verdict. The tests set the clock themselves.

## 9. Requirement mapping

| Requirement | What it says | Test or check |
| --- | --- | --- |
| AC1 | Deterministic across runs, file order, interpreters and operating systems. | `test_determinism`, `test_syntax_digest`, the CI `compare` job |
| AC2 | Locale, working directory and environment do not change the output. | `test_determinism` |
| AC3 | No network, no files outside inputs, no writes. | `test_safety`, `test_architecture` |
| AC4 | Line endings and encodings are handled. | `test_encoding`, `test_sources`, `test_syntax_decode`, golden LAY-001 and LAY-002 |
| AC5 | Rules live in the binary, with no configuration. | `test_catalogue`, `test_standard_docs`, `test_cli` (no option names a rule or a limit) |
| AC6 | Every rule has a passing and a failing golden case. | `test_golden`, `test_clauses`, `test_make_clauses` |
| AC7 | Structure rules are enforced. | Golden `PYT-STRUCT-*` samples |
| AC8 | No suppression. | `test_safety`, `test_cli` |
| AC9 | Verdict fields in text and JSON. | `test_verdict` |
| AC10 | Checker and constitution version in every verdict. | `test_verdict`, `test_cli` |
| AC11 | "Conforms to standard X, version Y". No correctness claim. | `test_verdict` |
| AC12 | Never executes, imports or evaluates input. | `test_safety`, `test_architecture` |
| AC13 | The reference files and the good corpus pass. | `test_comfort`, `test_corpus`, `make py-run` |
| AC14 | The checker meets its own standard. | `test_own_standard` |
| AC15 | Runs on a clean machine with only Python 3.12 or later. | `test_build`, the CI `clean` job |
| AC16 | The plugin adds no rules and gives the same verdict. | `test_plugin`, `test_plugin_skills`, `test_plugin_install` |
| AC17 | A checksum a user can verify. | `test_build`, `test_plugin` |
| AC18 | A changed golden result needs a changelog entry. | `tools/changelog_check.py`, on every pull request |
| AC19 to AC21 | Dockerfile only. | Not applicable |
| AC22 | The optional trail. | Not applicable to version 1 |
| AC23 | A file declares its own profile, and the checker never infers it. | Golden STRUCT-009, `test_syntax_kind` |
| AC24 | Newer syntax fails the same way on every interpreter. | `test_syntax_newer`, `test_syntax_digest`, the CI `compare` job |
| F2 | Rules parse and do not search text. | `test_architecture` (only `regex` imports `re`) |
| F9 | Never follows referenced files. | `test_safety` |
| F10 | Rule text comes from data. | `test_standard`, `test_standard_docs`, `test_registry` |
| (coverage) | Line and branch coverage of 100 per cent, of the package and of `tools/fixer`. | `make py-branch`, `make py-fixer-branch` |

## 10. CI

`.github/workflows/python-test.yml` runs on pull requests and on pushes to `main` when `python/`, `vendor/` or the workflow changes, and by hand.

1. Job `test` runs on Ubuntu and macOS, each with Python 3.12, 3.13 and 3.14: install the pinned black (for the fixer tests), `make py-test`, the verdict on the corpus, and its upload. On Ubuntu with 3.12 only, it also runs `make py-complexity`, `make py-run`, `make py-docs` followed by `git diff --exit-code`, and `make py-build` twice with the checksum compared.
2. Job `compare` fails unless the six verdicts are the same bytes.
3. Job `clean` runs on a fresh runner with no Python setup step. It checks the checksum and runs the built file with `python3 -I` on the reference files.

```mermaid
flowchart LR
    subgraph test["Job test: 6 cells"]
        direction LR
        A["py-test and corpus verdict, every cell"]
        G["Ubuntu 3.12 only: py-complexity, py-run, py-docs, py-build twice"]
    end
    A --> Cmp["Job compare"]
    G --> Cl["Job clean: checksum, python3 -I on the reference files"]
```

This workflow does not run coverage. The release workflow, `python-release.yml`, runs `make py-branch` and `make py-fixer-branch` on a `python-v*.*.*` tag, rebuilds and compares the checksum.

## 11. Known gaps

These are stated so that the claim "validated" is not larger than the evidence.

1. **The clause lists were written by whoever wrote the tests.** A missing clause is a missing test.
2. **The corpus is authored.** We wrote all of it, so it carries our biases. Validation on real public files, with the source, commit and licence recorded, is still to do (delivery plan, D-2).
3. **Some rules have thin evidence from real code.** The proxy test (`python-standard-proxy-test.md`) found no application samples for SEC-007 and DYN-006.
4. **The position of a syntax error.** It is reported at line 1, column 1, because the position differs between interpreters (Python decision 005).
5. **Future interpreters.** The list of newer forms is complete for Python 3.14. Until a release of the checker follows a new Python, a file with new grammar may get a different verdict on it.
6. **Platforms.** CI covers Ubuntu and macOS. Windows is not covered.
7. **Fix wording is not machine-checked** against what the rule accepts.

## 12. Coverage: lines and branches

`make py-branch` runs the suite once under the vendored `covtrace` (Repository decision 004), in four worker processes, and requires 100 per cent of executable lines and of branch arcs. `make py-coverage` reports lines only. Coverage shows that a path was walked, not that the result is right. The golden and unit tests judge the result.

## 13. Test pyramid and release readiness

```mermaid
flowchart BT
    U["Unit: modules and rule families (814 tests)"] --> G["Rule, golden (20)"]
    G --> I["Integration (117)"]
    I --> S["System (58)"]
    S --> D["Delivery: single file, release tools, plugin (96)"]
```

Beside the pyramid: the own-standard tests (9) and the architecture tests (14). The fixers in `tools/fixer/` have their own tests (80, in `tests/fixer/`). In all, 1,208 tests.

| Level | What it proves | Where |
| --- | --- | --- |
| Unit | Each module does its job on small inputs. | `test_syntax_*`, `test_names`, `test_imports`, `test_publicity`, `test_complexity`, `test_scopes`, `test_scope_queries`, `test_sensitive`, `test_literals`, `test_regex`, `test_sources`, `test_catalogue`, `test_deadline`, `test_exits`, `test_version`, `test_rules_*` |
| Rule (golden) | Each rule judges each clause. | `test_golden`, `test_clauses`, `test_make_clauses`, `testdata/golden/` |
| Integration | The rules run together, and the data and the texts agree. | `test_orchestrator`, `test_verdict`, `test_registry`, `test_standard`, `test_standard_docs`, `test_cli` |
| System | The whole program as a user runs it. | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_no_secret_in_output`, `test_comfort`, `test_corpus` |
| Delivery | The single file, the release tools and the plugin. | `test_build`, `test_release_tools`, `test_release_run`, `test_plugin`, `test_plugin_install`, `test_plugin_skills` |
| Own standard | The checker passes the Python standard. | `test_own_standard` |
| Architecture and quality gates | The layering holds, complexity is at most 8, coverage is 100 per cent. | `test_architecture`, `make py-complexity`, `make py-branch` |

Before a release, `make py-release` must pass: `py-test`, `py-branch`, `py-fixer-branch`, `py-complexity`, `py-run`, `py-build`, `release-check`, `plugin-build`, then a check that the standard's tables and the corpus record are unchanged.

```mermaid
flowchart LR
    A["py-test"] --> B["py-branch"] --> B2["py-fixer-branch"] --> C["py-complexity"] --> D["py-run"] --> E["py-build"] --> F["release-check"] --> G["plugin-build"] --> H["standard_docs --check"] --> I["make_corpus --check"]
```

## References

- Design: [python-checker-solution-design.md](python-checker-solution-design.md)
- Standard: [python-standard.md](../python-standard.md)
- Decisions: `python/docs/decisions/` and [python-standard-decisions.md](python-standard-decisions.md)
- Proxy rule test: [python-standard-proxy-test.md](python-standard-proxy-test.md)
- Bash test strategy: `bash/docs/design/bash-checker-test-strategy.md`
- Compose test strategy: `docker-compose/docs/design/compose-checker-test-strategy.md`
- Dockerfile test strategy: `docker/docs/design/dockerfile-checker-test-strategy.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
