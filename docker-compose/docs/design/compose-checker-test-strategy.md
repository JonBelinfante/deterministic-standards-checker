# Docker Compose checker: test strategy

<!-- toc -->

- [Overview](#overview)
- [1. Golden tests (the specification)](#1-golden-tests-the-specification)
- [2. Determinism tests](#2-determinism-tests)
- [3. Safety tests](#3-safety-tests)
- [4. Schema validator tests (tests/test_schema.py)](#4-schema-validator-tests-teststest_schemapy)
- [5. Limits](#5-limits)
- [6. Comfort corpus](#6-comfort-corpus)
- [7. Architecture tests](#7-architecture-tests)
- [7a. Interface tests (tests/test_registry.py)](#7a-interface-tests-teststest_registrypy)
- [8. Determinism of the document](#8-determinism-of-the-document)
- [9. Requirement mapping](#9-requirement-mapping)
- [10. CI](#10-ci)
- [11. Status](#11-status)
- [12. Coverage: lines and branches](#12-coverage-lines-and-branches)
- [13. Test pyramid and release readiness](#13-test-pyramid-and-release-readiness)
- [References](#references)

<!-- tocstop -->

Version 1.0, released as 1.0.0 and now 1.1.0 (implemented; Docker dropped, decision 002). Status of each requirement is in section 9; the verification against the requirements, with the open items, is in [definition-of-done.md](../definition-of-done.md). This strategy follows the Bash test strategy (`bash/docs/design/bash-checker-test-strategy.md`) and the decisions in `docker-compose/docs/decisions/`. Pass or fail only: there are no warnings in the tests.

## Overview

The tests prove four things. Every rule judges correctly on examples. The output is byte-identical on every run. The checker never executes or writes anything. The built-in schema validator judges as the pinned schema does. Each rule has one passing and one failing sample per clause of its text (AC6).

Test names use the rule identifiers (IDs) of `composecheck/data/rules.json` (`CMP-SECRET-005`), and the standard's bare IDs (`SECRET-005`) in file and folder names, as the Bash tests do with `BSH-`.

## 1. Golden tests (the specification)

**What:** Each of the 43 rules has passing and failing samples, one pair per clause. The clauses are listed in `docker-compose/tools/clauses/` (219 clauses, v1_01 to v1_06), in the Bash format: rule, clause text, pass case, fail case. `tests/test_clauses.py` checks that every rule has clauses. `tools/make_clauses.py` (`make py-clauses`) writes `clauses.txt` per rule and stops if a named sample does not exist.

```text
docker-compose/testdata/golden/CMP-SECRET-005/
  clauses.txt                  # one clause per line: id, text, pass case, fail case
  pass/
    password-file-path.yaml
  fail/
    password-literal.yaml
```

A sample that needs env values has a file of the same name with the suffix `.env` beside it, read as `--env-file` would be (for ENV-005). Each sample is run through the orchestrator with its one rule. A sample with no clause, or a clause with no sample, fails.

```mermaid
flowchart LR
    Src["tools/clauses/v1_*.py"] -->|"make py-clauses"| Man["testdata/golden/CMP-ID/clauses.txt"]
    Samples["pass/ and fail/ samples"] --> Man
    Src --> TC["test_clauses: every rule has clauses"]
    Src --> TG["test_golden: pass passes, fail fails"]
    Samples --> TG
    TG --> Orch["orchestrator running one rule"]
```

**Examples of the corrected cases** (the v0.1 examples used "warn", which the standard does not have):

| Input | Rule | Result |
| --- | --- | --- |
| `ports: ["8080:3000"]` | ENV-005 | fail (a literal port on both sides) |
| `ports: ["${WEB_PORT}:3000"]` | ENV-005 | fail (container port literal) |
| `ports: ["${WEB_PORT}:${WEB_CONTAINER_PORT}"]`, env file has both as integers | ENV-005 | pass |
| `ports: ["${WEB_PORT:-8080}:80"]` | ENV-005 | fail (a default) |
| `WEB_PORT=abc` in the env file | ENV-005 | fail (not an integer) |
| `WEB_PORT` absent from the env file | ENV-005 | fail (no value) |
| `invalid_service_name` | SERVICE-002 | fail |
| `123-invalid` | SERVICE-002 | **pass** (a label under Domain Name System (DNS) rules may start with a digit; `2fa` is an example in the standard) |
| `tier: frontend` in service labels | NAMING-002 | fail (fewer than three parts) |
| `com.docker.compose.custom: value` in service labels | NAMING-003 | fail |
| `com.example.app.tier: frontend` | NAMING-002, NAMING-003 | pass |
| `DB_PASSWORD: ${DB_PASSWORD:-changeme}` | SECRET-005 | fail (a default is a literal) |
| `DB_PASSWORD: ${DB_PASSWORD}` | SECRET-005 | fail (a reference is not a secret file) |
| `args: {API_TOKEN: x}` under `build` | SECRET-007 | fail |
| `command: ["app", "--password=hunter2"]` | SECRET-007 | fail |
| `command: ["app", "DB_PASSWORD_FILE=/etc/pw"]` | SECRET-007 | pass (a location) |
| `DB_PASSWORD_FILE: /run/secrets/x` with no `secrets: [x]` on the service | SECRET-008 | fail |
| `db_password: hunter2` | SECRET-005 | fail (case ignored) |
| `POSTGRES_PASSWORD_FILE: /run/secrets/db-password` | SECRET-005 | pass |
| `volumes: ["/srv/data:/data"]` | VOLUME-005 | fail |
| `volumes: ["./data:/data"]` | VOLUME-005 | pass |
| `volumes: ["cache-data:/data"]` (named) | VOLUME-005 | not applicable |
| `${VAR:unknown}` | ENV-001 | fail |
| `$DB_HOST` | ENV-001 | fail |
| `${UNDEFINED_VAR}` in a non-port value | none | no finding (the standard does not judge it) |

**Applicability tests:** A rule about `ports` on a file with no ports returns not applicable and appears in `rulesNotApplicable`. A complete-file rule on a component is not applicable.

## 2. Determinism tests

- **Repeat runs:** The same input five times gives byte-identical output.
- **File order:** The same files given in shuffled order give the same verdict (AC1).
- **Environment:** The same input under a different working directory, locale, `HOME`, hostname and `PWD` gives the same output (AC2). The test sets these to odd values.
- **Schema pin:** The header names the schema commit and the Secure Hash Algorithm (SHA-256) checksum (decision 003). A test fails if the vendored file's hash differs from the one in the catalogue.
- **Paths:** The root is declared; paths in the output are relative to it, with `/` separators (AC4).

## 3. Safety tests

- **No execution:** A file with `command: touch ./pwned`, a `healthcheck` that writes a file, and `entrypoint:` that would create a file. The test runs the checker, and no file exists afterwards. (AC12, see section 9 of the design.)
- **`env_file:` never read:** A file names `env_file: secret.env` containing `DB_PASSWORD=hunter2`. The checker output does not contain `hunter2`. A file-access trace shows that `secret.env` was not opened (decision 007).
- **`include:` and `extends:` never followed:** A file with `include: other.yaml` fails STRUCT-006. The trace shows that `other.yaml` was not opened (F9).
- **No side effects:** No file is created, modified or deleted in the working directory, the root, or `$HOME` (AC3). The test lists the tree before and after.
- **No network:** The test runs with network access blocked, where the platform allows it (AC3).
- **Encoding:** UTF-8 (Unicode Transformation Format, 8-bit) with a byte-order mark fails STRUCT-004. Carriage return and line feed (CRLF) line endings fail STRUCT-004. Invalid UTF-8 fails STRUCT-004 and does not crash (AC4).
- **Missing inputs:** A missing env file, an unreadable file and a file outside the root are exit 2, with no report.

## 4. Schema validator tests (`tests/test_schema.py`)

- **Every keyword the validator supports** has a pass and a fail case on a small schema of its own (decision 002 list).
- **An unsupported keyword** in the vendored schema fails a test, so a schema update cannot change what is checked silently.
- **STRUCT-002 on the Compose schema:** An unknown top-level key, a wrong type, an unknown service key, a bad `ports` form, and a bad `depends_on` shape each fail at the right line and column; `x-` extension keys pass.
- **`${VAR}` as a number or boolean** passes; a literal of the wrong type fails.
- **Components** are validated like complete files.
- **Pin:** The vendored file's SHA-256 equals the one recorded in the catalogue (`d549057e...`).
- **Reference results:** The standard's examples all pass. For a sample of 30 invalid files, the failing keys match the official schema's validator, run once outside the suite and recorded as the expected result.

```mermaid
flowchart LR
    Inputs["pinned schema and testdata/reference/invalid/ (30 files)"] --> Current{"tools.reference_current: input digest unchanged?"}
    Current -- no --> Run["tools.reference_run in .refvenv (jsonschema 4.23.0)"]
    Run --> Rec["official.json and expected.json"]
    Current -- yes --> Rec
    Rec --> Test["tests/test_reference.py: same failing paths"]
    Inputs --> Test
```

`make py-reference` does all of this; the suite alone runs only `test_reference`.

## 5. Limits

- **Time:** A file that takes longer than 5 seconds gives exit 3 and no verdict (decision 015 for Bash; the same limit here).
- **Nesting:** A file nested deeper than the limit fails STRUCT-001 (limit 64, decision 009; test at the limit and one above).
- **Size:** No size limit is set beyond the time limit and the nesting limit. The tests do not measure a file of one megabyte.

## 6. Comfort corpus

`docker-compose/testdata/comfort/` holds the reference files of section 1 of the standard, exactly as written there:

- `small.yaml`, `medium.yaml`, `large.yaml`: complete files, checked with `.env.example` as the env file;
- `compose.override.yaml`, `compose.prod.yaml`: components, each checked on its own.

Each must pass every rule (AC13). The examples were also accepted by `docker compose config` on Docker Compose v5.6.1 on 15 November 2026 (a one-off check, not part of the suite).

Rule: The corpus files are copies of the standard's examples. A change to one is a change to the standard, and the two are updated together.

## 7. Architecture tests

- `composecheck` never imports `bashcheck`, and nothing under `bash/` is changed for Compose (decision 001).
- An explicit table of allowed imports per module (as in `bash/tests/test_architecture.py`) is checked against every module's imports. A module may always import itself; anything else not in its row fails the test. The layers of solution design 4.4 are the table's order.
- Rule modules import only the rule base and the shared facts (solution design 4.4), never another rule, the registry, the orchestrator or the command-line interface (CLI).
- `yaml/` imports nothing outside `yaml/`.
- No module except `deadline.py` reads the clock. No module starts a process, opens a network connection or reads the environment. `float` and `eval` are not used.
- Only `sources.py` and `catalogue.py` open files, and only for the inputs they are given.
- The verdict module does not import rule modules.

## 7a. Interface tests (`tests/test_registry.py`)

- Every rule in the registry subclasses exactly one hook base (`Rule`, `TreeRule` or `ServiceRule`), overrides exactly one hook, and never overrides `check`.
- Every rule returns an `Outcome`; a `TreeRule` with `complete_only` returns not applicable for a component.
- Every `Keyword` in the schema registry returns a list of `Problem` for any instance; every keyword name in the pinned schema is registered.
- The registry lists every rule in `rules.json`, once each.

## 8. Determinism of the document

- `tests/test_standard_docs.py` (exists): the rule tables in `docs/compose-standard.md` are exactly what `rules.json` generates. Every rule appears in a table. The quick reference names only rules that exist. A marker without rules, or a table without a marker, is refused.

## 9. Requirement mapping

Status as of 5 December 2026 (450 tests). "Done" means the test exists and passes in `make py-test`.

| AC / F | Requirement | Test | Status |
| --- | --- | --- | --- |
| AC1 | Deterministic | `test_determinism.py` (repeat runs, file order, working directory) | Done |
| AC2 | Locale, working directory, environment do not change output | `test_determinism.py` (environment, locale, `HOME`, `PWD`) | Done |
| AC3 | No network, no files outside inputs, no writes | `test_safety.py` (no side effects); `test_architecture.py` (no network or process module) | Done |
| AC4 | Line endings and encodings handled and tested | `test_encoding.py`, `test_sources.py` (paths, `..`, symlinks), golden STRUCT-004 | Done |
| AC5 | Every rule has an ID, principle, reason and fix, and can be listed | `test_registry.py`, `test_cli.py` (`rules`, `explain`) | Done |
| AC6 | Every rule has a pass and a fail golden case | `test_golden.py` (every clause of every rule); `test_make_clauses.py` (manifests) | Done |
| AC7 | Structure rules enforced | golden `CMP-STRUCT-*` samples | Done |
| AC8 | No suppression from a file or the configuration | There is no configuration (decision 004); `test_safety.py` (`TheNoWaivers`) | Done |
| AC9 | Verdict fields in text and JavaScript Object Notation (JSON) | `test_verdict.py` | Done |
| AC10 | Checker and constitution version in every verdict | `test_verdict.py` (header), `test_cli.py` (version) | Done |
| AC11 | "Conforms to standard X, version Y"; no correctness claim | `test_verdict.py` (wording) | Done |
| AC12 | Never executes, sources or evaluates input | `test_safety.py` (nothing executed; env file and include target not read) | Done |
| AC13 | Comfort corpus passes in full | `test_comfort.py`; `make py-run` | Done |
| AC14 | The checker meets its own standard | Not applicable (the Compose spec is not a standard for Python) | Recorded |
| AC15 | Runs with only the interpreter | `test_build.py` (from another folder, `python3 -I`); continuous integration (CI) job `clean` on a fresh runner | Done |
| AC17 | Checksum of the checker file | `test_build.py` (checksum, reproducible); CI `test` and `clean` jobs | Done |
| AC16 | The plugin adds no rules and gives the same verdict as a hook | `test_plugin.py`, `test_plugin_skills.py` (decision 012): the plugin carries the checker unchanged and verifies its checksum. The plugin route and the plain route were compared byte for byte with the checker file of the GitHub Release on 29 November 2026 (output and exit codes identical on every run). | Done |
| AC18 | Changelog entry for every golden change | `tools/changelog_check.py`, run on every pull request by `changelog-check.yml` | Done |
| F2 | Rules parse, not grep | Rules read the parsed tree. There is no automated test. | By review only |
| F5 | No inline waivers | `test_safety.py` (`TheNoWaivers`) | Done |
| F10 | Rule text from data only | `test_standard_docs.py`, `test_registry.py`, `test_coverage.py` | Done |
| AC22 | The optional trail | Not built for Compose in version 1 | Not applicable |
| (coverage) | Line and branch coverage 100 per cent | `make py-branch` (the vendored `covtrace`), in `make py-release` and the release workflow | Done |

Section 4, reference results: done. The official JSON Schema validator (jsonschema 4.23.0, draft 2020-12) was run once on 30 invalid files against the pinned schema, outside the suite (`docker-compose/tools/reference_run.py`). The checker reports the same failing paths for all 30 (`tests/test_reference.py`). The two normalisations are in the tool's docstring. They cover where an unknown key or a duplicate item is reported, and an `unevaluatedProperties` error that the official validator adds when a key inside a service is wrong.

## 10. CI

`.github/workflows/docker-compose-test.yml`, on pull requests and pushes to `main` when `docker-compose/`, `vendor/` or the workflow changes, and on demand:

1. Job `test` (Ubuntu, Python 3.9) runs `make py-test` and `make py-run` (the comfort corpus). It then runs `make py-docs` followed by `git diff --exit-code`, which checks that the standard's tables are unchanged. `make py-build` runs twice, and the checksum is checked (reproducible). The job uploads the file and the corpus as an artifact.
2. Job `clean` (a fresh Ubuntu runner, no Python setup step): it checks the artifact's checksum, and it runs the built file with `python3 -I` on the comfort corpus (AC15).

```mermaid
flowchart LR
    subgraph test["Job test: Ubuntu, Python 3.9"]
        direction LR
        A["py-test"] --> C["py-run"] --> D["py-docs, no diff"] --> E["py-build twice, checksum"] --> F["upload artifact"]
    end
    subgraph clean["Job clean: fresh runner"]
        direction LR
        G["checksum"] --> H["python3 -I on the comfort corpus"]
    end
    F --> G
```

Acceptance: all golden tests pass. Determinism and safety tests pass, the comfort corpus passes 100%, and line coverage is 100 per cent. There are no file side effects or network calls, and a run takes under 5 seconds per file (the time limit).

## 11. Status

Done: the golden samples, the clause manifests, the comfort corpus, the reference results of section 4, every test in section 9, the CI jobs, the single-file build, the plugin, the release tools and the release (`compose-v1.0.0`).

Still open (the full list is section 5 of [definition-of-done.md](../definition-of-done.md)):
1. Branch coverage is an approximation (the vendored `covtrace`): the arcs of each if, for and while, not the parts of a boolean expression or the paths of an exception. A coverage tool that counts those would report differently.
2. Platforms other than Ubuntu with Python 3.9 (section 13).

## 12. Coverage: lines and branches

**Line coverage** asks whether each line of the checker's code ran during the suite. The `make py-coverage` command (the vendored `covtrace`) measures it with the standard library. The executable lines come from the compiled code, and the lines that ran come from a trace of the suite. It must be 100 per cent. Result: 3,320 executable lines, all run.

**Branch coverage** asks whether each outcome of each decision ran. An **arc** is a step the program can take from one line of code to the next. A decision (an `if`, a `for` or a `while`) has arcs to each place it can go. For example, `if x:` at line 10 with its body at line 11 and its `else` at line 14 has two arcs, 10 to 11 and 10 to 14. A loop has an arc into its body, an arc out when it ends, and an arc back from the end of its body to its header. A branch is covered when its arc has been taken. The `make py-branch` command (the vendored `covtrace`) must report 100 per cent. Result: 808 arcs, all taken.

What branch coverage tests, and what it does not:

- It tests that every outcome of every `if`, `for` and `while` in `composecheck/` runs at least once. A line can run without its other side ever running. Branch coverage catches that; line coverage does not.
- It does not test that the outcome is right. A branch can run with a wrong expectation. The golden tests and the unit tests judge the result; branch coverage only shows that the path was walked.
- It does not count the parts of a boolean expression (each side of `and` or `or`), the paths of an exception, or the code run by a subprocess. The built file's subprocess run (`test_build.py`) runs the same code the in-process tests run.
- The measure is an approximation (the vendored `covtrace`). It takes the possible arcs from the syntax tree and the taken arcs from a line trace. It corrects three effects of how CPython reports lines. First, an `if` body continues after the whole `if`. Second, `while True:` has no line event of its own and is not a decision. Third, a multi-line statement and a `continue` report a line other than the one the arc is named by. A coverage tool that counts boolean parts and exception paths will report slightly differently.

Where the arcs are taken: the golden tests take most of them; `tests/test_branches_yaml.py`, `tests/test_branches_core.py`, `tests/test_branches_last.py`, `tests/test_branches_split.py` and `tests/test_branches_arcs.py` take the rest. Each test in those files names the arc it takes, as `file_line_to_line` or the file's own description. The gate (`make py-branch`) runs in `make py-release` and in the release workflow, not on pull requests.

## 13. Test pyramid and release readiness

The checker is tested in layers, from the many small tests at the base to the few whole-system tests at the top. A level passes only when the levels beneath it pass. Each level proves something the level below cannot.

```mermaid
flowchart BT
    U["Unit: one module at a time (263 tests)"] --> G["Rule, golden: one rule at a time (16 tests, 219 clauses)"]
    G --> I["Integration: rules with orchestrator, verdict, registry (61)"]
    I --> S["System: CLI, built file, comfort corpus, determinism, safety (69)"]
    S --> R["Release acceptance: clean runner, reference run, owner's review"]
```

Beside the pyramid: the release tool tests (34) and the architecture tests (7). In all, 450 tests.

| Level | What it proves | Where | Tests | Status |
| --- | --- | --- | --- | --- |
| Unit | Each module does its job on small inputs; every error branch gives its message. | `test_parser`, `test_schema`, `test_interpolation`, `test_sources`, `test_definitions`, `test_names`, `test_env_selection`, `test_secrets`, `test_opaque_environment`, `test_branches_yaml`, `test_branches_core`, `test_branches_last`, `test_branches_split` | 263 | Done; 100 per cent line and branch |
| Rule (golden) | Each rule judges each clause: a pass sample passes, a fail sample fails. | `test_golden`, `test_make_clauses`, `test_coverage`, `test_clauses`; `testdata/golden/` | 43 rules, 219 clauses, 244 sample files; 16 tests | Done |
| Integration | The rules run together with the orchestrator, the verdict and the registry; the catalogue and the rule texts agree. | `test_orchestrator`, `test_verdict`, `test_registry`, `test_standard`, `test_standard_docs`, `test_cli`, `test_branches_arcs` | 61 | Done |
| System | The whole program, as a user runs it: encodings, limits, determinism, safety, random input, the comfort corpus, the built file, the plugin's wrapper | `test_encoding`, `test_limits`, `test_determinism`, `test_safety`, `test_no_secret_in_output`, `test_parser_fuzz`, `test_comfort`, `test_build`, `test_reference`, `test_plugin`, `test_plugin_install`, `test_plugin_skills` | 69 | Done. The built file is run from another folder with the interpreter alone. The plugin's wrapper runs in its own process, as Claude Code runs it. |
| Release tools | The release steps and tools behave as documented, against fakes. | `test_release_steps`, `test_release_tools` | 34 | Done |
| Architecture and quality gates | The layering holds; line and branch coverage are 100 per cent; the standard's tables match the data. | `test_architecture`, `make py-branch` and `make py-docs` | 7, plus two gates | Done |
| Reference | The schema validator reports the same failing paths as the official JSON Schema validator. | `test_reference` (in the system row above); `make py-reference` (the official run is repeated on demand) | 30 files | Done; rerun when the schema changes |
| Release acceptance | The built file works on a clean machine with only the interpreter; the release is the one that was tested. | CI `clean` job; `docs/releasing.md` | 1 job | Clean job done for Ubuntu; see the gaps below. |

What was needed before a release, and where it stands for version 1.0.0 ([Repository decision 005](../../../docs/decisions/005-version-1-0-0.md) records the decisions; Windows is out of scope):

1. **Platforms.** The standard names Linux, macOS and Windows as targets. CI runs Ubuntu only. The README says Python 3.9 or later, but only 3.9 is run. Before a release, run the suite once on macOS and once on Python 3.13, by hand or in a single release job. Windows has no machine here; it is a stated limit until one is available.
2. **Parser robustness.** Done: `tests/test_parser_fuzz.py` gives the parser seeded random bytes, random pieces of YAML, mutated real files, every cut of a real file, and deep and long input. Only a tree or a `ParseError` comes out; any other exception would become exit 3, which is a checker fault and not a finding.
3. **Mutation check (optional).** Break a rule on purpose and check that the golden tests fail. This shows the tests catch wrong rules, which coverage cannot show. Not done.
4. **Owner's review.** The standard was approved by Jon on 28 November 2026; the rule texts and the standard's examples were his to accept. Decisions 010 and 011 were agreed by Jon on 16 November 2026.
5. **Licence.** The checker is under the Apache License 2.0 (`LICENSE`, `NOTICE`); the bundled schema licence is in place (`composecheck/data/LICENSE-2.0.txt`).
6. **Releases.** Made only when Jon asks (`docs/releasing.md`); `compose-v1.1.0` is the current one.

Before a release, `make py-release` must pass. It runs every level in order: `make py-test` (unit, golden, integration, system), `make py-branch` (the gate for lines and branches), `make py-run` (the comfort corpus), `make py-build` and `release-check` (the single file is reproducible and runs alone with the interpreter), and `make py-reference` (the reference run, with the pinned validator in `docker-compose/.refvenv`). The `make plugin-build` command builds the Claude plugin (decision 012) into `dist/plugin/`. It must pass on the platforms in gap 1, which the target does not cover. The reference run must be current, and gaps 2 to 6 must be closed or accepted by Jon.

```mermaid
flowchart LR
    A["py-test"] --> B["py-branch"] --> C["py-run"] --> D["py-build"] --> E["release-check"] --> F["plugin-build"] --> G["py-reference"]
```

## References

- Bash test strategy: `bash/docs/design/bash-checker-test-strategy.md`
- Compose Specification: <https://github.com/compose-spec/compose-spec>
- Standard: `docker-compose/docs/compose-standard.md`
- Decisions: `docker-compose/docs/decisions/`
