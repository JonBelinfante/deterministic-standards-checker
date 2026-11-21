# Dockerfile checker: delivery plan

Version 0.1, 21 November 2026 (draft for review; phase C). Nothing is built. Jon approved the standard and decisions 002 to 006 on 21 November 2026 (PRD v1.6); no phase may start until he approves the design, the test strategy and this plan. The plan follows the Compose delivery plan (`docker-compose/docs/design/compose-checker-delivery-plan.md`) and the module design of the solution design, section 4.

## 1. Rules for every commit

- **One phase per commit and push** (Jon, 15 November 2026). Finish every task in a phase, keep `make py-test` green, then commit and push once. The commit message lists the task IDs and any change from this plan.
- **Green at every commit.** `make py-test` passes after each commit. No commit leaves a test skipped or failing.
- **A rule commit contains** its class, its golden pass and fail samples for every clause in `tools/clauses/`, its row in `expected.json` (the corpus contract), and its test class. It does not touch other rules.
- **Rule text changes** go to `rules.json` and `make py-docs` in the same commit, with the standard's version history updated. A rule's text or behaviour changes only with Jon's approval and a changelog entry (Bash decision 010).
- **No commit without Jon's go-ahead.** Work is done on a feature branch (`feature/dockerfile-checker`); nothing is pushed or merged without a request.
- **Rules import only the base and shared facts** (solution design, 4.4). A rule commit adds its registry entry; a test fails if a rule imports another rule or a module above its layer.
- **Interfaces before implementations.** A commit that adds a new kind of thing (a rule hook, a parser construct) adds its interface and its test in the same commit as its first user.
- **Neither Bash nor Compose is touched.** Any commit that changes `bash/` or `docker-compose/` is out of scope (decision 003).
- **The corpus is the oracle.** After each rule phase, `test_corpus.py` must pass for the rules built so far; a rule that fires on a good file, or does not fire on its failing file, is wrong until shown otherwise.

## 2. Dependency overview

