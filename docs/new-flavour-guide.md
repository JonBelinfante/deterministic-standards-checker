# Building a new checker flavour: architecture, cookbook, tests and definition of done

<!-- toc -->

- [How to use this guide](#how-to-use-this-guide)
- [Part A. The architectural levels](#part-a-the-architectural-levels)
  - [Level 1. Governance: what may be built](#level-1-governance-what-may-be-built)
  - [Level 2. The repository: shared specification, separate code](#level-2-the-repository-shared-specification-separate-code)
  - [Level 3. The flavour folder](#level-3-the-flavour-folder)
  - [Level 4. The package: a six-layer staircase](#level-4-the-package-a-six-layer-staircase)
  - [Level 5. The rule model](#level-5-the-rule-model)
  - [Level 6. The contract: verdict, exit codes, determinism, safety](#level-6-the-contract-verdict-exit-codes-determinism-safety)
  - [Level 7. Delivery](#level-7-delivery)
  - [What is the same in every flavour, and what varies](#what-is-the-same-in-every-flavour-and-what-varies)
- [Part B. Cookbook: building a new flavour](#part-b-cookbook-building-a-new-flavour)
  - [Phase G. Governance: before any work](#phase-g-governance-before-any-work)
  - [Phase S. Write the standard](#phase-s-write-the-standard)
  - [Phase D. Design documents](#phase-d-design-documents)
  - [Naming conventions](#naming-conventions)
  - [Phase 0. Tooling and scaffold](#phase-0-tooling-and-scaffold)
  - [Phase 1. The parser (parallel with phases 2 and K)](#phase-1-the-parser-parallel-with-phases-2-and-k)
  - [Phase 2. Shared facts (parallel with phases 1 and K)](#phase-2-shared-facts-parallel-with-phases-1-and-k)
  - [Phase 3. Core](#phase-3-core)
  - [Phase K. Corpus (parallel with phases 1 to 3)](#phase-k-corpus-parallel-with-phases-1-to-3)
  - [Rule phases: the rule task template](#rule-phases-the-rule-task-template)
  - [Acceptance, build, release and plugin](#acceptance-build-release-and-plugin)
  - [How an agent takes one task](#how-an-agent-takes-one-task)
  - [Stop and raise](#stop-and-raise)
  - [Lessons from the four builds](#lessons-from-the-four-builds)
- [Part C. Test approach and definition of done](#part-c-test-approach-and-definition-of-done)
  - [C1. The argument in six steps](#c1-the-argument-in-six-steps)
  - [C2. Golden tests: the specification](#c2-golden-tests-the-specification)
  - [C3. The test pyramid](#c3-the-test-pyramid)
  - [C4. The standard set of test files](#c4-the-standard-set-of-test-files)
  - [C5. Whole files: comfort, corpus and oracles](#c5-whole-files-comfort-corpus-and-oracles)
  - [C6. Coverage](#c6-coverage)
  - [C7. Continuous integration](#c7-continuous-integration)
  - [C8. The release gate](#c8-the-release-gate)
  - [C9. Definition of done](#c9-definition-of-done)
  - [C10. Gaps to state honestly](#c10-gaps-to-state-honestly)
- [References](#references)

<!-- tocstop -->

Status: a design aid, written on 11 December 2026 from a review of the four released flavours (Bash, Docker Compose, Dockerfile and Python). It decides nothing. Where it recommends, the decision is still Jon Belinfante's, and the Product Requirements Document (PRD) and the decision notes stay authoritative. Figures (rule counts, test counts) are quoted from `CLAUDE.md` as of that date and will drift; read the live numbers there.

## How to use this guide

This guide is for an agent (or a person) asked to build a fifth flavour, for example Java, which the PRD names (section 8) and `CLAUDE.md` lists as "only when Jon asks". It has three parts:

- **Part A** describes the architectural levels that every flavour shares, and the points where flavours differ.
- **Part B** is a cookbook: the order of work, phase by phase, with the files to copy and the places outside the flavour folder that must change.
- **Part C** explains the test approach and how "done" is judged, for a task, a rule, a phase and a release.

Read in this order before starting:

1. `CLAUDE.md` (the standing rules; they override anything here).
2. `docs/deterministic-standards-constitution.md` (the eight principles).
3. `docs/prd-deterministic-standards-checker.md`, sections 6 and 8 to 12, 14 and 16.
4. This guide.
5. The design, test strategy and delivery plan of the **Python** flavour (`python/docs/design/`). They are the newest and the most complete. Use the **Compose** flavour (`docker-compose/`) as the smallest working example of the code.

Do not re-litigate a closed decision (PRD section 18, any `docs/decisions/` note, any flavour decision). Do not commit, push or release until Jon asks.

---

## Part A. The architectural levels

The design is a stack of levels. Each level is constrained by the one above it, and nothing below may change what a level above says.

```mermaid
flowchart TD
    L1["1. Governance: constitution, PRD, standard, decisions"] --> L2["2. Repository: one folder per flavour, shared tools, vendored coverage tool, CI rules"]
    L2 --> L3["3. Flavour folder: package, tests, testdata, tools, plugin, docs"]
    L3 --> L4["4. Package: a six-layer import staircase"]
    L4 --> L5["5. Rule model: base classes, Outcome and Finding, rules.json, catalogue, registry"]
    L5 --> L6["6. Contract: verdict, exit codes, determinism, safety"]
    L6 --> L7["7. Delivery: single .pyz file, checksum, Claude plugin, release"]
```

### Level 1. Governance: what may be built

Every line of code traces back through a chain of documents. Each document has one job.

| Document | Where | Its job |
| --- | --- | --- |
| Constitution | `docs/deterministic-standards-constitution.md` | The eight principles (P1 to P8) and the five-part test for admitting a rule. Shared by every flavour. |
| PRD | `docs/prd-deterministic-standards-checker.md` | The requirements: functional requirements F1 to F11, determinism (section 10), the verdict contract (section 11), configuration (section 12), flavour specifics (section 14), acceptance criteria AC1 to AC24 (section 16). |
| Standard | `<flavour>/docs/<flavour>-standard.md` | The rules: identifier (ID), text, principle, reason ("why") and fix. Approved by Jon. Its rule tables are generated from `rules.json`. |
| Decisions | `docs/decisions/` (repository) and `<flavour>/docs/decisions/` | One short note per choice. Closed once agreed. |
| Solution design | `<flavour>/docs/design/<flavour>-checker-solution-design.md` | How the checker is built, and (after the build) where the build differs. |
| Test strategy | `<flavour>/docs/design/<flavour>-checker-test-strategy.md` | How each requirement is proved, and the requirement-to-test table. |
| Delivery plan | `<flavour>/docs/design/<flavour>-checker-delivery-plan.md` | Phases and tasks, small enough for one agent run each. |
| Definition of done | `<flavour>/docs/definition-of-done.md` | The evidence that scope and quality were delivered, with Jon's sign-off. |

A new flavour also needs a **repository decision** and usually a **PRD amendment**. Python's were Repository decision 006 and PRD version 1.7, which added the Python part of section 14 and AC23 and AC24.

### Level 2. The repository: shared specification, separate code

- **One folder per flavour** (Bash decision 014): `bash/`, `docker-compose/`, `docker/`, `python/`.
- **Independence** (Compose decision 001, Dockerfile decision 003, Python decision 004). A flavour has its own copy of every module it needs and never imports another flavour's package. Only the *specification* is shared: the constitution, the PRD, the verdict contract, the exit codes and the shape of `rules.json`.
- **Shared tools, not shared product code.** `tools/` holds repository-wide tools (`t.py`, `ship.py`, `ship_release.py`, `changelog_check.py`, `complexity.py`, `test_drift.py`, `edit_text.py`). They know each flavour by name (see the touchpoint checklist in Part B).
- **One vendored development tool.** `vendor/python_code_coverage_check/` holds `covtrace`, the coverage tool, pinned by commit and checksum (Repository decision 004). It is not part of any checker.
- **Release tools are copies kept level.** Each flavour has its own `bump_version.py`, `release.py`, `release_pack.py` and `release_check.py`. `tools/test_drift.py` fails when the copies drift apart (Repository decision 002).
- **Continuous integration (CI) rules** (Repository decision 001): read-only tokens, actions pinned to a commit SHA, Dependabot for the pins.
- **Code quality rules for all Python in the repository.** Every function has a cyclomatic complexity of at most 8 (Repository decision 003). Every tracked Python file outside `vendor/`, `testdata/` and `corpus/` passes the Python checker, so each module starts with a `# python-kind:` line (see `docker-compose/composecheck/rules/base.py`).

### Level 3. The flavour folder

Every flavour has the same layout. The Compose folder is the clearest copy:

```text
<flavour>/
  <pkg>check/        the product (standard library only)
    data/rules.json  every rule's words: text, why, fix, principles, stage
    rules/           one class per rule; base.py, registry.py
  tests/             unittest only
  testdata/
    golden/<PREFIX>-<ID>/{pass,fail}/ and clauses.txt
    comfort/         whole reference files that must pass every rule
  corpus/            (Dockerfile, Python) a larger set of sample files with a recorded verdict
  tools/             clauses/, make_clauses.py, standard_docs.py, build_zipapp.py,
                     build_plugin.py, plugin_install.py, the release tools
  plugin/            source of the Claude plugin: .claude-plugin/plugin.json,
                     hooks/hooks.json, bin/check.py, skills/<name>-standard, skills/<name>-check
  docs/              the standard, design/, decisions/, definition-of-done.md, releasing.md
  Makefile, CHANGELOG.md, README.md
```

### Level 4. The package: a six-layer staircase

Inside the package, modules form a one-way staircase. A module may import only from layers below it. `tests/test_architecture.py` holds an explicit table of allowed imports for every module and fails on any other import, on any module missing from the table, and on banned modules and calls.

| Layer | Modules (typical) | Its one job | It must not |
| --- | --- | --- | --- |
| 1. Foundation | the parser package (`yaml/`, `parser/`, `outline/`, `syntax/`), `standard.py`, `exits.py`, `version.py` | Turn bytes into a tree with positions; hold the house lists and the exit codes | Know any rule; resolve, expand or run anything |
| 2. Input | `sources.py`, `catalogue.py`, `deadline.py` | Read the named files (only `sources` and `catalogue` open files); load rule words; own the only clock | Judge anything |
| 3. Shared facts | one module per question, for example `names`, `sensitive`, `stages`, `scopes`, `services` | Answer one question that several rules ask, once | Judge anything |
| 4. Rules | `rules/base.py`, `rules/<family>.py`, `rules/registry.py` | Say where one file breaks one rule | Read files, see another rule, read the clock or environment, or know the reason or fix |
| 5. Run | `orchestrator.py`, `verdict.py` | Run every rule on every file, join findings to the catalogue, sort; render text or JSON | Do input or output (orchestrator); know how a finding was found (verdict) |
| 6. Interface | `cli.py`, `__main__.py` | Arguments, output, exit codes; the only composition root | Judge anything |

Two rules of the staircase matter most:

- **A rule module never imports another rule module.** Shared logic goes into a shared-fact module, or into a helper inside `rules/` that the architecture table names (Compose's `rules/opaque` and `rules/undefined`; Bash's `<family>_shared.py`). Dockerfile has two accepted exceptions, recorded in its design (section 4.4). A new flavour should have none.
- **The parser imports nothing else of the checker**, so it can change without any rule changing, as long as the tree keeps its shape.

The SOLID principles are applied the same way in every design (section 4.3 or 4.4): a new rule is a new class plus one registry line (open/closed); every base class keeps the same `check` contract (Liskov); a rule gets only the part of the file it needs (interface segregation); the orchestrator is given the catalogue, the rule list and a deadline factory by the command line (dependency inversion), so tests can pass fakes.

### Level 5. The rule model

**A rule is one small class** with a `rule_id` and one hook. The base class owns `check` (marked `@final`), so a rule cannot override it, and the guards live in the base, so a rule author cannot forget them.

```mermaid
classDiagram
    class Rule { +rule_id +check(source) Outcome +check_source(source) Outcome }
    class TreeRule { +check_tree(tree, source) Outcome }
    class UnitRule { +check_unit(unit, ..., source) Outcome }
    class Outcome { +applicable +findings }
    class Finding { +line +column +detail }
    Rule <|-- TreeRule
    TreeRule <|-- UnitRule
    Rule ..> Outcome
    Outcome o-- Finding
```

`UnitRule` stands for the flavour's own walking base: `CommandRule` (Bash), `ServiceRule` (Compose), `StageRule`, `InstructionRule` and `RunRule` (Dockerfile), `TokenRule` and `NodeRule` (Python). Choose the units your language's rules most often judge, and put the walk in the base.

- `Outcome(applicable, findings)` and `Finding(line, column, detail)` are the only values a rule returns.
- **Not applicable** means "nothing here for this rule": no tree, another profile or target, or nothing to judge. It cannot fail a file and is listed under `rulesNotApplicable`. It is not a waiver.
- **Where versus why.** A rule reports a position and a short detail. The reason, the fix and the principles come only from the catalogue, joined by the orchestrator, so wording can change without touching logic.
- **`rules.json` is the single source of rule words.** Each entry has `id`, `family`, `stage`, `principles`, `text`, `why`, `fix` and the flavour's scoping fields (profile, tier or target). The standard's rule tables are generated from it (`make py-docs`), and a test fails if they are edited by hand.
- **`standard.py` holds the lists and numbers that rule texts quote** (sensitive words, limits, orders). A test fails if a list and its rule text disagree.
- **Stages** (1 input, 2 format, 3 structure, 4 constructs) decide report order only, never whether a rule runs. Findings sort by stage, line, column, rule and detail.
- **Every rule runs on every file.** The caller cannot select, skip or add rules.

### Level 6. The contract: verdict, exit codes, determinism, safety

These are identical across flavours and are what lets one plugin, CI job or agent loop drive any flavour.

- **Commands:** `check --root DIR [--format text|json] FILE...`, `rules`, `explain RULE-ID`, `version`.
- **Exit codes:** 0 conforms, 1 does not conform, 2 usage or input error (no report), 3 the checker did not run (no verdict).
- **Finding fields:** `rule`, `principles`, `location` (line, column), `detail`, `reason`, `fix`, `result`.
- **Header fields:** `checker`, `checkerVersion`, `constitutionVersion`, `standard`, `standardVersion`, `rulesInStandard`, `rulesChecked`, `inputs`, plus any pin the flavour needs (Compose adds the schema commit and checksum).
- **Wording:** "conforms to the X standard, version N", never "this file is good".
- **No value is ever printed back.** A finding names a variable, key or construct, never the text of its value. `tests/test_no_secret_in_output.py` plants a marker and requires that it appears in no output.
- **Determinism** (PRD section 10): no environment, locale, hostname, time zone, current directory or network; files sorted by path in byte order; paths relative to `--root` with `/` separators; no floats in the verdict; the only clock is the five-second per-file limit in `deadline.py`, which gives exit 3 and no verdict.
- **Hostile input:** the input is never executed, imported, sourced or evaluated; referenced files are never opened; nesting is limited (64 in the hand-written parsers; Python has its own token limits, Python decision 005); a rule that raises is never read as a pass.

### Level 7. Delivery

- **One file, one checksum.** `make py-build` (`<flavour>/tools/build_zipapp.py`) writes `dist/<pkg>check.pyz` and its SHA-256. Entries are sorted, dated 1 January 1980 and uncompressed, so the same source gives the same bytes (AC15, AC17, Bash decision 013).
- **The Claude plugin** (`<flavour>/plugin/`, built by `make plugin-build`): two skills (`<name>-standard` teaches the standard, `<name>-check` runs the checker and guides fixes), an optional `PostToolUse` hook switched on by an environment variable, and a wrapper `bin/check.py` that verifies the bundled checker against its checksum and a digest written at build time, then passes the output on unchanged. The plugin adds no rules (AC16).
- **Release:** `make ship-release VERSION=X.Y.Z` chains bump, pull request, merge, tag, the release workflow (which rebuilds on a clean runner and compares the checksum) and plugin install. A release is made only when Jon asks (`docs/releasing.md`).

### What is the same in every flavour, and what varies

The invariant rows are the contract. Every varying row is a decision the new flavour must make, with the precedent to follow.

| Aspect | Same everywhere | Bash | Compose | Dockerfile | Python | Default for a new flavour |
| --- | --- | --- | --- | --- | --- | --- |
| Language of the checker | Python, standard library only | 3.9+ | 3.9+ | 3.9+ | 3.12+ | The lowest interpreter that can parse the target language. A decision for Jon if above 3.9. |
| Parser | The checker's own, inside the package | own (`outline/`) | own YAML parser (`yaml/`) | own (`parser/`) | wraps `ast` and `tokenize` (`syntax/`) | Own parser, unless the standard library parses the language. No third-party parser. |
| Independent oracle for the parser or rules | Something outside the checker cross-checks it | `shfmt` | the official JSON Schema validator (`make py-reference`) | `docker buildx build --check` (one-off) | the same facts on three interpreters (`test_syntax_digest.py`) | Find one: a mature formatter, compiler or linter, run outside the suite or pinned in CI. |
| Kind of file | The checker never guesses (F7, constraint 9) | `script-kind` header line, plus a tier inferred from the code | `# compose-kind:` on line 1 | target inferred from the base image (F7 not applicable) | `# python-kind:` on line 1 or 2 | A declaration comment on the first line, as Compose and Python do. |
| Configuration | Can never name or switch off a rule (AC8) | eleven numeric thresholds | none (decision 004) | none (decision 004) | none | **None.** `CLAUDE.md`: no knobs. |
| A rule that raises | Never a pass | other rules still run; `incomplete`, exit 3 (Bash decision 028) | exit 3, no report | exit 3, no report | exit 3, no report | Follow the newer three unless Jon wants decision 028's behaviour. |
| Unparseable file | Fails under its own rule (F4) | parse rule fails; byte and header rules still run | STRUCT-001; byte rules still run | STRUCT-001; byte rules still run | STRUCT-001 **only** (Jon, 2 December 2026) | PRD section 11 says rules on raw text still run; Python is a recorded exception. A decision for Jon. |
| Optional trail (F11, AC22) | Off by default | built (decision 017) | not built | not built | not built | Not in version 1. |
| Checker meets its own standard (AC14) | Recorded | not applicable | not applicable | not applicable | applies (`test_own_standard.py`) | Applies only if the target language is Python. |
| Rule prefix, tag | Prefix per flavour, tag per flavour | `BSH-`, `vX.Y.Z` | `CMP-`, `compose-vX.Y.Z` | `DKF-`, `dockerfile-vX.Y.Z` | `PYT-`, `python-vX.Y.Z` | Three letters and `<name>-vX.Y.Z`. |
| Sample corpus beyond golden samples | Comfort corpus must pass (AC13) | comfort scripts, 24 reformatted copies, snapshots | comfort files only | 132-file corpus with `expected.json` | 269-file corpus in five sets | A corpus in the Python shape (section C5). |
| Definition of done document | Sign-off by Jon | yes | yes | yes | **no** (status lives in the delivery plan) | Write one, in the Compose shape (section C9). |

---

## Part B. Cookbook: building a new flavour

The order below is the Python delivery plan generalised. Python's plan (`python/docs/design/python-checker-delivery-plan.md`) is the template to copy: every task is small enough for one agent run and leaves the tree ready to commit.

```mermaid
flowchart TD
    G[Phase G Governance and approval] --> S[Phase S Write the standard]
    S --> D[Phase D Design documents]
    D --> P0[Phase 0 Tooling and scaffold]
    P0 --> P1[Phase 1 Parser]
    P0 --> P2[Phase 2 Shared facts]
    P0 --> PK[Phase K Corpus]
    P1 --> P3[Phase 3 Core]
    P2 --> P3
    P3 --> R[Rule phases, one family group each]
    PK --> R
    R --> PA[Acceptance]
    PA --> PB[Build, CI, release tooling]
    PB --> PP[Plugin, validation, release]
```

### Phase G. Governance: before any work

1. **Jon asks for the flavour.** Nothing starts otherwise (`CLAUDE.md`, "Further flavours").
2. **Draft a repository decision** in the shape of `docs/decisions/006-python-flavour.md`: the standard is approved, the interpreter floor, how a file declares its kind, whether AC14 applies, and the names (folder, package, prefix, tag, plugin).
3. **Find every PRD conflict and raise it.** Python needed PRD v1.7 (section 8 interpreter, section 14 specifics, AC23, AC24). Dockerfile needed v1.6 (embedded shell). Never deviate quietly.

### Phase S. Write the standard

Python's standard was written in six steps. The first five are documents in `python/docs/design/`; the approved standard is `python/docs/python-standard.md`. Copy the sequence.

| Step | Python's document | What it does |
| --- | --- | --- |
| 1. Initial thoughts | `python-standard-initial-thoughts.md` | Why the language fits (can it be parsed with no execution?), where rules come from (style guides, linters), candidate families, risks (version drift, comments, scope), decisions for Jon. |
| 2. Rule families | `python-standard-rule-families.md` | Draft rules by family, under ground rules every rule must meet. |
| 3. Comparison | `python-standard-comparison.md` | Each draft rule against the established linters and style guides: where stricter, where missing. |
| 4. Decisions | `python-standard-decisions.md` | The open choices, each with a recommendation, for Jon. |
| 5. Proxy test | `python-standard-proxy-test.md` | A throwaway rough version of the riskiest rules, run over real code, read by hand. A rule that flags acceptable code is narrowed or dropped. |
| 6. Approval | `python-standard.md` | Jon approves version 1. |

Each rule must pass the constitution's five-part test: it cites a principle; it says why; it says how to fix, in a form that itself complies; it can be decided from the syntax tree with no execution or guessing; and a legitimate everyday file can comply without contortion. A rule that needs another file is a cross-file check, which is a non-goal (PRD section 6).

### Phase D. Design documents

Write, in this order, and get Jon's approval: the solution design (copy the section list of the Python design: goal, decisions taken, scope, modular design 4.1 to 4.11, reading a file, verdict, exit codes, determinism, hostile input, build and delivery, status), the test strategy, the corpus plan and the delivery plan. Write the flavour decisions as you go, one per file.

### Naming conventions

| Thing | Pattern | Python example |
| --- | --- | --- |
| Folder | `<name>/` | `python/` |
| Package | `<name>check` | `pythoncheck` |
| Rule ID | `<PREFIX>-<FAMILY>-<NNN>` | `PYT-DOC-001` |
| Rule class | `Family` plus number | `Doc001` |
| Golden folder | `testdata/golden/<PREFIX>-<FAMILY>-<NNN>/` | `testdata/golden/PYT-DOC-001/` |
| Single file | `dist/<name>check.pyz` | `dist/pythoncheck.pyz` |
| Tag | `<name>-vX.Y.Z` | `python-v1.1.0` |
| Plugin and skills | `<name>-standard`; skills `<name>-standard`, `<name>-check` | `python-standard` |
| Workflows | `<name>-test.yml`, `<name>-release.yml` | `python-test.yml` |
| Kind declaration | `# <name>-kind: <kind>` | `# python-kind: library` |
| Hook switch | `<NAME>CHECK_HOOK=1` | `PYTHONCHECK_HOOK=1` |

### Phase 0. Tooling and scaffold

Copy from `docker-compose/` (smallest) or `python/` (newest), renaming throughout.

| Task | Deliverable | Done when |
| --- | --- | --- |
| T0-1 | Package skeleton: `__init__.py`, `version.py` (0.1.0), `tests/__init__.py`, one test | `python3 -B -m unittest discover` passes. |
| T0-2 | `Makefile` with `py-test`, `py-test-log`, `py-coverage`, `py-branch` (the vendored `covtrace`) | The targets run. |
| T0-3 | `tests/test_architecture.py`: the table of allowed imports, no import of another flavour, banned modules and calls (`subprocess`, `socket`, `os.system`, `eval`, `exec`, `compile`, `float`, `time` outside `deadline`, file reads outside `sources` and `catalogue`) | Any other import fails. |
| T0-4 | `<flavour>/tools/make_clauses.py` and `<flavour>/tools/clauses/` | Writes `clauses.txt` per rule in the shared format and stops on a missing sample. |
| T0-5 | An own-standard guard: the new package, tools and tests pass the Python checker with an empty baseline, and complexity is at most 8 | A new finding fails a test. This closes the `CLAUDE.md` gap "No guard against new findings" for the new folder. It needs Python 3.12 available in CI if the checker itself runs on 3.9: a decision for Jon. |
| T0-6 | `.github/workflows/<name>-test.yml` (copy the Python one; read-only token; actions pinned by SHA) | Green on a pull request. |
| T0-7 | `CHANGELOG.md`, and the flavour added to `tools/changelog_check.py` and `changelog-check.yml` | A golden change with no entry fails. |

#### Touchpoints outside the flavour folder

These files name each flavour, so a new flavour must be added to them. The list came from searching the repository for the Dockerfile flavour's identifiers on 11 December 2026. Search again for the newest flavour's names before you start, in case it has grown.

| File | What to add |
| --- | --- |
| `tools/changelog_check.py` (`FLAVOURS`) and `tools/test_changelog_check.py` | The folder, so golden changes need a changelog entry (AC18) |
| `.github/workflows/changelog-check.yml` (`paths`) | `<name>/testdata/golden/**` |
| `tools/t.py` and its usage line | The flavour name and folder |
| `tools/ship_release.py` (`FLAVOURS`) and `tools/test_tools.py` | Folder, tag prefix, release workflow, title name |
| `tools/test_drift.py` | The new copy of the release tools, and any recorded difference with its reason |
| `tools/complexity.py` (`FOLDERS`) and `tools/test_complexity.py` | The package and tools folders, or a skip and an own ratchet if they need a newer Python (as Python did, change C3) |
| `tools/refactor_check.py`, `tools/refactor_loop.py` | The flavour's sample files (Bash, Compose and Dockerfile only today; Python is not listed) |
| `.github/workflows/tools-test.yml` (`paths`) | The package and `tools/` folders |
| `.gitignore` | `!<name>/plugin/bin/` (the root ignores `bin/`), `<name>/logs/` |
| `.github/ISSUE_TEMPLATE/rule-concern.yml` | The flavour as an option |
| `.gitleaksignore` | Only if the corpus plants fake tokens |
| `README.md`, `CLAUDE.md`, `SECURITY.md`, `docs/releasing.md` | The flavour's row, commands, supported release and checksum file name |
| `docs/prd-deterministic-standards-checker.md` | Only through an approved amendment |
| GitHub repository rule "Release tags are fixed" | The new tag pattern. A setting Jon changes on GitHub; not in the repository. |

### Phase 1. The parser (parallel with phases 2 and K)

- One entry point (`parser.py` or `parse.py`) that takes bytes and returns a tree or one named error with a line and column. Nothing else.
- One module per construct; a cursor or state module owns positions and the nesting limit; an errors module; a tree module of plain data classes.
- Decide the column unit early (Bash and Compose count bytes; Python reports character columns) and write it into the design.
- Test it with: hand-written awkward inputs, every error branch, inputs at the nesting limit and one beyond, seeded random bytes and mutated real files (Compose's `test_parser_fuzz.py`: only a tree or a parse error may come out), and the independent oracle.
- **If the standard library parses the language and its output varies by interpreter version** (Python's case), pin a baseline, detect newer syntax yourself before parsing, set your own limits below every interpreter's, and report a syntax error at a fixed position (Python decision 005).

### Phase 2. Shared facts (parallel with phases 1 and K)

- `standard.py` first: every list and number a rule text quotes, with a test against the rule texts.
- Then one module per question that two or more families ask. A fact reports what is there and judges nothing. Each gets a table-driven unit test.
- Anything that would need a regular expression over the file text belongs in a fact module that the architecture test names. Python allows `re` only in `regex.py`.

### Phase 3. Core

| Task | Deliverable |
| --- | --- |
| C-1 | `sources.py`: read files relative to the root, sorted in byte order, a repeated path read once; missing, unreadable and outside-root files give exit 2. Parse each file under the deadline. |
| C-2 | `catalogue.py` and `data/rules.json` (header, principles, no rules yet), and a tool that imports one family's words from the approved standard (`python/tools/import_family.py`). |
| C-3 | `rules/base.py`: `Rule`, `TreeRule`, the flavour's walking bases, `Outcome`, `Finding`, with every guard (parse, profile or kind). |
| C-4 | `deadline.py` (five seconds, with a clock tests control) and `exits.py`. |
| C-5 | `verdict.py`: header, findings, text and JSON, the "conforms to" wording, no value printed back. |
| C-6 | `rules/registry.py`, `tests/test_registry.py`. |
| C-7 | `orchestrator.py`: every rule on every file, join to the catalogue, sort; refuse an answer that is not an `Outcome` or that has findings but says not applicable; a raising rule is exit 3. |
| C-8 | `cli.py`, `__main__.py`: `check`, `rules`, `explain`, `version`. No option names a rule or a limit. |
| C-9 | `tests/test_golden.py`, `tests/test_clauses.py`, `tests/test_no_secret_in_output.py`. |

### Phase K. Corpus (parallel with phases 1 to 3)

Write the comfort files (the standard's own examples, word for word) and the corpus sets of section C5 by reading the standard. They need no checker, and they become the oracle as rules arrive. `CLAUDE.md` says: do not generate sets of whole files for testing; add whole files only when Jon agrees. Agree the corpus plan with him first.

### Rule phases: the rule task template

Group the families into phases of 10 to 40 rules, structure and layout first. Every rule task delivers these eight things (Python delivery plan, section 3):

1. The rule classes in `rules/<family>.py` (or `<family>_<topic>.py`; keep each module under 500 lines), one hook each, no override of `check`.
2. The rows in `data/rules.json`, imported from the approved standard so the text is the approved text.
3. The clause list in `tools/clauses/`: one clause per separately checkable statement of the rule text.
4. A golden passing sample and a golden failing sample for every clause, with `.expected` files.
5. A failing corpus file for the rule, and the near-misses that guard it, with their records.
6. A test class for the family: edge cases, boundaries (at a threshold and one beyond), look-alikes, and applicability (no tree, another kind, nothing to check).
7. The registry entry, with `test_registry.py`, `test_architecture.py` and the corpus test green.
8. `make py-docs` leaves the standard unchanged.

**Write the clause list and the samples before the class.** Where the rule text leaves a case open, write down the reading you chose and report it for Jon to confirm. A reading is not a change of text. Python's delivery plan, section 9, records more than thirty such readings and how Jon settled each.

### Acceptance, build, release and plugin

Follow Python phases 12 to 14:

- **Acceptance:** comfort and corpus tests; determinism, safety, encoding and limits tests; own standard with an empty baseline; 100 per cent line and branch coverage.
- **Build and release:** the single file and `test_build.py`; the full CI workflow (matrix, compare job, clean job); README, CHANGELOG, `docs/releasing.md`; the new copy of the release tools, added to `tools/test_drift.py`; the release workflow; `make py-release`.
- **Plugin and validation:** the plugin and its tests, the byte-for-byte comparison of the plugin route with a plain command line (AC16), validation on real public files when Jon names them, and the first release with `make ship-release VERSION=1.0.0 FLAGS="--first"` when Jon asks.

### How an agent takes one task

1. Read `CLAUDE.md`, the delivery plan's rules for every task, the task's row and the documents it names.
2. Do what the row says and nothing else. Change nothing in another flavour's folder.
3. Write tests first where a clause exists.
4. Run `make py-test` (and `make py-docs` for a rule task). A task never leaves a test failing or skipped.
5. Report the task ID, files changed, tests added, and any difference from the plan or reading of a rule text.

### Stop and raise

Stop and ask Jon, rather than choose, when:

- a design or implementation choice conflicts with the PRD;
- a rule cannot be made a bright line, or its text and its behaviour would differ (a change to rule text or behaviour needs his approval and a changelog entry, Bash decision 010);
- the checker's own code cannot meet a rule (the answer is a rule change, never a suppression);
- two interpreters or platforms give different output;
- a task needs a file outside its scope, or a whole-file corpus;
- something would add configuration, a rule switch, a waiver or a dependency.

### Lessons from the four builds

- **Interpreter drift is the hardest determinism risk** when the standard library parses the language. Python found four drifts (limits, syntax-error positions, tokens of newer forms, the `\z` regex escape) and closed each in decision 005. Run the matrix from phase 0.
- **The shared repository tools run on Python 3.9** and cannot parse newer syntax. Python had to be skipped by them and given its own complexity ratchet (change C3).
- **Keep the repository on a local disk.** In a cloud-synced folder the suite ran about ten times slower, and a stale sync once broke it.
- **Long files split by topic.** One family per module until about 500 lines, then `<family>_<topic>.py`.
- **A test that needs an external tool** skips on a developer's machine without it but **fails in CI** (Bash `tests/helpers.py`, `need`). Add the tool to the workflow and the README together.
- **Interfaces before implementations.** Add a new base class or fact module together with its first user and its test.
- **The corpus catches what golden samples cannot:** a rule that fires on a good whole file is wrong until shown otherwise.

---

## Part C. Test approach and definition of done

### C1. The argument in six steps

Every flavour's test strategy rests on the same argument (Bash test strategy, section 2):

1. The PRD says a file conforms **only if no rule has a violation** (section 11).
2. So the rule results fully decide the verdict on a file.
3. Each rule's text is split into **clauses**: single, separately checkable statements.
4. Each clause has a **passing sample** (the rule reports nothing) and a **failing sample** (the rule reports exactly the recorded lines and columns).
5. The rules are independent and all run on every file. If every clause of every rule is proved, the whole-file verdict is correct by construction.
6. Whole-file tests then check the argument itself: reference files pass, and a full run agrees with each rule run alone.

The weakest link is step 3, because a person decides what the clauses are. Jon reviews the clause lists.

### C2. Golden tests: the specification

```text
testdata/golden/PYT-DOC-001/
  clauses.txt                 # clause ID, text, passing sample, failing sample (tab-separated)
  pass/documented.py
  pass/documented.expected    # empty: the rule reports nothing
  fail/a_function.py
  fail/a_function.expected    # one line:column per finding of this rule
```

```mermaid
flowchart LR
    Text["rule text in rules.json"] --> Clauses["tools/clauses/"]
    Clauses -->|"make py-clauses"| Man["clauses.txt"]
    Samples["pass/ and fail/ with .expected"] --> Man
    Man --> TC["test_clauses: both samples for every clause; no orphan sample"]
    Samples --> TG["test_golden: the rule alone gives the recorded positions"]
    TG --> Whole["the same result in a whole run"]
```

The suite enforces the proof: every rule has a class and a catalogue entry, every rule has at least one passing and one failing sample (AC6), every clause has both samples, no sample belongs to no clause, every finding from every failing sample is complete (rule, principles, location, reason, fix), and a full run neither adds nor drops a finding. A change to any golden result needs a `CHANGELOG.md` entry, checked on every pull request (AC18).

### C3. The test pyramid

```mermaid
flowchart BT
    U["Unit: one module at a time, every error branch"] --> G["Rule (golden): one rule, every clause"]
    G --> I["Integration: rules with orchestrator, verdict, registry, catalogue"]
    I --> S["System: CLI, encodings, limits, determinism, safety, comfort, corpus"]
    S --> D["Delivery: built file, release tools, plugin"]
    D --> R["Release acceptance: clean runner, reference run, owner's review"]
```

Beside the pyramid: architecture tests, the own-standard test and the coverage gate. All tests use `unittest` from the standard library.

### C4. The standard set of test files

Every flavour has these. A new flavour should start with this list.

| File | What it proves | Criteria |
| --- | --- | --- |
| `test_architecture.py` | The import table, banned modules and calls, only `deadline` reads a clock, only `sources` and `catalogue` read files | AC3, F2, F9 |
| `test_parser*.py`, a fuzz test | The parser on every construct and error; random input gives a tree or a named error | F2, F4 |
| `test_<fact>.py` | Each shared fact, table-driven | |
| `test_sources.py` | Root, relative paths, `..`, links, sorting, exit 2 | AC4 |
| `test_rules_*.py` or `tests/rules/` | Each family's edge cases and applicability | |
| `test_golden.py`, `test_clauses.py`, `test_make_clauses.py` | The clause proof | AC6, AC7 |
| `test_registry.py`, `test_catalogue.py`, `test_standard.py`, `test_standard_docs.py` | One class per entry and one entry per class; each rule cites a principle and has a reason and fix; lists match texts; tables match the data | AC5, F10 |
| `test_orchestrator.py` | Every rule runs; a raising rule is exit 3; ordering; not-applicable handling | |
| `test_verdict.py`, `test_cli.py` | Fields in text and JSON, header, wording, every exit code, `rules`, `explain`, `version` | AC9 to AC11 |
| `test_determinism.py` | Repeat runs, shuffled order, a file named twice, other working folder, locale, environment, `HOME`, hash seed, separate process | AC1, AC2 |
| `test_safety.py` | Inputs that would write a file or reach the network if run are inert; referenced files are not opened; suppression comments are not honoured (`TheNoWaivers`); no side effects | AC3, AC8, AC12 |
| `test_no_secret_in_output.py` | A planted marker appears in no output, including errors | |
| `test_encoding.py` | Byte-order mark, CRLF, invalid UTF-8, null byte, no final newline, empty file | AC4 |
| `test_limits.py` | Nesting at and beyond the limit; the five-second limit with a test-controlled clock | PRD section 10 |
| `test_comfort.py` | Every reference file passes every rule | AC13 |
| `test_corpus.py` | The corpus gives its recorded verdict | AC13, AC21 |
| `test_build.py` | The single file builds twice to the same bytes and runs from another folder with `python3 -I` | AC15, AC17 |
| `test_plugin*.py` | The plugin's wrapper, digest, hook, skills; every example the skills teach conforms | AC16 |
| `test_release_*.py` | The release tools, against fakes | |
| `test_branches_*.py` | Arcs the other tests do not take, each named | coverage |
| `test_own_standard.py` | The Python files of the flavour pass the Python standard (see T0-5) | AC14 where it applies |

### C5. Whole files: comfort, corpus and oracles

Golden samples are fragments. Whole-file evidence is separate:

- **Comfort corpus** (`testdata/comfort/`): the standard's own examples, word for word. Each must pass every rule. A rule that fails one is wrong until shown otherwise. A change to a comfort file is a change to the standard.
- **Sample corpus** (Python's shape, `python/corpus/`, generated record `expected.json` and `manifest.md`):

| Set | Must |
| --- | --- |
| good | pass every rule |
| near-miss | pass every rule; each names the rule it stops firing too often |
| failures | one per rule, which it breaks (others it also breaks are listed) |
| poor, legacy | fail |

- **An independent oracle** checks the parser or the rules against a mature tool (see Part A's table).
- **Reformatted copies and snapshots** (Bash): damaging a compliant file's layout must be caught, and reviewed full verdicts of awkward files are recorded so any change of behaviour shows.
- **Validation on real public files**, with the source, commit and licence recorded, is the last step and waits for Jon. It is still open for Dockerfile and Python.

### C6. Coverage

`make py-branch` runs the suite once under the vendored `covtrace` and requires **100 per cent of lines and of branch arcs** of the package. Coverage shows that a path was walked, not that the result is right; the golden and unit tests judge the result. It counts the arcs of each `if`, `for`, `while` and `try`, not the parts of a boolean expression. It runs in the release gate and the release workflow, not on every pull request.

### C7. Continuous integration

- **Test workflow** (`<name>-test.yml`), on pull requests and pushes that touch the folder: `make py-test`, `make py-run`, `make py-docs` followed by `git diff --exit-code`, the build twice with the checksum compared.
- **Compare job** (Python): the corpus verdict from every operating system and interpreter cell must be the same bytes (AC1).
- **Clean job**: a fresh runner with no Python setup checks the checksum and runs the built file with `python3 -I` on the comfort files (AC15).
- **Release workflow** (`<name>-release.yml`), on a tag: rebuild, compare the checksum, run coverage.

### C8. The release gate

`make py-release` runs every level in order and stops at the first failure. Python's chain:

```mermaid
flowchart LR
    A["py-test"] --> B["py-branch"] --> B2["py-fixer-branch"] --> C["py-complexity"] --> D["py-run"] --> E["py-build"] --> F["release-check"] --> G["plugin-build"] --> H["standard tables unchanged"] --> I["corpus record unchanged"]
```

Compose adds `py-reference` (the oracle run). A new flavour includes every gate it has.

### C9. Definition of done

"Done" is judged at four sizes.

| Unit | Done when |
| --- | --- |
| A task | `make py-test` is green with nothing skipped; the report lists the task ID and any difference from the plan. |
| A rule | The eight deliverables of the rule task template. |
| A phase | Its tasks are done; for a rule phase the corpus test passes for the rules built so far. Jon's standing preference is one commit per phase, unless he asks otherwise. |
| The flavour (a release) | The definition-of-done document below shows every line Met or Not applicable, and Jon has accepted each open item in writing. |

**The definition-of-done document** (`<flavour>/docs/definition-of-done.md`) has six sections, as in Compose, Dockerfile and Bash:

1. **Objective:** it checks scope and quality against the PRD and the test strategy. A line is Met only when the evidence exists and passes.
2. **Scope delivered:** expected, delivered, evidence (tests or commands).
3. **Quality gates:** full suite, 100 per cent lines and branches, comfort corpus with no findings, oracle agreement, complexity at most 8, rule tables current, reproducible build, release gate. Each with its result, date and command.
4. **Requirements:** F1 to F11 and every acceptance criterion, each Met, N/A (with the reason) or Open, with its evidence. Then the PRD section 17 integrity checks: zero determinism violations, zero network or out-of-scope file access, zero findings without rule, principle or reason, 100 per cent comfort pass rate, zero golden changes without a changelog entry.
5. **Open items and accepted gaps:** each with what would close it.
6. **Sign-off:** the release verified against, the result, and Jon's signature and date.

**Which acceptance criteria apply**, from the three definition-of-done documents and the Python test strategy:

| Criterion | Bash | Compose | Dockerfile | Python | New flavour |
| --- | --- | --- | --- | --- | --- |
| AC1 to AC13, AC17, AC18 | Met | Met | Met | Met | Applies |
| AC15 clean machine | Met, by hand | Met | Met | Met | Applies; prove it with the CI `clean` job |
| AC14 own standard | N/A | N/A | N/A | Met | Applies only to a Python-language standard |
| AC16 plugin | Met, by hand | Met, by hand | Met, by hand | Met | Applies; includes the byte-for-byte comparison |
| AC19 to AC21 | | | Met; AC20 N/A | | Dockerfile only |
| AC22 trail | Met | N/A | N/A | N/A | N/A unless the trail is built |
| AC23, AC24 | | | | Met | Python only; a new flavour may need its own, through a PRD amendment |
| F7 declared kind | Met | Met | N/A | Met | Applies |
| F11 trail | Met | N/A | N/A | N/A | N/A unless built |

`CLAUDE.md` says AC5 and AC16 do not apply to Compose and Dockerfile. Their definition-of-done documents mark both Met, so that line of `CLAUDE.md` is out of date. Follow the definition-of-done documents.

### C10. Gaps to state honestly

Each test strategy ends with known gaps, so the claim "validated" is no larger than the evidence. Expect to list at least: clause lists written by the test author; an authored corpus; platforms not run (Windows is out of scope); branch coverage as an approximation; fix wording not machine-checked; the oracle's limits; and validation on real files still to do.

---

## References

- Constitution: `docs/deterministic-standards-constitution.md`
- Requirements: `docs/prd-deterministic-standards-checker.md`
- Repository decisions: `docs/decisions/` (001 CI supply chain, 002 release command and drift test, 003 complexity ratchet, 004 coverage tool, 005 version 1.0.0, 006 Python flavour, 008 black for the fixers)
- Designs: `bash/docs/design/bash-checker-solution-design.md`, `docker-compose/docs/design/compose-checker-solution-design.md`, `docker/docs/design/dockerfile-checker-solution-design.md`, `python/docs/design/python-checker-solution-design.md`
- Test strategies: `bash/docs/design/bash-checker-test-strategy.md`, `docker-compose/docs/design/compose-checker-test-strategy.md`, `docker/docs/design/dockerfile-checker-test-strategy.md`, `python/docs/design/python-checker-test-strategy.md`
- Delivery plans: `docker-compose/docs/design/compose-checker-delivery-plan.md`, `docker/docs/design/dockerfile-checker-delivery-plan.md`, `python/docs/design/python-checker-delivery-plan.md`
- Definitions of done: `bash/docs/definition-of-done.md`, `docker-compose/docs/definition-of-done.md`, `docker/docs/definition-of-done.md`
- Adding a rule (Bash): `bash/README.md`, "Adding a rule"
- Releasing: `docs/releasing.md`
