# Dockerfile checker: delivery plan

<!-- toc -->

- [1. Rules for every commit](#1-rules-for-every-commit)
- [2. Dependency overview](#2-dependency-overview)
- [3. Tasks](#3-tasks)
  - [Phase 0. Tooling](#phase-0-tooling)
  - [Phase 0b. Shared structure (solution design, section 4)](#phase-0b-shared-structure-solution-design-section-4)
  - [Phase 1. Tree and parser (track A)](#phase-1-tree-and-parser-track-a)
  - [Phase 2. Source, verdict, orchestrator, CLI](#phase-2-source-verdict-orchestrator-cli)
  - [Phase 3. Structure (STRUCT, 7 rules)](#phase-3-structure-struct-7-rules)
  - [Phase 4. Base images, stages, users, commands (BASE 4, STAGE 2, USER 2, CMD 3 = 11 rules)](#phase-4-base-images-stages-users-commands-base-4-stage-2-user-2-cmd-3--11-rules)
  - [Phase 5. Packages, copying, layers (PKG 7, COPY 3, LAYER 1 = 11 rules)](#phase-5-packages-copying-layers-pkg-7-copy-3-layer-1--11-rules)
  - [Phase 6. Shell in RUN (RUN, 9 rules)](#phase-6-shell-in-run-run-9-rules)
  - [Phase 7. Secrets, health checks, labels, environment, modes, working directory (SEC 6, HLTH 1, LABEL 1, ENV 2, MODE 1, MISC 3 = 14 rules)](#phase-7-secrets-health-checks-labels-environment-modes-working-directory-sec-6-hlth-1-label-1-env-2-mode-1-misc-3--14-rules)
  - [Phase 8. Acceptance](#phase-8-acceptance)
  - [Phase 9. Build, CI and release](#phase-9-build-ci-and-release)
  - [Phase 10. Plugin and validation](#phase-10-plugin-and-validation)
- [4. Milestones](#4-milestones)
- [5. Open items](#5-open-items)
- [6. Status (21 November 2026)](#6-status-21-november-2026)
- [7. References](#7-references)

<!-- tocstop -->

Version 1.0, 21 November 2026 (approved by Jon on 21 November 2026, with the standard, decisions 002 to 006 and the Product Requirements Document (PRD) amendment v1.6). All phases are built except P10-2 (validation on real Dockerfiles); status in section 6. The plan follows the Compose delivery plan (`docker-compose/docs/design/compose-checker-delivery-plan.md`) and the module design of the solution design, section 4.

## 1. Rules for every commit

- **One phase per commit and push** (Jon, 15 November 2026). Finish every task in a phase, keep `make py-test` green, then commit and push once. The commit message lists the task identifiers (IDs) and any change from this plan.
- **Green at every commit.** `make py-test` passes after each commit. No commit leaves a test skipped or failing.
- **A rule commit contains** its class, its golden pass and fail samples for every clause in `tools/clauses/`, its row in `expected.json` (the corpus contract), and its test class. It does not touch other rules.
- **Rule text changes** go to `rules.json` and `make py-docs` in the same commit, with the standard's version history updated. A rule's text or behaviour changes only with Jon's approval and a changelog entry (Bash decision 010).
- **No commit without Jon's go-ahead.** Work on a feature branch (`feature/dockerfile-checker`), and do not push or merge without a request.
- **Rules import only the base and shared facts** (solution design, 4.4). A rule commit adds its registry entry; a test fails if a rule imports another rule or a module above its layer.
- **Interfaces before implementations.** A commit that adds a new kind of thing (a rule hook, a parser construct) adds its interface and its test in the same commit as its first user.
- **Neither Bash nor Compose is touched.** Any commit that changes `bash/` or `docker-compose/` is out of scope (decision 003).
- **The corpus is the oracle.** After each rule phase, `test_corpus.py` must pass for the rules built so far; a rule that fires on a good file, or does not fire on its failing file, is wrong until shown otherwise.

## 2. Dependency overview

```text
Phase 0 tooling ────────────┐
Phase 1 parser ──────┬──────┤
                     │      ▼
Phase 2 sources, verdict, ──► orchestrator, CLI ──► every rule (phases 3 to 7)
        deadline           ▲                            │
                           │                            ▼
Phase 0b shared facts ─────┘                       Phase 8 acceptance
                                                        │
Phase 9 build, CI, release  ◄───────────────────────────┘
                                                        │
Phase 10 plugin and validation ◄────────────────────────┘
```

Two tracks can run in parallel once Phase 0 and the tree (P1-1) exist:

| Track | Work | Needs |
| --- | --- | --- |
| A. Parser | P1-2 to P1-8 | P1-1 |
| B. Facts | F-2 to F-6 | P1-1 |

Everything that produces a verdict (rules, golden tests, the command-line interface (CLI)) waits for the orchestrator (P2-8).

**Critical path:** P1-1 → P1-2 → P1-3 → P1-4 → P1-6 → P2-1 → P2-2 → P2-4 → P2-8 → P2-9 → P3 (STRUCT is the first rule family) → P4 → P5 → P6 → P7 → P8 → P9 → P10.

## 3. Tasks

### Phase 0. Tooling

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P0-1 | Makefile targets: `py-test`, `py-test-log`, `py-run`, `py-docs`, `py-clauses`, `py-snapshot`, `py-coverage`, `py-branch`; `py-build` placeholder | none | `make py-test` runs `unittest discover` and passes. |
| P0-2 | Golden runner `tests/test_golden.py`: for each rule in the catalogue, runs every `pass/` and `fail/` sample under the rule's target and checks the named rule's result | P2-8 | Fails if a rule has no sample, or a sample gives the wrong result. |
| P0-3 | `tools/make_clauses.py` writes `testdata/golden/DKF-<ID>/clauses.txt` from `tools/clauses/*.py`. It stops if a named sample is missing. | none | The output matches the Bash and Compose format. A test checks it. |
| P0-4 | `tests/test_architecture.py` holds an explicit table of allowed imports per module (solution design 4.4). It forbids any import of `bashcheck` or `composecheck`. It also bans the clock, network, process and environment modules outside `deadline.py`. Neither `float` nor `eval` is used, and `re` is not imported in `rules/`. | none | Test fails for any other import. |
| P0-5 | `tests/test_registry.py` checks that every rule in the registry is a subclass of one hook base (`Rule`, `TreeRule`, `StageRule`, `InstructionRule`). Each rule overrides one hook and never overrides `check`. Every catalogue rule is registered. | P2-3 | Test fails for a missing or doubled rule. |
| P0-6 | `tools/coverage.py` and `tools/branch.py`: the flavour's own copies of the line and arc coverage tools | none | `make py-coverage` and `make py-branch` run and report. |

### Phase 0b. Shared structure (solution design, section 4)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| F-1 | `standard.py`: the house lists (instructions, sensitive words, location and checksum endings, secrets file names, administration ports, the tag pattern, the five-command limit, the shell keywords) and a drift test that each list appears in its rule text in `rules.json` | P0-1 | Drift test fails if a list and its text disagree. |
| F-2 | `stages.py`: stages, names, base references, the final stage, global and stage `ARG`s, the `WORKDIR` known at each point (inherited from a named stage) | P1-6 | Unit tests on the corpus files with several stages (02, 08, 37, 59, 63) |
| F-3 | `images.py`: parse a reference (registry, name, tag, digest), resolve with `ARG` defaults, decide *pinned* (major.minor, date stamp or digest) | P1-6 | A table of 60 references, including `${V}`, `scratch`, digests and distroless |
| F-4 | `shellfacts.py`: for a `RUN`, the number of commands, the constructs, the pipes and what they pipe into, the words of interest, and whether the effective shell is `/bin/sh` or bash | P1-7 | The table of command lines of the test strategy, section 5 |
| F-5 | `sensitive.py`: sensitive name, location and checksum endings | F-1 | Cases from SEC-001 and the near-miss corpus |
| F-6 | `target.py`: `linux` or `windows` from the base image and the `escape` directive | P1-6 | Corpus files 01 and F-STRUCT-07 |

### Phase 1. Tree and parser (track A)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P1-1 | `parser/tree.py`: `Dockerfile`, `Stage`, `Instruction`, `Flag`, `Heredoc`, `ShellCommand` with positions; `parser/errors.py` | none | Unit tests construct and read the tree. |
| P1-2 | `parser/lines.py`: physical lines, continuations, the escape character, comment lines dropped inside a continued instruction | P1-1 | Section 5 cases for continuations and comments |
| P1-3 | `parser/directives.py`: `syntax`, `escape`, `check` read from the top only; a bad `escape` value is an error | P1-2 | Section 5 cases for directives |
| P1-4 | `parser/instructions.py`: the eighteen instructions, case-insensitive keyword, flags in any order, `ONBUILD` one level, unknown keyword an error | P1-3 | Section 5 cases |
| P1-5 | `parser/jsonform.py`: exec form versus shell form as Docker does | P1-4 | Section 5 cases for arrays |
| P1-6 | `parser/heredoc.py` and `parser/parser.py` read here-document bodies for `RUN`, `COPY` and `ADD`. They provide the one entry point, assemble the stages, count the 64-level nesting and place the deadline checkpoint. | P1-5 | The 124 corpus files all parse to a tree or a `ParseError`, never another exception. |
| P1-7 | `parser/shell.py`: the tokeniser for a shell-form `RUN` (commands, pipes, quotes, `$(...)`, backticks, the listed constructs) | P1-4 | The table of 60 or more command lines; nothing is expanded or run. |
| P1-8 | Random-input test: any bytes give a tree or a `ParseError` | P1-6 | Seeded, 10,000 cases |

### Phase 2. Source, verdict, orchestrator, CLI

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P2-1 | `sources.py`: read files (relative to the root, sorted, repeated once), parse each once, keep bytes, text, tree or error | P1-6 | Missing, unreadable and outside-root files are exit 2. |
| P2-2 | `catalogue.py` and `data/rules.json` (empty list at first). Each entry has rule text, why, fix, principles, stage and target. The standard header is included. | none | Loads; a test checks the shape for every entry. |
| P2-3 | `rules/base.py`: `Rule`, `TreeRule`, `StageRule`, `InstructionRule`, `RunRule`, `Outcome`, `Finding`; the parse guard, the target guard, `final_only` | P1-6, F-6 | Unit tests on a fake rule of each hook |
| P2-4 | `deadline.py`: the per-file 5-second limit with a clock that tests control | none | Boundary tests (exactly 5 s passes, just over does not) |
| P2-5 | `verdict.py` renders the result, header, text and JavaScript Object Notation (JSON). It has no nested location and gives the `target` of each file. | P2-2 | Rendering tests; wording "conforms to the Dockerfile standard, version 1" |
| P2-6 | `exits.py`: 0, 1, 2, 3 | none | Constants and a test |
| P2-7 | `rules/registry.py` | P2-3 | Lists no rule yet. |
| P2-8 | `orchestrator.py` runs every rule on every file and joins findings to the catalogue. It orders them by stage, line, column and rule. An exception is exit 3. | P2-3, P2-4, P2-5 | Tests with fake rules: a raising rule, a not-applicable rule, ordering |
| P2-9 | `cli.py`, `__main__.py`: `check --root DIR [--format text\|json] FILE...`, `rules`, `explain`, `version`; no option names a rule or a limit | P2-1, P2-8 | End-to-end tests for each exit code |

### Phase 3. Structure (STRUCT, 7 rules)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P3-1 | STRUCT-001, STRUCT-002, STRUCT-003, STRUCT-004 | P2-9 | Golden samples for every clause; `test_corpus.py` passes for them. |
| P3-2 | STRUCT-005 (BuildKit syntax needs the directive), STRUCT-006 (`ONBUILD`) | P3-1 | As above |
| P3-3 | STRUCT-007 (Windows unsupported) and the target guard shown end to end | P3-2, F-6 | A Windows file reports STRUCT-007 only; every Linux rule is not applicable. |

### Phase 4. Base images, stages, users, commands (BASE 4, STAGE 2, USER 2, CMD 3 = 11 rules)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P4-1 | BASE-001 to BASE-004 | F-3 | Golden samples; corpus |
| P4-2 | STAGE-001, STAGE-002 | F-2 | As above |
| P4-3 | USER-001, USER-002 | F-2 | As above |
| P4-4 | CMD-001 to CMD-003 | P2-3 | As above |

### Phase 5. Packages, copying, layers (PKG 7, COPY 3, LAYER 1 = 11 rules)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P5-1 | PKG-001 to PKG-003 (apt) | F-4 | Golden samples; corpus |
| P5-2 | PKG-004 to PKG-007 (pip, npm, apk, go) | F-4 | As above |
| P5-3 | COPY-001 to COPY-003 | F-2 | As above |
| P5-4 | LAYER-001 | F-2, F-4 | As above, with the manifest list of dependency files |

### Phase 6. Shell in RUN (RUN, 9 rules)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P6-1 | RUN-001, RUN-002, RUN-003 (size, branches and loops, here-documents) | F-4 | Golden samples; corpus; the near-miss with exactly five commands |
| P6-2 | RUN-004, RUN-005, RUN-006, RUN-007 (pipe into a shell, `eval`, `sudo`, `cd`) | F-4 | As above; a pipe into `sha256sum` passes. |
| P6-3 | RUN-008 (a download is verified in the same `RUN`) and RUN-009 (a pipe needs `pipefail` from a `SHELL` in the stage or the stage it is built from) | F-4, F-2 | As above; a package named `curl` is not a fetch; a pipe inside quotes is not a pipe. |

### Phase 7. Secrets, health checks, labels, environment, modes, working directory (SEC 6, HLTH 1, LABEL 1, ENV 2, MODE 1, MISC 3 = 14 rules)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P7-1 | SEC-001 to SEC-006. SEC-005 covers a secret on a command line, with the flag-value exemption. SEC-006 covers verification not being switched off. | F-5 | Golden samples; corpus; the lookalike, checksum and secret-by-reference near-misses |
| P7-2 | HLTH-001, LABEL-001 | P2-3 | As above |
| P7-3 | ENV-001, ENV-002 | F-2 | As above |
| P7-4 | MODE-001, MISC-001 to MISC-003 | F-2, F-4 | As above |

### Phase 8. Acceptance

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P8-1 | `testdata/comfort/` holds the standard's examples (sections 1.1 to 1.4) as files. This step also adds `test_comfort.py` and `make py-run`. | P7-4 | Every file reports no finding (acceptance criteria AC13 and AC21). |
| P8-2 | `docker/corpus/make_failures.py` writes `expected.json`. `test_corpus.py` runs the 132 files (test strategy, section 6), and `paper_audit.py` is deleted. | P7-4 | All five sets behave as the manifest says. The three dropped-rule failures are recorded. |
| P8-3 | Determinism, safety, encoding and limits tests (`test_determinism`, `test_safety`, `test_encoding`, `test_limits`) | P2-9 | All pass; the safety trace shows no file or network access. |
| P8-4 | Snapshot of the comfort corpus verdict (`make py-snapshot`) | P8-1 | Byte-identical on repeat |
| P8-5 | Coverage to 100 per cent, lines and branches; `tests/test_branches_*.py` where needed | P8-3 | `make py-coverage` and `make py-branch` report 100 per cent. |
| P8-6 | Drift: `standard.py` lists against rule texts; the standard's tables against `rules.json` (`test_standard_docs.py`) | P7-4 | Tables are generated, not edited. |

### Phase 9. Build, CI and release

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P9-1 | `tools/build_zipapp.py` and `make py-build` give `dist/dockerfilecheck.pyz` and its Secure Hash Algorithm 256 (SHA-256). `test_build.py` checks the same bytes twice, and a run from another folder with `python3 -I`. | P8-5 | Reproducible; AC15, AC17 |
| P9-2 | `.github/workflows/dockerfile-test.yml` (jobs `test` and `clean`) | P9-1 | Green on a pull request |
| P9-3 | `docker/README.md` (use, develop, add a rule). This step also covers `docker/CHANGELOG.md` and `docs/releasing.md`, and it updates the root README and `CLAUDE.md`. | P9-1 | `test_docs_current` passes in Bash. |
| P9-4 | Release tooling as Compose decision 015. It has `tools/bump_version.py`, `release_pack.py`, `release.py` and `plugin_install.py`. The Makefile targets are `bump`, `versions` and `release`. The workflow is `.github/workflows/dockerfile-release.yml`. | P9-1 | Tests against fakes; a dry run stops at the right guard. |
| P9-5 | `make py-release`: the whole pyramid in order | P9-4 | Passes on a clean tree. |

### Phase 10. Plugin and validation

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P10-1 | Claude plugin `dockerfile-standard`: skills `dockerfile-standard` and `dockerfile-check` (the secrets pattern, simple shell versus a script, common fixes), the wrapper and the optional hook, built by `make plugin-build`; a test runs the skill's examples through every rule | P9-1 | As for the Compose plugin (Compose decision 012) |
| P10-2 | **Validation with real files** (Jon, 21 November 2026). Run the finished checker over real public Dockerfiles. Record each source URL, commit and licence in `docker/corpus/SOURCES.md`. Review every finding for a false positive or a miss. | P9-1 | A written report; any rule change goes to Jon. |
| P10-3 | **Cross-check with Docker** on a machine that has it. Run `docker buildx build --check` over the corpus, compare on the eight overlapping rules and verify the Docker rule names in the standard. | P9-1 | Differences listed and each settled |
| P10-4 | Bash scripts called from corpus Dockerfiles (`docker/corpus/scripts/`) checked by the Bash checker as part of the suite or a make target | P8-2 | Reports conforming, as on 21 November 2026. |

## 4. Milestones

| Milestone | Reached when |
| --- | --- |
| M0 Approved | Reached 21 November 2026: the standard, decisions 002 to 006 (PRD v1.6), the design, the test strategy and this plan are approved. |
| M1 It parses | Phase 1: every corpus file parses to a tree or a `ParseError`. |
| M2 It judges | Phases 2 and 3: the CLI gives a verdict, with the structure rules. |
| M3 Rules complete | Phases 4 to 7: 52 rules, the corpus contract passing |
| M4 Proved | Phase 8: comfort corpus, determinism, safety, 100 per cent coverage |
| M5 Releasable | Phase 9: reproducible file, continuous integration (CI) green, release tooling |
| M6 Validated | Phase 10: real files and Docker cross-check reviewed |

## 5. Open items

| Item | Needs | Owner |
| --- | --- | --- |
| The PRD amendment for embedded shell (decision 002) | Approved and applied (PRD v1.6) | done |
| A rule that a `RUN` with a pipe needs `pipefail` | Decided: RUN-009, with a failing corpus file | done |
| Decisions 003 to 006 | Approved 21 November 2026 | done |
| Clause lists | Written in phases 3 to 7 with each family; Jon reviews them. | Jon |
| Docker's rule names | Verified at P10-3 | after the build |
| A Windows profile | Only when Jon asks (decision 006) | Jon |

## 6. Status (21 November 2026)

Phases A (the sample corpus), B (the standard, 52 rules) and C (this document, the solution design, the test strategy, decisions 002 to 006) are done and approved. Work is on `feature/dockerfile-checker`.

| Phase | State |
| --- | --- |
| 0 Tooling | **Built 21 November 2026**, except P0-2 (golden runner) and P0-5 (registry test). They need the orchestrator and the rule base (phase 2). Done: P0-1 (the Makefile has `py-test`, `py-test-log`, `py-coverage`, `py-branch` and `py-clauses`). The targets `py-run`, `py-docs`, `py-snapshot`, `py-build` and the release targets are added by the phase that builds what they run, so none can report success before it means anything. That is a change from this plan. P0-3 (`tools/make_clauses.py`, tested). P0-4 (`tests/test_architecture.py`, with the new check that no module under `rules/` imports `re`). P0-6 (`tools/coverage.py`, `tools/branch.py`; the branch tool now reports 100 per cent when there is no decision to take). The package skeleton is `dockerfilecheck/__init__.py` and `version.py` (0.1.0-dev); 14 tests; line and branch coverage 100 per cent. |
| 1 Tree and parser | **Built 22 November 2026**: P1-1 to P1-8. `parser/` has `tree`, `errors`, `lines`, `directives`, `jsonform`, `shell`, `instructions`, `heredoc` and `parser`; `standard.py` holds the instruction list, the flag and here-document instruction lists, the shell keywords and the nesting limit (the other house lists follow in F-1). All 132 corpus files parse, and only `F-PARSE-02` (the misspelt `RUM`) gives a `ParseError`. Changes from this plan: a here-document opener is found by the shell tokeniser (so quotes are honoured) and its body is read by `heredoc.py` afterwards. The tokeniser raises the nesting `ParseError` itself. Commands are reported in the order written, an inner command after the command that holds it. A continuation at the end of the file is a `ParseError` (STRUCT-001). 82 tests in all; line and branch coverage 100 per cent. |
| 0b Shared facts | **Built 22 November 2026**: F-1 to F-6 (`standard.py` lists, `stages.py`, `images.py`, `shellfacts.py`, `sensitive.py`, `target.py`). A change from this plan. The F-1 drift test reads the standard's text, because `rules.json` does not exist until phase 2. It moves to the catalogue in P8-6. 107 tests in all; line and branch coverage 100 per cent. |
| 2 Source, verdict, orchestrator, CLI | **Built 22 November 2026**: P2-1 to P2-9, and with them P0-2 (the golden runner `tests/test_golden.py`, with `tests/test_clauses.py`) and P0-5 (`tests/test_registry.py`). Same pattern and tests as the Compose checker: `sources`, `catalogue` (`targets` field instead of tiers and profile), `rules/base` (`Rule`, `TreeRule`, `StageRule`, `InstructionRule`, `RunRule`), `deadline`, `exits`, `verdict` (a `target` per file, no env files), `orchestrator`, `cli`. `rules.json` has the standard header, the eight principles and no rules yet, and the registry is empty; the first rule family fills both. Changes from this plan: the target guard is the orchestrator's (it holds the catalogue), not the base class's. The file's parse runs under the per-file deadline in `sources.load`. An instruction rule returns `Outcome(True, findings)` and is applicable when any instruction of its keyword was judged. 202 tests in all; line and branch coverage 100 per cent. |
| 3 Structure (STRUCT, 7 rules) | **Built 22 November 2026**: P3-1 to P3-3 in one commit. The first family in `rules.json` was imported from the approved standard. Its text, reason, fix and principles are unchanged, and the generated table equals the hand-written one. The commit also has the registry, `tools/clauses/v1_01_struct.py` (29 clauses), the golden samples and `tests/test_struct.py`. It also has the corpus oracle (`tests/test_corpus.py` with `corpus/expected.json`, which names the rules each corpus file should break and grows with each family). `tools/standard_docs.py` and `make py-docs` are added. A table whose family is not built yet is left as written. This is a change from the Compose tool, which refuses it. P8-6 makes it strict again. `target.py` gains `windows_location`. STRUCT-005 and STRUCT-006 are `linux`; a Windows file reports only STRUCT-007 (tested end to end). 249 tests in all; line and branch coverage 100 per cent. |
| 4 Base images, stages, users, commands (11 rules) | **Built 22 November 2026**: P4-1 to P4-4 in one commit. BASE-001 to BASE-004, STAGE-001, STAGE-002, USER-001, USER-002, CMD-001 to CMD-003, all `linux`, stage 3; `tools/clauses/v1_02_base_stage_user_cmd.py` (39 clauses); `corpus/expected.json` now lists the 30 files that break these rules (every good and near-miss file is clean). One reading to confirm, not a change of text: BASE-003 judges only a tag that names a release. So `python` is BASE-001's, `python:latest` is BASE-002's and `python:3` is BASE-003's. One defect gives one finding (tested). 278 tests in all; line and branch coverage 100 per cent. |
| 5 Packages, copying, layers (11 rules) | **Built 22 November 2026**: P5-1 to P5-4 in one commit. PKG-001 to PKG-007 (stage 4), COPY-001 to COPY-003 and LAYER-001 (stage 3), all `linux`; `tools/clauses/v1_03_pkg_copy_layer.py` (37 clauses); `corpus/expected.json` extended (no good or near-miss file reports any of them). `shellfacts` gains `call`, `calls` and `operands` (`pip3` and `python -m pip` are `pip`). Readings to confirm. None is a change of text. PKG-003 flags an `apt-get update` whose RUN has no `apt-get install`. PKG-005 is literal, so `npm install -g tool` also fails. LAYER-001 flags the first whole-context `COPY .` of a stage when a dependency install (pip with a requirements file or named packages, npm, yarn, bundle, `go mod download`, `cargo fetch`, a Maven dependency goal) follows it and none came before. `pip install .` after the copy is fine. 308 tests in all; line and branch coverage 100 per cent. |
| 6 Shell in RUN (9 rules) | **Built 22 November 2026**: P6-1 to P6-3 in one commit. RUN-001 to RUN-009 (stage 4, `linux`, `RunRule`: judged only under `/bin/sh` or bash), `tools/clauses/v1_04_run.py` (30 clauses), `corpus/expected.json` extended. No good or near-miss file reports a RUN rule (the five-command near-miss N-03 and the checksum near-miss N-01 pass). A finding names the construct or the fact, never the command, a URL or a here-document body (tested). Readings to confirm. None is a change of text. RUN-001 counts the commands inside `$(...)` and backticks as well as the chained ones. RUN-008 accepts `sha256sum`, `sha512sum` or `gpg --verify` anywhere in the same RUN. RUN-009 looks only at `SHELL` (not `set -o pipefail`). The corpus has no file whose only defect is an unchecked download. RUN-008 is proved by the golden samples. It is also proved by the files whose `curl` also fails another rule (F-RUN-01, F-SEC-09, F-SEC-10). A dedicated failure file is Jon's to ask for. 328 tests in all; line and branch coverage 100 per cent. |
| 7 Secrets, health checks, labels, environment, modes, working directory (14 rules) | **Built 22 November 2026**: P7-1 to P7-4 in one commit. SEC-001 to SEC-006, HLTH-001, LABEL-001, ENV-001, ENV-002, MODE-001 and MISC-001 to MISC-003 are all `linux`. They are at stage 4, except LABEL-001 and ENV-001 (stage 2) and ENV-002 and MISC (stage 3). `tools/clauses/v1_05_sec_and_the_rest.py` has 66 clauses. The corpus contract now covers all 52 rules. Every good and near-miss file is clean, and the lookalike, checksum, location-ending and secret-by-reference near-misses N-04, N-05, N-11 and N-12 pass. **All 52 rules are built and every table of the standard is generated from `rules.json`** (tested). `tests/test_no_secret_in_output.py` plants one marker in every value position of a file that breaks 32 rules and of three unreadable files, and finds it in no text, JSON or error output. A finding names the instruction, variable, header or flag, never a value. New facts: `parser/shell.split_words`, `stages.declarations`, `sensitive.has_url_credentials`, `names.py` (Compose's DNS-label fact, own copy). Readings to confirm. None is a change of text. SEC-002 treats a `$` password as a reference, not a literal. SEC-003 matches the file name (`.env.example` is another file) and ignores `COPY --from`. SEC-006 reads `curl -k` also as a short-option cluster such as `-sk`. It also reads `GIT_SSL_NO_VERIFY` as switched off, whatever its value. MODE-001 flags any mode with the world-write bit (`666`, `1777`), not only `777`. MISC-001 and MISC-002 treat a path starting with `$` as possibly absolute. ENV-002 counts an `ENV` of the same name as a declaration. 363 tests in all; line and branch coverage 100 per cent. |
| 8 Acceptance | **Built 22 November 2026**: P8-1 to P8-6 in one commit. `testdata/comfort/` holds the four examples of the standard (sections 1.1 to 1.4) as files, a test checks they equal the standard's blocks. All four pass every rule, and the verdict is the recorded `expected.json` (`make py-run`, `make py-snapshot`); the bad example of section 1.5 fails every rule its comments name. `tests/test_corpus.py` runs the 132 files against `corpus/expected.json`: the 49 good and near-miss files are clean, every failure file is reported, and the three dropped-rule failures (F-CMD-04, F-HLTH-01, F-STAGE-03) are recorded in the test and report nothing. `test_determinism`, `test_encoding` and `test_limits` are added. `test_limits` covers 64 and 65 levels, large input and the 5-second limit with a controlled clock. `test_safety` opens no file but the checked one and `rules.json`. It has no network or process, writes nothing, and does not honour `# check=skip=` or disable comments. The drift test of the house lists now reads `rules.json`. This is a change from this plan. The `expected.json` of the corpus stays hand-kept, since it names rules that the generator does not know. `corpus/paper_audit.py` is still in the tree because the safety check of the tool refused its removal. Jon to delete it (`git rm docker/corpus/paper_audit.py`). 405 tests in all; line and branch coverage 100 per cent. |
| 9 Build, CI and release | **Built 23 November 2026**: P9-1 to P9-5 in one commit. `tools/build_zipapp.py` and `make py-build` give `dist/dockerfilecheck.pyz` and its SHA-256 (same bytes on every build; runs from another folder with `python3 -I`; `tests/test_build.py`, `make release-check`). `.github/workflows/dockerfile-test.yml` (jobs `test` and `clean`) and `dockerfile-release.yml` are added. `docker/README.md`, `docker/CHANGELOG.md` (the `0.1.0` entry, dated when the release is made), `docs/releasing.md`, the root README and `CLAUDE.md` are updated. `tools/t.py dockerfile [--coverage]` is added. The release tools `bump_version`, `release_pack` and `release` follow Dockerfile decision 007. That decision is a note, written because the plan asked for the pattern of Compose decision 015 (Jon to confirm). The tools are tested against fakes. `make py-release` runs the whole pyramid. This is a change from this plan. `plugin_install.py`, the plugin archive and `plugin-build` wait for the plugin (P10-1). The version in the tree is `0.1.0` (not `-dev`), so that `make versions` works. `docker/corpus/paper_audit.py` is deleted. CI is not yet run on a pull request. 438 tests in all; line and branch coverage 100 per cent. |
| 10 Plugin and validation | **Partly done 23 November 2026.** P10-3 (the cross-check with Docker) is done: `tools/docker_cross_check.py` ran `docker buildx build --check` over all 136 files. The record is `corpus/docker-check.json`, the findings are in `docs/design/dockerfile-checker-docker-cross-check.md`, and `tests/test_docker_cross_check.py` keeps the agreement as reviewed. Every difference is settled (the nine Docker check names are real), and the two findings about the corpus and the standard's large example (a tag that does not exist, a non-numeric `--chown`) are fixed. P10-2 (real public Dockerfiles) is **not done, by Jon's decision of 23 November 2026**. P10-1 (the plugin) is done. It has decision 008, `plugin/`, `tools/build_plugin.py`, `tools/plugin_install.py`, `make plugin-build`, `make plugin-install` and the release archive. Its tests are `tests/test_plugin.py` and `tests/test_plugin_skills.py`. Every example the skills teach conforms to all 52 rules. It is not yet installed in Claude Code. Jon runs `make plugin-install`. P10-4 is done. `make py-scripts` runs the Bash checker as a separate process. This flavour never imports it. The checker runs on the four scripts in `corpus/scripts/`, which the corpus Dockerfiles and the standard's section 1.4 example copy in. All four conform to the Bash standard version 8. `make py-scripts` is in `make py-release` and in the CI job `test`. Only P10-2 (real public Dockerfiles; Jon has none at the moment) remains. 475 tests in all (after the PKG-005 narrowing of 23 November 2026, approved by Jon: only an `npm install` that names no package is judged); line and branch coverage 100 per cent. |

## 7. References

- Solution design: [dockerfile-checker-solution-design.md](dockerfile-checker-solution-design.md). Test strategy: [dockerfile-checker-test-strategy.md](dockerfile-checker-test-strategy.md)
- Standard: [dockerfile-standard.md](../dockerfile-standard.md). Decisions: `docker/docs/decisions/`
- Compose delivery plan: `docker-compose/docs/design/compose-checker-delivery-plan.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