```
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
|---|---|---|
| A. Parser | P1-2 to P1-8 | P1-1 |
| B. Facts | F-2 to F-6 | P1-1 |

Everything that produces a verdict (rules, golden tests, the CLI) waits for the orchestrator (P2-8).

**Critical path:** P1-1 → P1-2 → P1-3 → P1-4 → P1-6 → P2-1 → P2-2 → P2-4 → P2-8 → P2-9 → P3 (STRUCT is the first rule family) → P4 → P5 → P6 → P7 → P8 → P9 → P10.

## 3. Tasks

### Phase 0. Tooling

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P0-1 | Makefile targets: `py-test`, `py-test-log`, `py-run`, `py-docs`, `py-clauses`, `py-snapshot`, `py-coverage`, `py-branch`; `py-build` placeholder | none | `make py-test` runs `unittest discover` and passes |
| P0-2 | Golden runner `tests/test_golden.py`: for each rule in the catalogue, runs every `pass/` and `fail/` sample under the rule's target and checks the named rule's result | P2-8 | Fails if a rule has no sample, or a sample gives the wrong result |
| P0-3 | `tools/make_clauses.py`: writes `testdata/golden/DKF-<ID>/clauses.txt` from `tools/clauses/*.py`; stops if a named sample is missing | none | Output matches the Bash and Compose format; a test checks it |
| P0-4 | `tests/test_architecture.py`: an explicit table of allowed imports per module (solution design 4.4); no import of `bashcheck` or `composecheck`; no banned module (clock, network, process, environment) outside `deadline.py`; `float` and `eval` not used; `re` not imported in `rules/` | none | Test fails for any other import |
| P0-5 | `tests/test_registry.py`: every rule in the registry is a subclass of one hook base (`Rule`, `TreeRule`, `StageRule`, `InstructionRule`), overrides one hook, and never overrides `check`; every catalogue rule is registered | P2-3 | Test fails for a missing or doubled rule |
| P0-6 | `tools/coverage.py` and `tools/branch.py`: the flavour's own copies of the line and arc coverage tools | none | `make py-coverage` and `make py-branch` run and report |

### Phase 0b. Shared structure (solution design, section 4)

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| F-1 | `standard.py`: the house lists (instructions, sensitive words, location and checksum endings, secrets file names, administration ports, the tag pattern, the five-command limit, the shell keywords) and a drift test that each list appears in its rule text in `rules.json` | P0-1 | Drift test fails if a list and its text disagree |
| F-2 | `stages.py`: stages, names, base references, the final stage, global and stage `ARG`s, the `WORKDIR` known at each point (inherited from a named stage) | P1-6 | Unit tests on the corpus files with several stages (02, 08, 37, 59, 63) |
| F-3 | `images.py`: parse a reference (registry, name, tag, digest), resolve with `ARG` defaults, decide *pinned* (major.minor, date stamp or digest) | P1-6 | A table of 60 references, including `${V}`, `scratch`, digests and distroless |
| F-4 | `shellfacts.py`: for a `RUN`, the number of commands, the constructs, the pipes and what they pipe into, the words of interest, and whether the effective shell is `/bin/sh` or bash | P1-7 | The table of command lines of the test strategy, section 5 |
| F-5 | `sensitive.py`: sensitive name, location and checksum endings | F-1 | Cases from SEC-001 and the near-miss corpus |
| F-6 | `target.py`: `linux` or `windows` from the base image and the `escape` directive | P1-6 | Corpus files 01 and F-STRUCT-07 |

### Phase 1. Tree and parser (track A)

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P1-1 | `parser/tree.py`: `Dockerfile`, `Stage`, `Instruction`, `Flag`, `Heredoc`, `ShellCommand` with positions; `parser/errors.py` | none | Unit tests construct and read the tree |
| P1-2 | `parser/lines.py`: physical lines, continuations, the escape character, comment lines dropped inside a continued instruction | P1-1 | Section 5 cases for continuations and comments |
| P1-3 | `parser/directives.py`: `syntax`, `escape`, `check` read from the top only; a bad `escape` value is an error | P1-2 | Section 5 cases for directives |
| P1-4 | `parser/instructions.py`: the eighteen instructions, case-insensitive keyword, flags in any order, `ONBUILD` one level, unknown keyword an error | P1-3 | Section 5 cases |
| P1-5 | `parser/jsonform.py`: exec form versus shell form as Docker does | P1-4 | Section 5 cases for arrays |
| P1-6 | `parser/heredoc.py` and `parser/parser.py`: here-document bodies for `RUN`, `COPY`, `ADD`; the one entry point; stages assembled; the 64-level nesting count and the deadline checkpoint | P1-5 | The 124 corpus files all parse to a tree or a `ParseError`, never another exception |
| P1-7 | `parser/shell.py`: the tokeniser for a shell-form `RUN` (commands, pipes, quotes, `$(...)`, backticks, the listed constructs) | P1-4 | The table of 60 or more command lines; nothing is expanded or run |
| P1-8 | Random-input test: any bytes give a tree or a `ParseError` | P1-6 | Seeded, 10,000 cases |

### Phase 2. Source, verdict, orchestrator, CLI

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P2-1 | `sources.py`: read files (relative to the root, sorted, repeated once), parse each once, keep bytes, text, tree or error | P1-6 | Missing, unreadable and outside-root files are exit 2 |
| P2-2 | `catalogue.py` and `data/rules.json` (empty list at first): rule text, why, fix, principles, stage, target; the standard header | none | Loads; a test checks the shape for every entry |
| P2-3 | `rules/base.py`: `Rule`, `TreeRule`, `StageRule`, `InstructionRule`, `RunRule`, `Outcome`, `Finding`; the parse guard, the target guard, `final_only` | P1-6, F-6 | Unit tests on a fake rule of each hook |
| P2-4 | `deadline.py`: the per-file 5-second limit with a clock that tests control | none | Boundary tests (exactly 5 s passes, just over does not) |
| P2-5 | `verdict.py`: result, header, text and JSON rendering; no nested location; the `target` of each file | P2-2 | Rendering tests; wording "conforms to the Dockerfile standard, version 1" |
| P2-6 | `exits.py`: 0, 1, 2, 3 | none | Constants and a test |
| P2-7 | `rules/registry.py` | P2-3 | Lists no rule yet |
| P2-8 | `orchestrator.py`: run every rule on every file, join findings to the catalogue, order by stage, line, column, rule; an exception is exit 3 | P2-3, P2-4, P2-5 | Tests with fake rules: a raising rule, a not-applicable rule, ordering |
| P2-9 | `cli.py`, `__main__.py`: `check --root DIR [--format text\|json] FILE...`, `rules`, `explain`, `version`; no option names a rule or a limit | P2-1, P2-8 | End-to-end tests for each exit code |

### Phase 3. Structure (STRUCT, 7 rules)

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P3-1 | STRUCT-001, STRUCT-002, STRUCT-003, STRUCT-004 | P2-9 | Golden samples for every clause; `test_corpus.py` passes for them |
| P3-2 | STRUCT-005 (BuildKit syntax needs the directive), STRUCT-006 (`ONBUILD`) | P3-1 | As above |
| P3-3 | STRUCT-007 (Windows unsupported) and the target guard shown end to end | P3-2, F-6 | A Windows file reports STRUCT-007 only; every Linux rule is not applicable |

### Phase 4. Base images, stages, users, commands (BASE 4, STAGE 2, USER 2, CMD 3 = 11 rules)

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P4-1 | BASE-001 to BASE-004 | F-3 | Golden samples; corpus |
| P4-2 | STAGE-001, STAGE-002 | F-2 | As above |
| P4-3 | USER-001, USER-002 | F-2 | As above |
| P4-4 | CMD-001 to CMD-003 | P2-3 | As above |

### Phase 5. Packages, copying, layers (PKG 7, COPY 3, LAYER 1 = 11 rules)

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P5-1 | PKG-001 to PKG-003 (apt) | F-4 | Golden samples; corpus |
| P5-2 | PKG-004 to PKG-007 (pip, npm, apk, go) | F-4 | As above |
| P5-3 | COPY-001 to COPY-003 | F-2 | As above |
| P5-4 | LAYER-001 | F-2, F-4 | As above, with the manifest list of dependency files |

### Phase 6. Shell in RUN (RUN, 9 rules)

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P6-1 | RUN-001, RUN-002, RUN-003 (size, branches and loops, here-documents) | F-4 | Golden samples; corpus; the near-miss with exactly five commands |
| P6-2 | RUN-004, RUN-005, RUN-006, RUN-007 (pipe into a shell, `eval`, `sudo`, `cd`) | F-4 | As above; a pipe into `sha256sum` passes |
| P6-3 | RUN-008 (a download is verified in the same `RUN`) and RUN-009 (a pipe needs `pipefail` from a `SHELL` in the stage or the stage it is built from) | F-4, F-2 | As above; a package named `curl` is not a fetch; a pipe inside quotes is not a pipe |

### Phase 7. Secrets, health checks, labels, environment, modes, working directory (SEC 6, HLTH 1, LABEL 1, ENV 2, MODE 1, MISC 3 = 14 rules)

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P7-1 | SEC-001 to SEC-006 (SEC-005: a secret on a command line, with the flag-value exemption; SEC-006: verification not switched off) | F-5 | Golden samples; corpus; the lookalike, checksum and secret-by-reference near-misses |
| P7-2 | HLTH-001, LABEL-001 | P2-3 | As above |
| P7-3 | ENV-001, ENV-002 | F-2 | As above |
| P7-4 | MODE-001, MISC-001 to MISC-003 | F-2, F-4 | As above |

### Phase 8. Acceptance

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P8-1 | `testdata/comfort/`: the standard's examples (sections 1.1 to 1.4) as files; `test_comfort.py`; `make py-run` | P7-4 | Every file reports no finding (AC13, AC21) |
| P8-2 | `docker/corpus/make_failures.py` writes `expected.json`; `test_corpus.py` runs the 132 files (test strategy, section 6); `paper_audit.py` is deleted | P7-4 | All five sets behave as the manifest says; the three dropped-rule failures are recorded |
| P8-3 | Determinism, safety, encoding and limits tests (`test_determinism`, `test_safety`, `test_encoding`, `test_limits`) | P2-9 | All pass; the safety trace shows no file or network access |
| P8-4 | Snapshot of the comfort corpus verdict (`make py-snapshot`) | P8-1 | Byte-identical on repeat |
| P8-5 | Coverage to 100 per cent, lines and branches; `tests/test_branches_*.py` where needed | P8-3 | `make py-coverage` and `make py-branch` report 100 per cent |
| P8-6 | Drift: `standard.py` lists against rule texts; the standard's tables against `rules.json` (`test_standard_docs.py`) | P7-4 | Tables are generated, not edited |

### Phase 9. Build, CI and release

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P9-1 | `tools/build_zipapp.py`, `make py-build`: `dist/dockerfilecheck.pyz` and its SHA-256; `test_build.py` (same bytes twice, runs from another folder with `python3 -I`) | P8-5 | Reproducible; AC15, AC17 |
| P9-2 | `.github/workflows/dockerfile-test.yml` (jobs `test` and `clean`) | P9-1 | Green on a pull request |
| P9-3 | `docker/README.md` (use, develop, add a rule); `docker/CHANGELOG.md`; root README and `CLAUDE.md` updated; `docs/releasing.md` | P9-1 | `test_docs_current` passes in Bash |
| P9-4 | Release tooling as Compose decision 015: `tools/bump_version.py`, `release_pack.py`, `release.py`, `plugin_install.py`; Makefile targets `bump`, `versions`, `release`; `.github/workflows/dockerfile-release.yml` | P9-1 | Tests against fakes; a dry run stops at the right guard |
| P9-5 | `make py-release`: the whole pyramid in order | P9-4 | Passes on a clean tree |

### Phase 10. Plugin and validation

| ID | Commit | Depends on | Done when |
|---|---|---|---|
| P10-1 | Claude plugin `dockerfile-standard`: skills `dockerfile-standard` and `dockerfile-check` (the secrets pattern, simple shell versus a script, common fixes), the wrapper and the optional hook, built by `make plugin-build`; a test runs the skill's examples through every rule | P9-1 | As for the Compose plugin (Compose decision 012) |
| P10-2 | **Validation with real files** (Jon, 21 November 2026): run the finished checker over real public Dockerfiles, each with source URL, commit and licence recorded in `docker/corpus/SOURCES.md`; review every finding for a false positive or a miss | P9-1 | A written report; any rule change goes to Jon |
| P10-3 | **Cross-check with Docker** on a machine that has it: `docker buildx build --check` over the corpus; compare on the eight overlapping rules; verify the Docker rule names in the standard | P9-1 | Differences listed and each settled |
| P10-4 | Bash scripts called from corpus Dockerfiles (`docker/corpus/scripts/`) checked by the Bash checker as part of the suite or a make target | P8-2 | Reports conforming, as on 21 November 2026 |

## 4. Milestones

| Milestone | Reached when |
|---|---|
| M0 Approved | Decisions 002 to 006 and the standard are approved (21 November 2026, PRD v1.6); Jon approves the design, the test strategy and this plan |
| M1 It parses | Phase 1: every corpus file parses to a tree or a `ParseError` |
| M2 It judges | Phases 2 and 3: the CLI gives a verdict, with the structure rules |
| M3 Rules complete | Phases 4 to 7: 52 rules, the corpus contract passing |
| M4 Proved | Phase 8: comfort corpus, determinism, safety, 100 per cent coverage |
| M5 Releasable | Phase 9: reproducible file, CI green, release tooling |
| M6 Validated | Phase 10: real files and Docker cross-check reviewed |

## 5. Open items

| Item | Needs | Owner |
|---|---|---|
| The PRD amendment for embedded shell (decision 002) | Approved and applied (PRD v1.6) | done |
| A rule that a `RUN` with a pipe needs `pipefail` | Decided: RUN-009, with a failing corpus file | done |
| Decisions 003 to 006 | Approved 21 November 2026 | done |
| Clause lists | Written in phases 3 to 7 with each family; Jon reviews them | Jon |
| Docker's rule names | Verified at P10-3 | after the build |
| A Windows profile | Only when Jon asks (decision 006) | Jon |

## 6. Status (21 November 2026)

Phase A (the sample corpus) and phase B (the standard, 52 rules) are done. Phase C is this document, the solution design, the test strategy and decisions 002 to 006; the decisions and the PRD amendment are approved, the three documents await Jon. Nothing in phases 0 to 10 is built.

## 7. References

- Solution design: [dockerfile-checker-solution-design.md](dockerfile-checker-solution-design.md); test strategy: [dockerfile-checker-test-strategy.md](dockerfile-checker-test-strategy.md)
- Standard: [dockerfile-standard.md](../dockerfile-standard.md); decisions: `docker/docs/decisions/`
- Compose delivery plan: `docker-compose/docs/design/compose-checker-delivery-plan.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
