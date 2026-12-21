# Docker Compose checker: delivery plan

<!-- toc -->

- [1. Rules for every commit](#1-rules-for-every-commit)
- [2. Dependency overview](#2-dependency-overview)
- [3. Tasks](#3-tasks)
  - [Phase 0. Tooling](#phase-0-tooling)
  - [Phase 0b. Shared structure (solution design, section 4)](#phase-0b-shared-structure-solution-design-section-4)
  - [Phase 1. Tree and parser (track A)](#phase-1-tree-and-parser-track-a)
  - [Phase 2. Source, verdict, orchestrator, CLI](#phase-2-source-verdict-orchestrator-cli)
  - [Phase 3. Schema validator (track B)](#phase-3-schema-validator-track-b)
  - [Phase 4. Structure and layout](#phase-4-structure-and-layout)
  - [Phase 5. Names (track C)](#phase-5-names-track-c)
  - [Phase 6. Services](#phase-6-services)
  - [Phase 7. Networks, volumes, secrets, configs](#phase-7-networks-volumes-secrets-configs)
  - [Phase 8. Naming and environment](#phase-8-naming-and-environment)
  - [Phase 9. Acceptance](#phase-9-acceptance)
  - [Phase 10. Build, CI and release](#phase-10-build-ci-and-release)
- [4. Milestones](#4-milestones)
- [5. Open items](#5-open-items)
- [6. Status (16 November 2026)](#6-status-16-november-2026)
- [7. References](#7-references)

<!-- tocstop -->

Version 1.0, 16 November 2026 (all phases built; see section 7). Earlier, version 0.3, 15 November 2026 (fixes: no circular dependency, F-1 dependencies, schema header field, limit and encoding tests) added the shared-structure tasks F-1 to F-8 and the SOLID (Single responsibility, open-closed, Liskov substitution, interface segregation and dependency inversion) interfaces of the solution design, section 4. Owner and approver: Jon Belinfante. This is the build plan asked for after the design decisions were agreed (decisions 001 to 009). It lists the work as small commits with their dependencies. It does not repeat the design; see [compose-checker-solution-design.md](compose-checker-solution-design.md), [compose-checker-test-strategy.md](compose-checker-test-strategy.md) and [../compose-standard.md](../compose-standard.md).

## 1. Rules for every commit

- **One phase per commit and push** (Jon, 15 November 2026). Finish every task in a phase, keep `make py-test` green, then commit and push once. The commit message lists the task identifiers (IDs) and any change from this plan.
- **Green at every commit.** The `make py-test` target passes after each commit. No commit leaves a test skipped or failing.
- **A rule commit contains** its class, its golden pass and fail samples for every clause in `tools/clauses/`, and its test class. It does not touch other rules.
- **Rule text changes** go to `rules.json` and `make py-docs` in the same commit. That commit also updates the standard's version history. Decision 010 of Bash applies, and Compose records these changes in the standard until the first release.
- **No commit without Jon's go-ahead.** Work happens on `feature/docker-compose`. Nothing is pushed or merged without a request.
- **Rules import only the base and shared facts** (solution design, 4.4). A rule commit adds its registry entry; a test fails if a rule imports another rule or a module above its layer.
- **Interfaces before implementations.** A commit that adds a new kind of thing (a rule hook, a schema keyword, a parser construct) adds its interface and its test in the same commit as its first user.
- **Bash is not touched.** Any commit that changes `bash/` is out of scope (decision 001).

## 2. Dependency overview

```text
Phase 0 tooling ──────────────┐
Phase 1 parser  ──┬───────────┤
                  │           ▼
Phase 2 sources, verdict, ──► orchestrator, CLI ──► every rule (phases 4 to 8)
        deadline              ▲                         │
                              │                         ▼
Phase 3 schema validator ─────┘ (feeds STRUCT-002)   Phase 9 acceptance
                                                        │
Phase 10 build, CI, release  ◄───────────────────────────┘
```

Three tracks can run in parallel once Phase 0 and the tree (P1-1) exist:

| Track | Work | Needs |
| --- | --- | --- |
| A. Parser | P1-2 to P1-6 | P1-1 |
| B. Schema | P3-1 to P3-5 | P1-1 |
| C. Names | P5-1 to P5-5 | P1-1 |

Everything that produces a verdict waits for the orchestrator (P2-8): the rules, the golden tests and the command-line interface (CLI).

Phase 0b runs alongside Phases 1 to 3; the rule phases wait for F-7 and the shared facts they use.

**Critical path:** P1-1 → P1-2 → P1-3 → P1-4 → P1-5 → P2-1 → P2-2 → P2-4 → P2-8 → P2-9 → P3-6 (STRUCT-002 is the first rule that needs the schema) → rule phases → P9 → P10.

## 3. Tasks

### Phase 0. Tooling

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P0-1 | Makefile targets: `py-test`, `py-test-log`, `py-run`, `py-docs`; `py-build` placeholder | none | The `make py-test` target runs `unittest discover` and passes. |
| P0-2 | Golden runner `tests/test_golden.py`: for each rule in the catalogue, runs every `pass/` and `fail/` sample and checks the verdict. | P2-8 | Fails if a rule has no sample, or a sample gives the wrong result. |
| P0-3 | `tools/make_clauses.py`: writes `testdata/golden/CMP-<ID>/clauses.txt` from `tools/clauses/*.py`; stops if a named sample is missing. | none | Output matches the Bash format; a test checks it. |
| P0-4 | `tests/test_architecture.py`: an explicit table of allowed imports per module, as in Bash (solution design 4.4). No module imports `bashcheck`. The clock, network, process and environment modules are banned outside `deadline.py`. `float` and `eval` are banned. | P0-1 | Test fails on a deliberately bad import, then passes. |
| P0-5 | `tests/test_registry.py`: every rule in the registry is a subclass of one hook base (`Rule`, `TreeRule`, `ServiceRule`). Each rule overrides one hook and never overrides `check`. Every catalogue rule is registered. | P2-3 | Test fails for a rule that overrides `check`. |

### Phase 0b. Shared structure (solution design, section 4)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| F-1 | `standard.py`: the house lists (reserved prefix, sensitive words, user-name words, placeholder words, layout orders, port range) and a test that each list appears in its rule text in `rules.json` | P0-1 | Drift test fails if a list and its text differ. |
| F-2 | `interpolation.py`: parses `${NAME}`, `${NAME:-x}`, `${NAME:?x}`, `${NAME:+x}`, bare `$NAME`, `$$`; returns a structure with kind, name, operator and word. | none | Unit tests for every form in ENV-001 and an unknown operator |
| F-3 | `names.py` (moved from P5-1): `dns_label_problem` and the name helper | none | Unit tests at each boundary |
| F-4 | `values.py`: the env file's values as a read-only mapping (from P2-2). No other module reads them. | P2-2 | Unit tests. A missing key is reported as missing, not as empty. |
| F-5 | `services.py`: iterates `services:` and gives each service's name, node, `depends_on`, `healthcheck`, `container_name` and `deploy.replicas`. | P1-1 | Unit tests with a file that has no services, and one with several |
| F-6 | `definitions.py`: top-level networks, volumes, secrets and configs (defined or external); the names each service refers to | P1-1, F-5 | Unit tests for short and long forms |
| F-7 | `rules/base.py`: `Rule`, `TreeRule` (with `complete_only`) and `ServiceRule`, with `Outcome` and `Finding`. It also holds the template methods that own `check`. | P2-3 | Tests show that each hook is called with the right arguments. A non-applicable file gives no finding. |
| F-8 | `schema/keywords/base.py`: `Keyword` interface and `Problem`. `schema/registry.py` maps each name to its keyword and refuses an unknown name. | P0-1 | Tests show that the registry refuses an unknown keyword. Every keyword returns `Problem` objects. |

### Phase 1. Tree and parser (track A)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P1-1 | `yaml/tree.py`: `Mapping`, `Sequence`, `Scalar` with line, column, ordered keys and key lookup | none | Unit tests for each node type and positions |
| P1-2 | `yaml/block.py` (block mappings and sequences), `yaml/scalars.py` (plain scalars), `yaml/cursor.py` (position reading only) | P1-1 | Unit tests on small inputs, incl. nested blocks |
| P1-3 | `yaml/scalars.py`: quoted scalars (single, double with escapes), `\|` and `>` block scalars. Comments are in `yaml/cursor.py`. | P1-2 | Unit tests for comment and quote edge cases. |
| P1-4 | `yaml/flow.py`: flow mappings and sequences | P1-2 | Unit tests; nested flow inside block and back |
| P1-5 | `yaml/errors.py`: `ParseError` with line and column. `yaml/parser.py` joins the parts and is the only entry point. The error cases are tab indentation, unclosed quote and bad indentation. | P1-3, P1-4 | Each error type has a test at the right line and column. |
| P1-6 | `yaml/marks.py`: records anchors, aliases, merge keys and a second document (reported, never resolved); nesting limit 64. | P1-4 | Marks at the right positions; a file at depth 64 parses and at 65 is refused. |

### Phase 2. Source, verdict, orchestrator, CLI

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P2-1 | `sources.py`: read the declared files, with root-relative paths using `/`. Sort them by byte order. A repeated file is read once. A file outside the root, or a missing one, is exit 2. | P1-1 | Tests for each case, including a path with `..` |
| P2-2 | `sources.py`: the `--env-file` input (required, decision 007) and the kind line (`# compose-kind:`) | P2-1 | Missing env file is exit 2; kind read from line 1 only. |
| P2-3 | `rules/registry.py`: the list of rule classes, empty until the first rule; `rules/base.py` has no `config` argument (decision 004). | F-7 | Test that the registry is a list of rule classes |
| P2-4 | STRUCT-004 and STRUCT-005 (byte rules) with golden samples | P2-2, P2-3, P0-2, P2-8 | Pass and fail samples for every clause of both rules |
| P2-5 | `verdict.py`: findings with rule, principle, location, detail, reason, fix, result; text rendering | P2-3 | Text golden output for a fixed input |
| P2-6 | `verdict.py`: JavaScript Object Notation (JSON) rendering. The header holds the checker name and version, constitution version, standard version, parser version, schema Secure Hash Algorithm (SHA-256), `rulesInStandard`, `rulesChecked` and inputs. | P2-5 | JSON golden output, and the header fields are tested. The header takes extra fields as an argument (dependency inversion). The schema SHA-256 is one such field, supplied by P3-1. |
| P2-7 | `deadline.py`: 5-second limit per file; exit 3 with a reason | none | Test with a slow stub rule |
| P2-8 | `orchestrator.py`: takes the catalogue, the rules and a deadline factory as arguments (dependency inversion). It runs every rule in ID order. It handles applicability and `rulesNotApplicable`. It performs the catalogue join. It sorts findings by stage, line, column and ID. A rule that raises is exit 3. | P2-6, P2-7, F-7 | Tests with fake rules and a fake catalogue: order, not-applicable, raise → exit 3. Does not depend on any rule. |
| P2-9 | `cli.py` and `__main__.py`: the composition root (builds catalogue, registry, orchestrator); `check` takes `--root`, `--env-file` and `--format text\|json`. The exit codes are 0, 1, 2 and 3. | P2-8 | End-to-end tests for each exit code |
| P2-10 | CLI: `rules`, `explain RULE`, `version` | P2-9 | Output tests; `explain` shows text, why, fix, principles. |
| P2-12 | `tests/test_limits.py`: nesting limit (STRUCT-001 at 65, pass at 64, from P1-6) and the 5-second limit with a controlled clock (exit 3) | P2-7, P2-9, P1-6 | Tests at and beyond each limit |
| P2-13 | `tests/test_encoding.py`: byte-order mark (BOM), carriage return and line feed (CRLF), lone carriage return (CR), final newline, invalid UTF-8 (Unicode Transformation Format, 8-bit), outside-root paths | P2-4, P2-9 | Tests per encoding case; invalid UTF-8 does not crash. |
| P2-14 | `tests/test_orchestrator.py`: the orchestrator tests of P2-8, moved here as one file. They cover order, not-applicable, raise and catalogue join. | P2-8 | Tests pass. `test_orchestrator.py` is the only test file for the orchestrator. |
| P2-11 | Determinism tests (repeat, file order, working directory, environment, locale) and safety tests (no execution, no side effects, no network, encoding) | P2-9 | `tests/test_determinism.py`, `tests/test_safety.py` pass; the golden verdicts are the snapshot for P9-4. |

### Phase 3. Schema validator (track B)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P3-1 | `schema/pin.py`: reads `compose-spec.json` and checks SHA-256 against the pin. It walks the schema and refuses any keyword outside the list in decision 002 (through the F-8 registry). | F-8, P2-6 | Test: a changed file is refused; an extra keyword is refused. |
| P3-2 | `schema/keywords/objects.py`, `arrays.py`, `scalars.py`: one `Keyword` class per keyword (`type`, `properties`, `additionalProperties`, `patternProperties`, `required`, `enum`, `pattern`, `minimum`, `maximum`, `items`, `uniqueItems`). `schema/validator.py` dispatches through the registry and does not change when a keyword is added. | F-8, P1-1 | One pass and one fail test per keyword; the validator's own tests use a stub keyword. |
| P3-3 | Validator references: `$ref` (local only), `$defs` | P3-2 | Pass and fail through a reference; a remote `$ref` is refused. |
| P3-4 | `schema/keywords/combinators.py`: `allOf`, `anyOf`, `oneOf` | P3-3 | Pass and fail for each; `oneOf` with two matches fails. |
| P3-5 | `schema/keywords/objects.py`: `unevaluatedProperties`; a bare reference from `interpolation` (F-2) is accepted where a number, integer or boolean is expected. | P3-4, F-2 | Test on the Compose schema's real uses |
| P3-6 | `schema/problems.py`: each `Problem` mapped to the line and column of the offending key or value in the tree; all failures reported, sorted | P3-5, P1-5 | Positions tested on invalid files |
| P3-7 | STRUCT-002 rule using the validator; golden samples for every clause | P3-6, P2-8, P0-2 | Pass and fail samples; component and complete both tested |
| P3-8 | STRUCT-001 rule (parse errors) with golden samples | P1-5, P2-8, P0-2 | Pass and fail samples |

### Phase 4. Structure and layout

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P4-1 | STRUCT-003 (services present and non-empty, `TreeRule`) and STRUCT-006 (`include:` and `extends:`; neither file is read) | F-7, F-5, P2-8, P0-2 | Golden samples; a test shows the named file is never opened. |
| P4-2 | STRUCT-007 (anchors, aliases, merge keys, second document) from the parser marks | P1-6, P2-8, P0-2 | Golden samples; `&` and `*` in strings and comments are not flagged. |
| P4-3 | LAYOUT-001 (top-level order) | P1-1, F-1, P2-8, P0-2 | Golden samples for each clause of LAYOUT-001 |
| P4-4 | LAYOUT-002 (service key order) | P4-3, F-1 | Golden samples for each clause of LAYOUT-002 |

### Phase 5. Names (track C)

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P5-1 | Moved to F-3. The `NameRule` base is a `ServiceRule`/`TreeRule` helper in `rules/names.py`, not in the shared `names` module. | F-3, F-7 | Unit tests |
| P5-2 | SERVICE-002 | P5-1, P2-8, P0-2 | Golden samples |
| P5-3 | NETWORK-002 and VOLUME-002 | P5-2 | Golden samples |
| P5-4 | SECRET-002 and CONFIG-002 | P5-2 | Golden samples |
| P5-5 | NAMING-001 (placeholder and single-character names) | F-1, F-7, P2-8, P0-2 | Golden samples; a placeholder inside a longer name passes. |

### Phase 6. Services

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P6-1 | SERVICE-001 (`image` or `build`; components may omit), a `ServiceRule` | F-5, F-7, P2-8, P0-2 | Golden samples |
| P6-2 | SERVICE-003 (`container_name` with replicas; name pattern, decision 005 and the standard) | P2-8, P0-2 | Golden samples |
| P6-3 | SERVICE-004 (relative `build.context`) and SERVICE-005 (`dockerfile` with `dockerfile_inline`) | P2-8, P0-2 | Golden samples |
| P6-4 | SERVICE-006 (`depends_on` long form, the three conditions, `healthcheck` for `service_healthy` defined in the file) | P2-8, P0-2 | Golden samples |

### Phase 7. Networks, volumes, secrets, configs

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P7-1 | NETWORK-001 (defined or external, from `definitions`) and NETWORK-003 (reserved label prefix) | F-6, F-1, P2-8, P0-2 | Golden samples |
| P7-2 | VOLUME-001 (defined or external) and VOLUME-003 (reserved label prefix) | P7-1, F-1 | Golden samples |
| P7-3 | VOLUME-004 (external volume carries no driver, options or labels) | P7-2 | Golden samples |
| P7-4 | VOLUME-005 (bind mounts relative; the test for "a path" from the standard) | P2-8, P0-2 | Golden samples; long syntax with `type: bind` |
| P7-5 | SECRET-001 (defined or external), SECRET-003 (exactly one source), SECRET-004 (relative `file:`) | P2-8, P0-2 | Golden samples |
| P7-6 | CONFIG-001 (defined or external), CONFIG-003 (exactly one source), CONFIG-004 (relative `file:`) | F-6, F-7, P2-8, P0-2 | Golden samples |

### Phase 8. Naming and environment

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P8-1 | NAMING-002 (three-part label keys) and NAMING-003 (service labels, reserved prefix) | F-1, F-7, P2-8, P0-2 | Golden samples; network and volume labels not judged by NAMING-003 |
| P8-2 | ENV-001 (interpolation syntax) | P2-8, P0-2 | Golden samples for each clause |
| P8-3 | ENV-002 (environment variable name endings) and ENV-004 (mapping form) | P2-8, P0-2 | Golden samples; `LOG_LEVEL: debug` passes. |
| P8-4 | ENV-003 (relative `env_file:`) | F-5, F-7, P2-8, P0-2 | Golden samples |
| P8-5 | Moved to F-4 (`values.py`). Rules that use it take it as an argument; no rule reads the env file itself. | F-4 | Unit tests |
| P8-6 | ENV-005 (ports: bare references, env-file values as whole numbers 1 to 65535, and a missing value fails), a `ServiceRule` using `interpolation` and `values` | F-2, F-4, F-5, F-7, P2-8, P0-2 | Golden samples. Each sample supplies an env file. |
| P8-7 | SECRET-005 (sensitive names; bare reference, no default, or `/run/secrets/`) and SECRET-006 (user names), using `interpolation` and the sensitive-word list in `standard` | F-1, F-2, F-5, F-7, P2-8, P0-2 | Golden samples. Case is ignored, and `KEYCLOAK_URL` is not sensitive. |

### Phase 9. Acceptance

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| P9-1 | Comfort corpus: `testdata/comfort/` with the standard's examples (small, medium, large, two components) and `.env.example`; `tests/test_comfort.py` | all rule phases | Every file passes every rule. |
| P9-2 | Coverage test: every rule in the catalogue has a `clauses.txt`. Every clause has its two samples, and no sample lacks a clause. | P0-3, all rule phases | Test passes. Missing samples are named. |
| P9-3 | Standard document check (exists): tables match `rules.json`; quick reference names real rules. | P4 to P8 | The `make py-docs` target leaves the file unchanged. |
| P9-4 | Verdict on the reference scripts is recorded as the expected output, and compared on every run. | P9-1 | Snapshot test passes. |

### Phase 10. Build, CI and release

| ID | Commit | Depends on | Done when |
| --- | --- | --- | --- |
| B-1 | Single-file build: `make py-build` writes `dist/composecheck.pyz` and `.sha256`. | P2-9 | Runs on a clean directory with only the interpreter. |
| B-2 | Continuous integration (CI) workflow `.github/workflows/docker-compose-test.yml`: Ubuntu with Python 3.9 and 3.13, macOS with 3.13; `make py-test` and `make py-docs --check` | P0-1 | Workflow green on a branch push |
| B-3 | Clean-machine job (AC15): the job runs the built file with only the interpreter on a fresh runner. | B-1, B-2 | Job green; the checksum is printed. |
| B-4 | `docker-compose/README.md`: how to use, develop and add a rule; the tools each test needs and that CI installs them. | P2-10 | README reviewed by Jon |
| B-5 | `docker-compose/CHANGELOG.md`: version 0.1.0 entry; `docker-compose/docs/releasing.md` describing the steps | all | Entry reviewed by Jon |
| B-6 | Tag and release v0.1.0 | B-5 | Only when Jon asks |

## 4. Milestones

| Milestone | Tasks | What Jon can see |
| --- | --- | --- |
| M1. Parser works | P1-1 to P1-6 | Any YAML Ain't Markup Language (YAML) file parses or fails with a line and column. |
| M2. First verdict | P2-1 to P2-10, P0-1 to P0-4, P2-4 | The `check` command runs and reports STRUCT-004 and STRUCT-005. |
| M3. Schema | P3-1 to P3-8 | STRUCT-001 and STRUCT-002 judge real files. |
| M4. All rules | P4 to P8 | Every rule has golden samples. |
| M5. Acceptance | P9-1 to P9-4 | The comfort corpus passes; coverage is complete. |
| M6. Shippable | B-1 to B-5 | A single file, a CI run and a changelog |

## 5. Open items

None in the code. Owner tasks, not code:

1. Review the README and changelog before B-6 (Jon).
2. Decide whether the Apache-2.0 text stays bundled (it is, for the schema). Decide also what licence the checker's own code takes before any public release (Jon).
3. Decisions 010 (env file relative to the root) and 011 (scalar typing, bare references) were agreed by Jon on 16 November 2026.
4. B-6, the tag and the release, only when Jon asks.

## 6. Status (16 November 2026)

Every phase is built, one commit per phase (the per-phase rule in section 1 was agreed on 15 November 2026). Commits are on `feature/docker-compose`.

| Phase | Commit | Result |
| --- | --- | --- |
| 0 tooling | `7b0757d` | P0-2, P0-4 and P0-5 went in with phase 2; P0-1 and P0-3 with this commit. |
| 1 parser | `cbd4c6f` | the YAML subset parser, 6 tasks |
| 2 source, verdict, orchestrator, CLI | `5ef5c59` | the first verdict (STRUCT-004 and 005) |
| 3 schema validator | `f2c172e` | STRUCT-001 and STRUCT-002; F-2 and F-8 |
| 4 structure and layout | `e447c62` | STRUCT-003, 006, 007; LAYOUT-001, 002; F-1 (layout part), F-5, F-7 |
| 5 names | `dab3696` | the five rules for Domain Name System (DNS) names and NAMING-001; F-3 |
| 6 services | `33dabac` | SERVICE-001, 003, 004, 005, 006 |
| 7 networks, volumes, secrets, configs | `1e5051e` | 12 rules; F-6 |
| 8 naming and environment | `80e8936` | 9 rules; F-4; all 41 rules |
| 11 secrets management | `367a5f5` | SECRET-005 tightened, SECRET-007, SECRET-008; `sensitive`, `variables`, `rules/opaque`; 43 rules |
| 9 acceptance | `56be3fc` | comfort corpus, coverage test, snapshot |
| 10 build, CI, documents | `d41aaa1`, `2684243` | single file, CI, README, CHANGELOG, licence text |

Afterwards (16 November 2026): line coverage brought to 100 per cent (`make py-coverage`, in CI), and the documents brought up to date.

Deviations from the plan are in the commit messages and in the solution design, section 10.

## 7. References

- Solution design: [compose-checker-solution-design.md](compose-checker-solution-design.md)
- Test strategy: [compose-checker-test-strategy.md](compose-checker-test-strategy.md)
- Standard: [../compose-standard.md](../compose-standard.md)
- Decisions: [../decisions/](../decisions/)
