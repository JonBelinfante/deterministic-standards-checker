# Python checker: delivery plan

<!-- toc -->

- [1. Rules for every task](#1-rules-for-every-task)
- [2. How an agent takes a task](#2-how-an-agent-takes-a-task)
- [3. The rule task template](#3-the-rule-task-template)
- [4. Tasks](#4-tasks)
  - [Phase 0. Tooling and scaffold](#phase-0-tooling-and-scaffold)
  - [Phase 1. Syntax module (parallel with phases 2 and K)](#phase-1-syntax-module-parallel-with-phases-2-and-k)
  - [Phase 2. Shared facts (parallel with phases 1 and K)](#phase-2-shared-facts-parallel-with-phases-1-and-k)
  - [Phase 3. Core: source, rule base, verdict, orchestrator, command line](#phase-3-core-source-rule-base-verdict-orchestrator-command-line)
  - [Phase K. Corpus (parallel with phases 1 to 3)](#phase-k-corpus-parallel-with-phases-1-to-3)
  - [Phase 4. Structure and header (14 rules)](#phase-4-structure-and-header-14-rules)
  - [Phase 5. Layout and comments (17 rules)](#phase-5-layout-and-comments-17-rules)
  - [Phase 6. Naming and imports (19 rules)](#phase-6-naming-and-imports-19-rules)
  - [Phase 7. Typing and docstrings (17 rules)](#phase-7-typing-and-docstrings-17-rules)
  - [Phase 8. Functions, classes and data shapes (26 rules)](#phase-8-functions-classes-and-data-shapes-26-rules)
  - [Phase 9. Control flow, idioms, waste and magic values (40 rules)](#phase-9-control-flow-idioms-waste-and-magic-values-40-rules)
  - [Phase 10. Exceptions, logging, dynamism, input and output, regular expressions (38 rules)](#phase-10-exceptions-logging-dynamism-input-and-output-regular-expressions-38-rules)
  - [Phase 11. Security, scope and tests (18 rules)](#phase-11-security-scope-and-tests-18-rules)
  - [Phase 12. Acceptance](#phase-12-acceptance)
  - [Phase 13. Build, continuous integration and release](#phase-13-build-continuous-integration-and-release)
  - [Phase 14. Plugin and validation](#phase-14-plugin-and-validation)
- [5. Changes from the earlier documents](#5-changes-from-the-earlier-documents)
- [6. Milestones](#6-milestones)
- [7. Critical path and parallel work](#7-critical-path-and-parallel-work)
- [8. Open items](#8-open-items)
- [9. Status (30 November 2026)](#9-status-30-november-2026)
- [10. References](#10-references)

<!-- tocstop -->

Version 1.0, 30 November 2026, approved by Jon on the same day with changes C1 to C4 (section 5). Nothing in this plan is built. The plan follows the Compose and Dockerfile delivery plans, with one change of form: every task is small enough for one agent to finish in one run and to leave the tree ready to commit. Owner and approver: Jon Belinfante.

The standard is [python-standard.md](../python-standard.md) (version 1, 189 rules in 23 families). The design is [python-checker-solution-design.md](python-checker-solution-design.md), the test strategy is [python-checker-test-strategy.md](python-checker-test-strategy.md) and the corpus plan is [python-checker-corpus-plan.md](python-checker-corpus-plan.md).

## 1. Rules for every task

- **One task, one agent run, one commit-ready tree.** A task ends with `make py-test` green and a message that lists the task identifier (ID) and anything that differs from this plan. A task never leaves a test skipped or failing.
- **Commits follow the phase.** Jon's standing preference is one commit and push for each phase, and a task is the unit of work inside it. Jon may ask for one commit per task instead. No agent commits, pushes or merges without Jon's request.
- **Branch.** The documents on `feature/python-standard` go to `main` first. The code is built on `feature/python-checker`, made from `main`.
- **Python 3.12.** Code and tests run on Python 3.12, 3.13 and 3.14. Agents run `python3.12 -B -m unittest` or `make py-test`. The repository tools in `tools/` keep running on Python 3.9 and never read the `python/` folder (change C3 in section 5).
- **Only `python/` changes.** A task changes nothing under `bash/`, `docker-compose/` or `docker/`. The exceptions are the shared tools and the workflows named in phases 0 and 13.
- **A rule task contains** the template in section 3. It touches no other rule.
- **A change to a rule's text or behaviour** needs Jon's approval and a changelog entry (Bash decision 010). An agent that cannot make a rule a bright line stops and raises it. It never quietly changes the rule.
- **Every task obeys the standard it builds.** From phase 4, `tests/test_own_standard.py` compares the checker's own findings on `pythoncheck/` and `tests/` with a baseline. The baseline may only shrink, and it is empty at task A-6.
- **Every function is at most 8 in cyclomatic complexity** (Repository decision 003), checked by the ratchet of task T0-6.
- **Interfaces before implementations.** A task that adds a new kind of thing, such as a rule base or a fact, adds its interface and its test in the same commit as its first user.
- **The corpus is the oracle.** After each rule phase `test_corpus.py` passes for the rules built so far. A rule that fires on a good file, or does not fire on its failing file, is wrong until shown otherwise.
- **No secrets and no network.** Agents add no dependency. The checker uses the standard library only.

## 2. How an agent takes a task

Each task is a row in section 4. An agent works from this brief.

1. **Read first:** `CLAUDE.md`, this plan's section 1, the task's row, and the documents the task names (the family in `python-standard.md`, the design sections, the decisions).
2. **Do** what the row says, and nothing else. A row that depends on another task starts only when that task is merged into the working branch.
3. **Test first where a clause exists.** The clause list for a rule family is written before the rule class.
4. **Run** `make py-test`, and for a rule task `make py-docs`, and the checker on its own source.
5. **Report** the task ID, the files changed, the tests added, and any difference from the plan or reading of a rule text that Jon should confirm. A reading is not a change of text.
6. **Stop and raise** a conflict with the PRD, a rule that cannot be a bright line, a difference between interpreters, or a need for a file outside the task's scope.

Tasks marked **parallel** in section 4 touch different files and can run at the same time.

## 3. The rule task template

Every rule task, in phases 4 to 11, delivers these eight things for the rules it names.

1. The rule classes in `pythoncheck/rules/<family>.py`, each with one hook and no override of `check`.
2. The rows in `pythoncheck/data/rules.json` (text, reason, fix, principles, stage and profiles), imported from the standard by `tools/import_family.py`, so the text is the approved text.
3. The clause list in `python/tools/clauses/`, one clause for each separately checkable statement.
4. A golden pass sample and a golden fail sample for every clause, under `python/testdata/golden/PYT-<ID>/`.
5. At least one failing corpus file for each rule, and the near-misses that guard it, with their rows in `python/corpus/expected.json`.
6. A test class for the family, with the applicability cases (another profile, no tree, nothing to check).
7. The registry entry, and a green `test_registry.py`, `test_architecture.py` and `test_corpus.py`.
8. `make py-docs` leaves `python-standard.md` unchanged.

## 4. Tasks

```mermaid
flowchart TD
    P0[Phase 0 Tooling] --> P1[Phase 1 Syntax]
    P0 --> P2[Phase 2 Shared facts]
    P0 --> PK[Phase K Corpus]
    P1 --> P3[Phase 3 Core]
    P2 --> P3
    P3 --> R[Phases 4 to 11 Rules]
    PK --> R
    R --> PA[Phase 12 Acceptance]
    PA --> PB[Phase 13 Build, CI, release]
    PB --> PD[Phase 14 Plugin and validation]
```

### Phase 0. Tooling and scaffold

| ID | Task | Depends on | Done when |
|---|---|---|---|
| T0-1 | Package skeleton: `python/pythoncheck/__init__.py`, `version.py` (0.1.0), `python/tests/__init__.py`, one test | none | `python3.12 -B -m unittest discover` runs and passes. |
| T0-2 | `python/Makefile` with `PYTHON ?= python3.12` and the targets `py-test`, `py-test-log`, `py-coverage` and `py-branch` (the vendored `covtrace`) | T0-1 | The four targets run and report. |
| T0-3 | `tools/t.py python [--coverage]` and its test | T0-2 | Prints failures only, as for the other flavours. |
| T0-4 | `tests/test_architecture.py`: the table of allowed imports (design 4.5), no import of another flavour, and a ban on `os.system`, `subprocess`, `socket`, `importlib`, `runpy`, `symtable`, `eval`, `exec`, `compile` and `float`. `re` is banned in `rules/`, and a fact module `regex.py` is the only importer of `re` (change C1). | T0-1 | The test fails for any other import. |
| T0-5 | `python/tools/make_clauses.py` (the flavour's own copy) writes `testdata/golden/PYT-<ID>/clauses.txt` from `tools/clauses/*.py` and stops if a named sample is missing | T0-1 | Output matches the Bash format. A test checks it. |
| T0-6 | Complexity ratchet for `python/` running on Python 3.12, with its own baseline file, and the shared `tools/complexity.py` and `tools/test_complexity.py` told to skip `python/` (change C3) | T0-1 | A function over 8 fails the Python ratchet. The repository tools still pass on 3.9. |
| T0-7 | `.github/workflows/python-test.yml`: Ubuntu and macOS, each on Python 3.12, 3.13 and 3.14, running `make py-test`, and triggered when `python/` changes | T0-2 | Green on a pull request. |
| T0-8 | `python/CHANGELOG.md` and the extension of `tools/changelog_check.py` and `changelog-check.yml` so a change to a Python golden result needs an entry (acceptance criterion AC18) | T0-1 | A test fails for a golden change with no entry. |

### Phase 1. Syntax module (parallel with phases 2 and K)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| S-1 | `syntax/errors.py`: the named errors, each with a line and a character column | T0-1 | Unit tests construct and read them. |
| S-2 | `syntax/decode.py`: bytes to text, with flags for a byte-order mark, a carriage return, a null byte and invalid UTF-8 | S-1 | Cases for each flag. Invalid UTF-8 never raises. |
| S-3 | `syntax/kind.py`: the `# python-kind:` declaration, read from line 1 or line 2 after a shebang | S-1 | The test-strategy table in section 5, first row. |
| S-4 | `syntax/tokens.py`: the token list with character columns, and a tokenising error as a result and not an exception | S-2 | Cases with multi-byte characters. Identical on 3.12 to 3.14. |
| S-5 | `syntax/newer.py`: the three newer forms, from the prototype of 30 November 2026 | S-4 | The 25 prototype cases give the recorded output on 3.12, 3.13 and 3.14. No hit in the 3.12 and 3.13 standard libraries. |
| S-6 | `syntax/tree.py`: `ast.parse` with warnings discarded, a set recursion limit, and a deep-nesting or large-integer failure as a named error | S-1 | Cases at the limit and one beyond. No traceback is ever printed. |
| S-7 | `syntax/parse.py`: the one entry point that returns profile, text flags, tokens, newer forms and tree, or the named error | S-3, S-5, S-6 | Every golden-sample-sized file parses to a result. |
| S-8 | Random-input test: any bytes give a result or one named error | S-7 | Seeded, 10,000 cases. |
| S-9 | Cross-interpreter test: the tree and token facts of the prototype, hashed for a fixed set of files, equal a recorded digest on 3.12, 3.13 and 3.14 | S-7 | Passes on all three. A difference fails with the file named. |

### Phase 2. Shared facts (parallel with phases 1 and K)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| F-1 | `standard.py`: the thresholds, the sensitive words, the banned modules, the shell-call names and the pinned lists (decision 006), with a test that compares the lists with the interpreters | T0-1 | The test fails if a list and its rule text disagree. |
| F-2 | `names.py`: case styles, dunder, private and mangled names, the pinned builtins | F-1 | A table of 80 names. |
| F-3 | `imports.py`: the pinned standard-library list and the two import groups | F-1 | A table of 60 imports, including removed and added modules. |
| F-4 | `publicity.py`: public and private for functions, methods and classes (design 4.6) | none | A table of 40 or more definitions. |
| F-5 | `complexity.py`: cyclomatic complexity, line count, nesting, returns, parameters | none | A table at each threshold and one above. Equal to the prototype on its files. |
| F-6 | `scopes.py`: names bound, read and unused in each scope, by the checker's own walk | none | A forward reference gives the same result on 3.12 to 3.14. |
| F-7 | `sensitive.py`: sensitive names by whole `_`-separated parts | F-1 | Cases from SEC-006, including `SORT_KEY`, `MONKEY` and `CACHE_KEY`. |
| F-8 | `literals.py`: a line that holds only a Uniform Resource Locator (URL), raw strings, repeated string literals | F-1 | Cases from LAY-005, RE-002 and NUM-002. |
| F-9 | `regex.py`: `re.compile` on a literal pattern, and the list of catastrophic shapes (the only module that imports `re`) | T0-4 | A hostile pattern compiles without matching. |

### Phase 3. Core: source, rule base, verdict, orchestrator, command line

| ID | Task | Depends on | Done when |
|---|---|---|---|
| C-1 | `sources.py`: read files, relative to the root, sorted, repeated once. Missing, unreadable and outside-root files are exit 2. | S-7 | Cases for each. |
| C-2 | `catalogue.py` and `data/rules.json` (header, principles and no rules yet), with `tools/import_family.py` that copies one family from the standard | T0-1 | A test checks the shape of every entry. |
| C-3 | `rules/base.py`: `Rule`, `TokenRule`, `TreeRule`, `NodeRule`, `Outcome`, `Finding`, with the profile guard and the parse guard | S-7, F-4 | Unit tests on a fake rule of each hook. |
| C-4 | `deadline.py`: the five-second limit with a clock that tests control | none | Exactly five seconds passes and just over does not. |
| C-5 | `exits.py`: 0, 1, 2 and 3 | none | Constants and a test. |
| C-6 | `verdict.py`: header, findings, text and JavaScript Object Notation (JSON), the `profile` of each file, the wording "conforms to the Python standard, version 1" | C-2 | Rendering tests. |
| C-7 | `rules/registry.py` and `tests/test_registry.py` | C-3 | Lists no rule yet. |
| C-8 | `orchestrator.py`: every rule on every file, findings joined to the catalogue, ordered by stage, line, column and rule. A raising rule is exit 3. | C-3, C-4, C-6 | Tests with fake rules: raising, not applicable and ordering. |
| C-9 | `cli.py` and `__main__.py`: `check --root DIR [--format text or json] FILE...`, `rules`, `explain`, `version`. No option names a rule or a limit. | C-1, C-8 | End-to-end tests for each exit code. |
| C-10 | `tests/test_golden.py` and `tests/test_clauses.py`: run every pass and fail sample under the profile it declares | C-9, T0-5 | Fails if a rule has no sample or a sample gives the wrong result. |
| C-11 | `tests/test_own_standard.py` with its baseline file, and `tests/test_no_secret_in_output.py` with the marker framework | C-9 | Both run, and the baseline is recorded. |

### Phase K. Corpus (parallel with phases 1 to 3)

These tasks write the authored files of the corpus plan. They need no checker, and they are validated as the rules arrive. Each file starts with its `# python-kind:` line and a header comment.

| ID | Task | Depends on | Done when |
|---|---|---|---|
| K-1 | The comfort reference files in `python/testdata/comfort/` (a script, a library, a larger library and a test), and a manifest file | T0-1 | The files are written to the standard by reading it. |
| K-2 | Eight good scripts in `python/corpus/good/` | K-1 | Written and listed in the manifest. |
| K-3 | Eight good libraries | K-1 | As above. |
| K-4 | Eight good tests | K-1 | As above. |
| K-5 | The first 20 near-misses, for the families STRUCT to IMP | K-1 | Each is listed with the rule it guards. |
| K-6 | The next 20 near-misses, for the families TYPE to TEST | K-5 | As above. |
| K-7 | Eight poor files and eight legacy-style files | K-1 | Each is listed with the rules it must break, once the failures exist. |

### Phase 4. Structure and header (14 rules)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| R4-1 | STRUCT-001, STRUCT-002, STRUCT-009 (parse, newer syntax, declaration) | C-10, S-7 | The rule template. A file with a newer form fails STRUCT-002 and the tree rules are not applicable, on every interpreter. |
| R4-2 | STRUCT-003, STRUCT-004, STRUCT-008 (script entry, library and test top level, script top level) | R4-1 | The rule template. |
| R4-3 | STRUCT-005, STRUCT-006, STRUCT-007 (file size, `__all__`, module order) | R4-1 | The rule template. |
| R4-4 | HDR-001 to HDR-005 | R4-1 | The rule template. |

### Phase 5. Layout and comments (17 rules)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| R5-1 | LAY-001 to LAY-004 (the byte rules) | R4-1 | The rule template. |
| R5-2 | LAY-005, LAY-006, LAY-007, LAY-008 (lengths, bidirectional characters, confusables) | R5-1, F-8 | The rule template. The confusables list is written from the Unicode data. |
| R5-3 | LAY-009 to LAY-013 (statements per line, backslash, quotes, single tuple, parentheses) | R5-1 | The rule template. |
| R5-4 | CMT-001 to CMT-004 | R5-1 | The rule template. The narrowed CMT-001 has the `# return value` near-miss. |

### Phase 6. Naming and imports (19 rules)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| R6-1 | NAME-001 to NAME-005 | R4-1, F-2 | The rule template. |
| R6-2 | NAME-006 to NAME-011 | R6-1, F-3 | The rule template. |
| R6-3 | IMP-001 to IMP-004 | R4-1, F-3 | The rule template. The two groups and the sort key are tested. |
| R6-4 | IMP-005 to IMP-008 | R6-3 | The rule template. |

### Phase 7. Typing and docstrings (17 rules)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| R7-1 | TYPE-001 to TYPE-003 | R4-1, F-4 | The rule template. The test profile is not applicable. |
| R7-2 | TYPE-004 to TYPE-009 | R7-1 | The rule template. |
| R7-3 | DOC-001 to DOC-004 | R4-1, F-4 | The rule template. |
| R7-4 | DOC-005 to DOC-008 | R7-3 | The rule template. |

### Phase 8. Functions, classes and data shapes (26 rules)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| R8-1 | FUNC-001 to FUNC-004 | R4-1, F-5 | The rule template. Each threshold is tested at the limit and one above. |
| R8-2 | FUNC-005 to FUNC-011 | R8-1 | The rule template. |
| R8-3 | CLS-001 to CLS-006 | R4-1 | The rule template. |
| R8-4 | CLS-007 to CLS-011 | R8-3 | The rule template. |
| R8-5 | DATA-001, DATA-002, DATA-003, DATA-006 | R8-3 | The rule template. |

### Phase 9. Control flow, idioms, waste and magic values (40 rules)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| R9-1 | FLOW-001 to FLOW-005 | R4-1 | The rule template. |
| R9-2 | FLOW-006 to FLOW-010 | R9-1 | The rule template. |
| R9-3 | FLOW-011 to FLOW-015 | R9-1 | The rule template. |
| R9-4 | IDIOM-001 to IDIOM-006 | R4-1 | The rule template. |
| R9-5 | IDIOM-007 to IDIOM-012 | R9-4 | The rule template. |
| R9-6 | IDIOM-013 to IDIOM-017 | R9-4 | The rule template. |
| R9-7 | PERF-001 to PERF-006, NUM-001, NUM-002 | R4-1, F-8 | The rule template. |

### Phase 10. Exceptions, logging, dynamism, input and output, regular expressions (38 rules)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| R10-1 | ERR-001 to ERR-006 | R4-1 | The rule template. |
| R10-2 | ERR-007 to ERR-012 | R10-1 | The rule template. |
| R10-3 | LOG-001 to LOG-006 | R4-1 | The rule template. |
| R10-4 | DYN-001 to DYN-008 | R4-1 | The rule template. |
| R10-5 | IO-001 to IO-006 | R4-1 | The rule template. |
| R10-6 | RE-001 to RE-006 | R4-1, F-9 | The rule template. A hostile pattern is compiled and never matched. |

### Phase 11. Security, scope and tests (18 rules)

| ID | Task | Depends on | Done when |
|---|---|---|---|
| R11-1 | SEC-001, SEC-002, SEC-003, SEC-005, SEC-006 | R4-1, F-7 | The rule template. No finding prints a value. |
| R11-2 | SEC-007 to SEC-011 | R11-1 | The rule template. |
| R11-3 | SCOPE-001 to SCOPE-005 | R4-1, F-6 | The rule template. |
| R11-4 | SCOPE-007, SCOPE-008, TEST-001 | R11-3 | The rule template. |

### Phase 12. Acceptance

| ID | Task | Depends on | Done when |
|---|---|---|---|
| A-1 | `tests/test_comfort.py` and `make py-run` over the comfort files | R11-4, K-1 | Every file reports no finding (AC13). |
| A-2 | `python/corpus/make_failures.py`, the manifest, and `tests/test_corpus.py` over all six sets | R11-4, K-7 | All six sets behave as the manifest says, and every rule has a failing file. |
| A-3 | Determinism tests: repeat runs, file order, environment, `PYTHONHASHSEED`, and the recorded output digest | C-9 | All pass (AC1, AC2). |
| A-4 | Safety tests: no execution, no import, nothing opened but the named files, hostile pattern, suppression not a waiver, no side effects, no network | C-9 | All pass (AC3, AC8, AC12). |
| A-5 | Encoding and limits tests: byte-order mark, carriage return, null byte, invalid UTF-8, nesting at and beyond the limit, a large integer, size and the time limit with a controlled clock | C-9 | All pass (AC4). |
| A-6 | The checker's own source passes: the baseline of `test_own_standard.py` is empty | R11-4 | No finding on `pythoncheck/` or `tests/` (AC14). |
| A-7 | Coverage of 100 per cent, lines and branches, with `tests/test_branches_*.py` where needed | A-3 to A-5 | `make py-coverage` and `make py-branch` report 100 per cent. |
| A-8 | Snapshot of the comfort verdict (`make py-snapshot`) and the drift test of `standard.py` against `rules.json` | A-1 | Byte-identical on repeat. The standard's tables equal the generated ones (`test_standard_docs.py`). |

### Phase 13. Build, continuous integration and release

| ID | Task | Depends on | Done when |
|---|---|---|---|
| B-1 | `tools/build_zipapp.py` and `make py-build` give `dist/pythoncheck.pyz` and its Secure Hash Algorithm 256 (SHA-256). `test_build.py` builds twice and runs from another folder with `python3 -I`. | A-7 | Reproducible (AC15, AC17). |
| B-2 | The full continuous integration (CI) workflow: the matrix of phase 0, the `compare` job that fails if two cells differ, the coverage run, the `py-docs` drift check, the double build and the `clean` job | B-1, T0-7 | Green on a pull request (AC1). |
| B-3 | `python/README.md` (use, develop, add a rule), the `python/CHANGELOG.md` entry, `docs/releasing.md`, the root README and `CLAUDE.md` | B-1 | The documentation test passes. |
| B-4 | The fourth copy of the release tools (`bump_version.py`, `release_pack.py`, `release.py`) and `tools/test_drift.py` extended to it | B-1 | Tests against fakes. A dry run stops at the right guard. |
| B-5 | `.github/workflows/python-release.yml`, which rebuilds on a `python-v*.*.*` tag and compares the checksum | B-4 | Dry run passes. |
| B-6 | `make py-release`: the whole pyramid in order | B-5 | Passes on a clean tree. |

### Phase 14. Plugin and validation

| ID | Task | Depends on | Done when |
|---|---|---|---|
| D-1 | The Claude plugin `python-standard`: the skills `python-standard` and `python-check`, the wrapper and the optional hook, `plugin_install.py`, `make plugin-build`, and a test that runs the skills' examples through every rule | B-1 | As for the other plugins. The plugin and a plain hook give byte-identical verdicts (AC16). |
| D-2 | Validation on real public Python files, with the source, commit and licence recorded (corpus plan, section 5) | B-1, Jon | A written report. Rule changes go to Jon. Deferred until Jon names the files, as for Dockerfile. |
| D-3 | The release: `make ship-release VERSION=1.0.0 FIRST=1` | B-6, Jon | Only when Jon asks. |

## 5. Changes from the earlier documents

These come from writing the plan. Jon approved them with the plan on 30 November 2026.

| # | Change | Why |
|---|---|---|
| C1 | A fact module `regex.py` is added to the design. It is the only module that imports `re`. | RE-004 needs `re.compile`, and the architecture test bans `re` in `rules/`. One module keeps the ban strict. |
| C2 | The paper audit of the corpus plan is dropped. The incremental oracle replaces it: `test_corpus.py` runs the good files and the near-misses against each rule as it is built. | The paper audit would be a rough second implementation of 189 rules. The oracle does the same job with the real rules. |
| C3 | The repository tools in `tools/` skip `python/`, and the Python package has its own complexity ratchet on Python 3.12. | The tools run on Python 3.9 in continuous integration and cannot parse 3.12 syntax. |
| C4 | A task, and not a phase, is the unit of agent work. A phase is still the unit of a commit unless Jon asks otherwise. | Jon asked for small commit-ready actions. |

## 6. Milestones

| Milestone | Reached when |
|---|---|
| M0 Approved | Reached 30 November 2026. The standard, the design, the test strategy, the corpus plan, decisions 001 to 007 and this plan are approved. |
| M1 It parses | Phases 0 to 2 and S-9: every golden-sample-sized file parses to a result, identically on 3.12 to 3.14. |
| M2 It judges | Phase 3 and phase 4: the command line gives a verdict, with the structure rules. |
| M3 Rules complete | Phases 5 to 11: 189 rules, and the corpus contract passes. |
| M4 Proved | Phase 12: comfort corpus, determinism, safety, its own standard and 100 per cent coverage. |
| M5 Releasable | Phase 13: a reproducible file, green CI on both systems and three interpreters, and the release tooling. |
| M6 Validated | Phase 14: the plugin built and real files reviewed. |

## 7. Critical path and parallel work

**Critical path:** T0-1, S-1, S-2, S-4, S-5, S-7, C-1, C-9, C-10, R4-1, then the rule phases, A-3 to A-7, B-1, B-2.

| Track | Tasks | Needs |
|---|---|---|
| Syntax | S-1 to S-9 | T0-1 |
| Facts | F-1 to F-9 | T0-1 |
| Corpus | K-1 to K-7 | T0-1 |
| Rules, within a phase | The R tasks of one phase after its first task | The first task of the phase |

Once C-10 is merged, the rule phases 5 to 11 are independent of one another except for the facts they name. Agents can work on up to four families at a time, if each works on its own files and the registry merge is done by rebasing.

## 8. Open items

| Item | Needs | Owner |
|---|---|---|
| The clause lists | Written with each family. Jon reviews them. | Jon |
| Real public Python files | Jon names them. | Jon |
| Merging `feature/python-standard` to `main` | A request | Jon |
| Whether to commit per task or per phase | Decided by Jon on 30 November 2026: one commit for each task. | Jon |

## 9. Status (30 November 2026)

Build started on `feature/python-checker-delivery`, one commit for each task. Built: phases 0 to 3 (T0-1 to C-11), K-1 (the comfort files), phases 4 to 8 (STRUCT, HDR, LAY, CMT, NAME, IMP, TYPE, DOC, FUNC, CLS and DATA) and phases 9 to 11 (FLOW, IDIOM, NUM, PERF, ERR, LOG, DYN, IO, RE, SEC, SCOPE and TEST): all 189 rules. Also done: acceptance A-1 to A-6 and A-8 (the comfort files pass, determinism, safety, encoding and limits tests, the own source meets the standard with an empty baseline) and the corpus (K-2 to K-7 and A-2: 24 good files, 40 near-misses, 189 failing files, 8 poor and 8 legacy-style files). Also done: build and release (B-1 to B-6): the single file, continuous integration with a compare job and a clean job, the documentation, the fourth copy of the release tools (a rewrite to the Python standard, so `tools/test_drift.py` compares function names for it and not code), the release workflow and `make py-release`. Next: the plugin (D-1; D-2 and D-3 wait for Jon). The coverage run is slow (about 15 minutes with four workers); a timings file would balance the workers. The tests pass on Python 3.12, 3.13 and 3.14, and line and branch coverage of the package is 100 per cent. The checker's own source has about 500 findings in 70 old files (long docstring lines, names of one letter, files over 500 lines, and the `visit_X` names of `scopes.py`), recorded in the baseline of `test_own_standard.py` and cleared at A-6. A new file must have none, and the gate refuses it otherwise.

Four findings changed the design, and each is in decision 005: the limits of the checker (Python's own limits differ), the position of syntax errors (it differs between versions), the tokens of a file with a newer form (they differ on 3.14), and the `\z` escape of regular expressions (3.14 only). A file the parser rejects is reported at line 1, column 0, so no difference remains.

Differences from the plan, and readings of a rule text for Jon to confirm. A reading is not a change of text.

**Status, 2 December 2026.** Jon went through every reading below, one at a time, and confirmed each one except STRUCT-001, which he changed to the standard's wording (a file that does not parse gets STRUCT-001 only; the code and two golden samples were changed). For PERF-005 he confirmed that `list(...)` around a generator expression is reported as well as around a list comprehension. He also accepted that 45 failing corpus files break other rules besides their target (explained in `corpus/README.md`). He also confirmed that `tools/test_drift.py` compares function names, not code, for the Python copy of the release tools, which is written to the Python standard; a fix to a release tool is made in all four copies by hand. No reading is open.

- **Corpus files.** The failing corpus file and the near-misses of the rule template (item 5) are not written in the rule tasks. The corpus has no infrastructure yet, so they are written with K-5 to K-7 and A-2, and the golden samples stay the specification. Written at K-2 to K-7: the failing file of each rule is made from its golden fail samples, tidied and framed as a whole file, and the tool `tools/make_corpus.py` (not `corpus/make_failures.py`) records what each file breaks. 144 of the 189 failing files break only their own rule; the other 45 break one to three more, which the manifest lists. The code that reads a pattern (RE-004) is judged by RE-001 and RE-003 unless it catches `re.error` (approved by Jon).
- **New modules.** `nodes.py` holds the node facts that more than one family needs, and `rules/toplevel.py` holds STRUCT-003, 004, 006 and 008, so no file passes 500 lines. `tools/record.py` records the two baselines.
- **Clause files** are one file for each rule (`tools/clauses/struct_001.py`), so no file grows long.
- **STRUCT-001.** A file that does not parse fails STRUCT-001 and no other rule is judged on it, as the standard says. Jon chose this on 2 December 2026. The code first let the token rules run, following the design (4.7), and was changed with the golden samples `LAY-003/pass/a_file_that_does_not_parse` and `LAY-006/pass/a_file_that_does_not_parse` (they were fail samples). A change of behaviour, so it has a changelog entry.
- **STRUCT-004 and STRUCT-008.** A constant is any assignment to a name or names, whatever the value, so `logger = logging.getLogger(__name__)` is allowed. An `if TYPE_CHECKING:` block is allowed. Confirmed by Jon on 2 December 2026.
- **STRUCT-006.** An imported name is not a definition of the file, so it may not be listed in `__all__`. Confirmed by Jon on 2 December 2026.
- **HDR-003.** One sentence means a first line that ends in a full stop and holds no other full stop followed by white space.
- **NAME-003.** A constant is a name assigned a literal once at module level. `logger = logging.getLogger(__name__)` is a call, so it is not a constant and LOG-001 and NAME-003 agree. Confirmed by Jon on 2 December 2026.
- **NAME-001, NAME-004.** The hooks of `unittest` (`setUp`) are allowed in a test, a class attribute named `id` hides a builtin (so `Rule.id` became `Rule.rule_id`), and an exception ends in `Error` (so `DidNotRun` became `DidNotRunError`).
- **NAME-007.** A test function is one that asserts or calls `self.assert...`, `self.fail` or `pytest.raises`. It must be named `test_...` unless it is private.
- **FUNC-003.** Keyword-only parameters are not counted, because the rule text says more parameters go after `*` as keyword-only.
- **TYPE-001.** A first parameter named `self` or `cls` needs no annotation.
- **TYPE-005.** `a | b` is a type only when its operands are builtin or Pascal-case names. Confirmed by Jon on 2 December 2026.
- **DOC-001.** Test classes, `test...` functions and the hooks of a test file need no docstring.
- **DOC-006 and DOC-007.** `Args:` is required for every documented function that has parameters, and `Returns:` for one that returns a value other than `None`.
- **FUNC-006.** Only the locals of the direct enclosing function are judged.
- **CLS-010.** `Protocol`, `ABC` and a name ending in `Mixin` are allowed as extra bases.
- **IDIOM-009.** A lock is not judged: a constructor does not open a lock, and a lock is used with `with lock:`.
- **IDIOM-014.** `is ...` and `is` with a negative number are judged as written: `...` is a singleton and so allowed, and `-1` is a literal and so not.
- **NUM-001.** A number is judged by its value, so `0.0`, `1.0` and `2.0` are as plain as `0`, `1` and `2`. A slice bound is the bound itself, not an expression that holds one, and an index is not a bound.
- **NUM-002.** One finding is made for each repeated string, at its first appearance over the limit.
- **PERF-003.** Only `== 0` and `> 0` are judged, as the text names them, and not `!= 0`.
- **PERF-005.** A generator expression is judged like a list comprehension, because the fix is the same.
- **PERF-006.** A `+=` is a string when its value is a string, an f-string or `str()` or `repr()`, or when its target is a name that the same scope sets to a string.
- **ERR-002.** Any `raise` in the handler counts as raising again, including a new exception with `from`.
- **ERR-004.** `raise exc` of the caught name needs no `from`; any other `raise X` in a handler needs `from` the caught name or `None`.
- **ERR-006.** The `try` body is counted in its direct statements.
- **ERR-008.** Only the body of the `__main__` block counts as `main()`, not its `else`.
- **DYN-004.** An imported name is any name an import binds, so a class imported from a module is judged like a module. Confirmed by Jon on 2 December 2026.
- **DYN-006.** A class that derives from `type` makes a metaclass and is judged with the others. Confirmed by Jon on 2 December 2026.
- **IO-001.** `.open(` is judged only on a receiver whose name ends in `path`; `read_text` and `write_text` are judged on any receiver. A mode that is not a literal is judged as text.
- **IO-002.** A command is a string when it is a string literal, an f-string or a sum of strings. `shell=` is judged only as a constant.
- **RE-002.** An implicit concatenation of strings is judged by its first piece.
- **SEC-001.** `verify=False`, `ssl._create_unverified_context`, `check_hostname = False` and `verify_mode = ssl.CERT_NONE` are judged.
- **SEC-005.** `CSafeLoader` counts as a safe loader, like `SafeLoader`.
- **SEC-006.** A keyword argument that gives a string to a sensitive name is judged like an assignment. `SORT_KEY` is sensitive, because `KEY` is a whole part. Confirmed by Jon on 2 December 2026, and the test strategy now says so.
- **SCOPE-008.** The name `_` is exempt, and the rule applies that, not the fact.

Done before the build: the standard (version 1), the design and test strategy (version 1.0), the corpus plan (version 1.0), decisions 001 to 007, Repository decision 006 and PRD v1.7, the newer-syntax prototype and the tree comparison across Python 3.12 to 3.14, and the fix to `covtrace` that makes the coverage gate work on those versions.

## 10. References

- Design: [python-checker-solution-design.md](python-checker-solution-design.md)
- Test strategy: [python-checker-test-strategy.md](python-checker-test-strategy.md)
- Corpus plan: [python-checker-corpus-plan.md](python-checker-corpus-plan.md)
- Standard: [python-standard.md](../python-standard.md)
- Decisions: `python/docs/decisions/` and `docs/decisions/006-python-flavour.md`
- Compose delivery plan: `docker-compose/docs/design/compose-checker-delivery-plan.md`
- Dockerfile delivery plan: `docker/docs/design/dockerfile-checker-delivery-plan.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
