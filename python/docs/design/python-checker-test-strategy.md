# Python checker: test strategy

<!-- toc -->

- [Overview](#overview)
- [1. Argument in six steps](#1-argument-in-six-steps)
- [2. Golden tests (the specification)](#2-golden-tests-the-specification)
- [3. Determinism tests](#3-determinism-tests)
- [4. Safety tests](#4-safety-tests)
- [5. Syntax tests (tests/test_syntax*.py)](#5-syntax-tests-teststest_syntaxpy)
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

Version 1.0, 30 November 2026, committed at Jon's request. No checker code exists, so every test named here is planned and none is done. Owner and approver: Jon Belinfante.

This strategy follows the Bash test strategy (`bash/docs/design/bash-checker-test-strategy.md`), the Compose test strategy (`docker-compose/docs/design/compose-checker-test-strategy.md`) and the Dockerfile test strategy (`docker/docs/design/dockerfile-checker-test-strategy.md`). The design is [python-checker-solution-design.md](python-checker-solution-design.md) and the rules are in [python-standard.md](../python-standard.md). Pass or fail only: there are no warnings in the tests.

## Overview

The tests prove six things.

1. Every rule judges correctly on examples.
2. The output is byte-identical on every run, on every supported interpreter and on both operating systems.
3. The checker never imports, runs or evaluates what it reads.
4. The syntax module reads a file as Python does, for the parts the standard judges, and rejects the three forms newer than 3.12 the same way on every interpreter.
5. The checker passes its own standard.
6. The sample corpus behaves as its manifest says.

Each rule has one passing and one failing sample per clause of its text (acceptance criterion AC6). Test names use the rule identifiers of `pythoncheck/data/rules.json` (`PYT-DOC-001`), and the standard's bare identifiers (`DOC-001`) in file and folder names. This matches `BSH-`, `CMP-` and `DKF-` in the other flavours.

## 1. Argument in six steps

1. The Product Requirements Document (PRD) says a file conforms only if no rule has a violation (section 11).
2. So the 189 rule results fully decide the verdict on a file. There is nothing else to test at that level.
3. Each rule's text is split into **clauses**: single, separately checkable statements, listed in `python/tools/clauses/`. The number is known only when they are written. The estimate is about 850, from 4.5 clauses a rule, which is the average of the other three flavours.
4. Each clause has a **positive sample**, a file that satisfies it, so the rule reports nothing. It also has a **negative sample**, a file that breaks it, so the rule reports the exact line and column.
5. The whole-file verdict is correct by construction when two things hold. Every clause of every rule is proved this way. The rules are independent and all run on every file.
6. Whole-file tests then check the argument itself. Complete compliant files pass. A whole bad file reports every problem. The sample corpus and the checker's own source give the results that their manifests record.

The weakest link is step 3, because a person decides what the clauses are. The owner of the standard reviews and approves the clause lists before the build is called done (section 11, gap 1).

## 2. Golden tests (the specification)

**What:** each of the 189 rules has passing and failing samples, one pair per clause. The clauses are listed in `python/tools/clauses/` in the format of the other flavours: rule, clause text, pass case and fail case. The test `tests/test_clauses.py` checks that every rule has clauses. The tool `tools/make_clauses.py` writes `clauses.txt` per rule and stops if a named sample does not exist.

```
python/testdata/golden/PYT-DOC-001/
  pass/
    documented.py        # a public function with a docstring
    private.py           # a function named _helper, with none
    clauses.txt          # one clause per line
  fail/
    undocumented.py      # a public function with no docstring
    clauses.txt
```

A golden sample is a complete small file, because the checker needs a whole file. Its first line (or second, after a shebang) is the `# python-kind:` declaration for the profile of the rule under test. It is written so that **only the rule under test can be affected**. The other rules may report on it, but the golden runner checks the named rule alone. A positive sample means that rule reports nothing. It does not mean the file is compliant.

**Examples of cases.** The standard gives many more.

| Input | Rule | Result |
|---|---|---|
| `def f(x):` in a library, no docstring | DOC-001 | Fail. |
| `def _f(x):` in a library | DOC-001 | Pass, because the name is private. |
| `def test_x():` in a test, no docstring | DOC-001 | Not applicable in the test profile. |
| `def f(x) -> int:` in a library | TYPE-001 | Fail, because `x` has no annotation. |
| `def f(x: int) -> int:` in a library | TYPE-001, TYPE-002 | Pass. |
| `def f(x: int = None):` | TYPE-008 | Fail. |
| `from typing import List` then `x: List[int]` | TYPE-004 | Fail. |
| `type Pair = tuple[int, int]` and `Pair: TypeAlias = tuple[int, int]` | TYPE-005 | Both pass. |
| `Pair = tuple[int, int]` | TYPE-005 | Fail. |
| `import os, sys` | IMP-005 | Fail. |
| `from os import *` | IMP-001 | Fail. |
| An import inside a function | IMP-003 | Fail. |
| A third-party import before a standard-library import | IMP-004 | Fail, because the standard library comes first. |
| A third-party and a local import in one sorted group after the standard library | IMP-004 | Pass, because there are two groups only. |
| A line of 80 characters | LAY-005 | Fail. |
| A line of 90 characters that holds only a Uniform Resource Locator (URL) | LAY-005 | Pass. |
| A comment line of 73 characters | LAY-006 | Fail. |
| `if (x):` | LAY-013 | Fail. |
| `x = 1; y = 2` | LAY-009 | Fail. |
| `def f(a=[]):` | FUNC-005 | Fail. |
| A function of 41 lines | FUNC-002 | Fail. |
| A function of 40 lines | FUNC-002 | Pass. |
| `try: import x` in a library | IMP-003 | Fail. |
| `except:` | ERR-001 | Fail. |
| `assert x` in a library | ERR-009 | Fail. |
| `assert x` in a test | ERR-009 | Not applicable. |
| `# x = compute(1)` | CMT-001 | Fail. |
| `# return value` | CMT-001 | Pass. |
| `DB_PASSWORD = "x"` | SEC-006 | Fail. |
| `MONKEY = "x"` | SEC-006 | Pass, because `KEY` is not a whole part of the name. |
| `SORT_KEY = "date"` | SEC-006 | Fail, because `KEY` is a whole part. Jon confirmed this on 2 December 2026: the fix is a rename. |
| `CACHE_KEY = "users"` | SEC-006 | Fail. |
| `re.compile("(")` | RE-004 | Fail. |
| `subprocess.run(cmd, shell=True)` | IO-002 | Fail. |
| `for i in range(len(x)):` | IDIOM-001 | Fail. |
| `r = []` then a `for` that only appends | FLOW-003 | Fail. |
| `def f[T=int](x: T): pass` | STRUCT-002 | Fail, on every interpreter. |
| `t"hello {name}"` | STRUCT-002 | Fail, on every interpreter. |
| `except A, B:` | STRUCT-002 | Fail, on every interpreter. |
| `def f(:` | STRUCT-001 | Fail. |
| No `# python-kind:` line | STRUCT-009 | Fail. Profile rules are not applicable. |
| `# noqa` | HDR-005 | Fail. It is never honoured. |

**Applicability tests.** A rule about `logging` on a file that never logs returns not applicable and appears in `rulesNotApplicable`. A script rule on a library is not applicable. A file that does not parse makes every tree rule not applicable. A file with no declaration is judged by the rules for all profiles only.

**Profile.** The golden runner reads the profile from each sample's own declaration. A script rule's samples declare `script`. STRUCT-009's fail sample has no declaration.

## 3. Determinism tests

- **Repeat runs.** The same input five times gives byte-identical output.
- **File order.** The same files in shuffled order give the same verdict (AC1).
- **Environment.** The same input under a different working directory, locale, `HOME`, time zone, hostname and `PWD` gives the same output (AC2). The test sets these to odd values.
- **Hash randomisation.** The same input under `PYTHONHASHSEED` set to 0, 1 and a random value gives the same output.
- **Interpreters.** The same corpus run on Python 3.12, 3.13 and 3.14 gives byte-identical output. Continuous integration (CI) runs all three (section 10), and a test compares a recorded digest of the output.
- **Operating systems.** The same corpus on Ubuntu and macOS gives byte-identical output.
- **Paths.** The root is declared. Paths in the output are relative to it, with `/` separators (AC4).
- **Rule data.** The hash of the packed `rules.json` is the same on every build.

## 4. Safety tests

- **No execution.** A file whose module-level code would create a file, open a socket, call `os.system` or raise on import. The checker runs on it. No file exists afterwards and no connection was attempted (AC12).
- **No import.** A file that imports a module which writes a marker file on import. The marker does not exist after the run, and the module is never loaded (requirement F9).
- **Nothing is opened but the named files.** A file that contains `open("secrets.txt")` and `import local_module`. A file-access trace shows neither was opened.
- **A regular expression is only compiled.** A file with a hostile literal pattern, such as `(a+)+$`. The checker returns without matching, and RE-006 reports it (Python decision 002).
- **A suppression is not a waiver.** A file with `# noqa`, `# type: ignore` and `# pylint: disable=` still reports the rules they name. HDR-005 reports the comments themselves (requirement F5, AC8).
- **No side effects.** No file is created, changed or deleted in the working directory, the root or `$HOME` (AC3). The test lists the tree before and after.
- **No network.** The test runs with network access blocked, where the platform allows it (AC3).
- **No secret is printed back** (`tests/test_no_secret_in_output.py`; the same test exists for the other flavours). The test plants one marker in a sensitive string literal, a docstring, a comment, a log call and an unparseable line, and runs the whole checker with text and JavaScript Object Notation (JSON) output. The marker must appear in no standard output, no standard error and no exit 2 or 3 message, while the file does produce the findings that make the test meaningful.
- **Encoding.** A file with a byte-order mark fails LAY-001. A file with carriage return and line feed endings fails LAY-002. A file with invalid Unicode Transformation Format 8-bit (UTF-8) and a file with a null byte fail without a crash (AC4).
- **Missing inputs.** An unreadable file and a file outside the root give exit 2 and no report.
- **Independence.** The checker runs with `bashcheck`, `composecheck` and `dockerfilecheck` made unimportable, and still works.

## 5. Syntax tests (`tests/test_syntax*.py`)

The syntax module wraps the standard library, so these tests check the wrapper against the language's written rules and against the corpus.

| What must be true | How it is proved |
|---|---|
| The declaration is read from line 1, or line 2 after a shebang, and nowhere else. | Cases for each profile, a declaration on line 3, a misspelt kind, two declarations and a declaration inside a docstring. |
| The three newer forms are found from the tokens on every interpreter. | The same three samples on 3.12, 3.13 and 3.14 all give STRUCT-002 and no other tree finding. |
| A file with a newer form is not judged by the tree rules, on any interpreter. | The output of the three interpreters is compared byte for byte. |
| An ordinary file is never mistaken for a newer form. | Near-miss cases: a variable named `t` next to a string, `except (A, B):`, a subscript with a default-looking assignment. |
| Columns are character columns, not byte offsets. | Samples with multi-byte characters before the finding. |
| Warnings are discarded. | A file with an invalid escape sequence gives no output on standard error. |
| Any bytes give either a tree or one named error, never another exception. | A seeded random-input test, and a test of truncated real files. |
| Deep nesting gives STRUCT-001 and never a traceback. | `tests/test_limits.py` at the limit and one above, for each nesting construct. |
| A very large integer literal gives STRUCT-001. | One case at the interpreter's digit limit. |
| The scope walk agrees on every interpreter. | A forward reference in an annotation gives the same SCOPE-003 result on 3.12, 3.13 and 3.14. |
| Public and private names are decided in one place. | A table of 40 or more definitions, nested and not nested, with the expected answer. |
| The complexity count follows the stated definition. | A table of functions with the expected complexity, nesting, return count and line count, at each threshold and one above. |

## 6. The sample corpus as a test

The corpus lives in `python/corpus/`. The script `python/corpus/make_failures.py` writes `expected.json`: for each file, the rule identifiers it must trigger, and none for a good file or a near-miss. The test `tests/test_corpus.py` runs the real checker on every file and compares.

| Set | Must |
|---|---|
| Good files, in each profile | Pass every rule (AC13). |
| Near-misses | Pass every rule. They guard against a rule that fires too often. |
| Single-defect failures | Fail with the rule named in the file's header and manifest row, and with no other rule. |
| Poor files | Fail, with every rule the manifest names. |

The test also fails if a rule has no failing file, or if a failing file maps to no rule. This keeps the corpus and the standard from drifting apart. The corpus is written by us. Real public files are used for validation after the build (section 11, gap 2).

The proxy test of 30 November 2026 (`python-standard-proxy-test.md`) used the house checkers and the Python 3.9 standard library as evidence. Those files are not part of the corpus, because their licences and their style are outside our control.

## 7. The checker's own source

Acceptance criterion AC14 applies to this flavour (design, section 10). The test `tests/test_own_standard.py` runs the checker on every module of `pythoncheck/`, with its declared profile, and fails on any finding. It runs on the tests too, as the `test` profile. A rule that the checker's own code cannot meet is a defect in the rule, and it goes to Jon. It is never answered with a suppression.

## 8. Limits

- **Time.** A file that takes longer than five seconds gives exit 3 and no verdict, as in the other flavours.
- **Nesting.** The deepest nesting the parser reads fails STRUCT-001 beyond the limit. The test runs at the limit and one above, for each construct that nests.
- **Size.** The checker judges a file of 20,000 lines within the time limit. The tests measure this and do not assume it.
- **The clock.** The tests control it. Only one test uses real time, as a canary.

## 9. Requirement mapping

"Planned" means the test is named and not yet written. No row is done, because no code exists.

| Requirement | What it says | Test | Status |
|---|---|---|---|
| AC1 | Deterministic across runs, file order, interpreters and operating systems. | `test_determinism.py`, the CI matrix | Planned |
| AC2 | Locale, working directory and environment do not change the output. | `test_determinism.py` | Planned |
| AC3 | No network, no files outside inputs, no writes. | `test_safety.py`, `test_architecture.py` | Planned |
| AC4 | Line endings and encodings are handled and tested. | `test_encoding.py`, `test_sources.py`, golden LAY-001 to LAY-004 | Planned |
| AC5 | Rules live in the binary. | `test_catalogue.py`. There is no configuration to test. | Planned |
| AC6 | Every rule has a pass and a fail golden case. | `test_golden.py`, `test_make_clauses.py`, `test_clauses.py` | Planned |
| AC7 | Structure rules are enforced. | Golden `PYT-STRUCT-*` samples | Planned |
| AC8 | No suppression. | `test_safety.py` | Planned |
| AC9 | Verdict fields in text and JSON. | `test_verdict.py` | Planned |
| AC10 | Checker and constitution version in every verdict. | `test_verdict.py`, `test_cli.py` | Planned |
| AC11 | "Conforms to standard X, version Y". No correctness claim. | `test_verdict.py` | Planned |
| AC12 | Never executes, imports or evaluates input. | `test_safety.py` | Planned |
| (security) | No secret value is printed back in any output. | `test_no_secret_in_output.py` | Planned |
| AC13 | The comfort corpus passes in full. | `test_comfort.py`, `test_corpus.py`, `make py-run` | Planned |
| AC14 | The checker meets its own standard. | `test_own_standard.py` | Planned |
| AC15 | Runs on a clean machine with only Python 3.12 or later. | `test_build.py`, the CI `clean` job | Planned |
| AC16 | The plugin adds no rules and gives the same verdict as a hook. | `test_plugin.py`, `test_plugin_skills.py` | Planned |
| AC17 | A checksum a user can verify. | `test_build.py` | Planned |
| AC18 | A changed golden result needs a changelog entry. | `tools/changelog_check.py`, run on every pull request | Planned |
| AC19, AC20 | Dockerfile only. | Not applicable. | Not applicable |
| AC21 | Dockerfile only. | Not applicable. | Not applicable |
| AC22 | The optional trail. | Not applicable to version 1. | Not applicable |
| AC23 | A file declares its own profile, and the checker never infers it. | Golden STRUCT-009 samples, `test_syntax.py` | Planned |
| AC24 | Newer syntax fails the same way, with the same result, on every interpreter. | `test_syntax.py`, `test_determinism.py`, the CI matrix | Planned |
| F2 | Rules parse and do not search text. | The architecture test bans `re` in `rules/`. | Planned |
| F5 | No inline waivers. | `test_safety.py` | Planned |
| F7 | A file declares its own kind. | Golden STRUCT-009 samples | Planned |
| F9 | Never follows referenced files. | `test_safety.py` (no import) | Planned |
| F10 | Rule text from data only. | `test_standard_docs.py`, `test_registry.py` | Planned |
| F11 | The optional trail. | Not applicable to version 1. | Not applicable |
| (coverage) | Line and branch coverage of 100 per cent. | `make py-coverage`, `make py-branch` | Planned |
| Decision 001 | The 3.12 floor. | The CI matrix, `test_syntax.py` | Planned |
| Decision 002 | `re.compile` on a literal. | `test_safety.py`, golden RE-004 | Planned |
| Decision 003 | The file declares its profile. | Golden STRUCT-009 | Planned |

## 10. CI

`.github/workflows/python-test.yml` runs on pull requests and pushes to `main` when `python/` changes.

1. Job `test` runs on Ubuntu and macOS, each with Python 3.12, 3.13 and 3.14. It runs `make py-test`, `make py-run` (the comfort corpus) and `make py-docs` followed by `git diff --exit-code`, so the standard's tables are unchanged. On Ubuntu with Python 3.12 only, it also runs `make py-branch` for coverage, and `make py-build` twice with the checksum compared. The workflow uploads the built file as an artefact.
2. Job `compare` collects the output digest of every matrix cell and fails if any two differ (AC1).
3. Job `clean` runs on a fresh runner with no Python setup step. It checks the artefact's checksum and runs the built file with `python3 -I` on the comfort corpus (AC15).

The release workflow `python-release.yml` rebuilds on a `python-v*.*.*` tag and compares the checksum, as the other flavours do.

Acceptance means five things. All golden tests pass. The corpus contract passes. The determinism and safety tests pass in every matrix cell. Line and branch coverage are 100 per cent. A run takes under five seconds a file.

## 11. Known gaps

These are stated so that the claim "validated" is not larger than the evidence.

1. **The clause lists are written by the author of the tests.** Jon reviews them before the build is called done, as for the other flavours.
2. **The corpus is authored.** We write all of it, so it carries our biases. After the build, the checker is run over real public files, with the source, commit and licence recorded beside each. Each finding is reviewed for a false positive or a miss, and rule changes need Jon's approval.
3. **Some rules have thin evidence.** The proxy test found no application samples for SEC-007 and DYN-006, and no real file for the rules it dropped (`python-standard-proxy-test.md`). The corpus must add samples for them.
4. **The position of a parse error.** A file that the parser rejects is reported at line 1, column 0, because the line and column differ between interpreters (Python decision 005). The error is exact in kind and imprecise in place.
5. **Future interpreters.** The list of newer forms is complete for Python 3.14. Python 3.15 may add grammar. A release of the checker follows each new Python release, and until then a file with new grammar fails STRUCT-001 on that interpreter and may differ between interpreters.
6. **Platforms.** CI covers Ubuntu and macOS. Windows has no machine here, and the other flavours make the same limit.
7. **Fix wording is not machine-checked** against the standard, as for the other flavours.
8. **Mutation check, optional.** Break a rule on purpose and check that the golden tests fail. Not planned.

## 12. Coverage: lines and branches

As for the other flavours: `make py-coverage` (the vendored `covtrace`) must report 100 per cent of executable lines run by the suite, and `make py-branch` must report 100 per cent of the arcs of each `if`, `for` and `while`. Branch coverage shows that a path was walked, not that the outcome is right. The golden and unit tests judge the result. The Python flavour keeps its own copy of the two tools, as the other flavours do.

## 13. Test pyramid and release readiness

The checker is tested in layers, from the many small tests at the base to the few whole-system tests at the top. A level passes only when the levels beneath it pass.

| Level | What it proves | Where |
|---|---|---|
| Unit | Each module does its job on small inputs, and every error branch gives its message. | `test_syntax*`, `test_names`, `test_imports`, `test_publicity`, `test_complexity`, `test_scopes`, `test_sensitive`, `test_literals`, `test_sources`, `test_catalogue` |
| Rule (golden) | Each rule judges each clause: a pass sample passes, and a fail sample fails. | `test_golden`, `test_make_clauses`, `test_clauses`, `testdata/golden/` |
| Integration | The rules run together with the orchestrator, the verdict and the registry. The catalogue and the rule texts agree. | `test_orchestrator`, `test_verdict`, `test_registry`, `test_standard`, `test_standard_docs`, `test_cli` |
| System | The whole program as a user runs it: encodings, limits, determinism, safety, the comfort corpus, the sample corpus, the built file. | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_comfort`, `test_corpus`, `test_build` |
| Own standard | The checker's source and tests pass the Python standard. | `test_own_standard` |
| Architecture and quality gates | The layering holds. Line and branch coverage are 100 per cent. The standard's tables match the data. | `test_architecture`, `make py-coverage`, `make py-branch`, `make py-docs` |
| Validation, after the build | The checker does not over-fire on real files. | By hand, gap 2 |
| Release acceptance | The built file works on a clean machine with only the interpreter. The release is the one that was tested. | The CI `clean` job and `docs/releasing.md` |

Before a release, `make py-release` must pass. It runs every level in order.

## References

- Design: [python-checker-solution-design.md](python-checker-solution-design.md)
- Standard: [python-standard.md](../python-standard.md)
- Decisions: `python/docs/decisions/` and [python-standard-decisions.md](python-standard-decisions.md)
- Proxy rule test: [python-standard-proxy-test.md](python-standard-proxy-test.md)
- Bash test strategy: `bash/docs/design/bash-checker-test-strategy.md`
- Compose test strategy: `docker-compose/docs/design/compose-checker-test-strategy.md`
- Dockerfile test strategy: `docker/docs/design/dockerfile-checker-test-strategy.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
