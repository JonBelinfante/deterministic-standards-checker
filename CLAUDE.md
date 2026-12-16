# CLAUDE.md

> **Decision numbers are per flavour.** Repository-wide decisions, on continuous integration (CI), security, tooling and version 1.0.0 (`docs/decisions/005-version-1-0-0.md`), are in `docs/decisions/` ("Repository decision N"). "Bash decision N" is in `bash/docs/decisions/`; "Compose decision N" is in `docker-compose/docs/decisions/`. Release tags differ too: Bash `vX.Y.Z`, Compose `compose-vX.Y.Z`, Dockerfile `dockerfile-vX.Y.Z`, Python `python-vX.Y.Z`. "Python decision N" is in `python/docs/decisions/`.

> **Starting a session, or resuming after the conversation was compacted?** Read this file, then [bash/README.md](bash/README.md) (how to use, develop and extend the checker). Decisions already taken are in `bash/docs/decisions/`.

## What this is

A local, deterministic checker judges whether code is **written to a house standard**. It is grounded in the eight principles of the [constitution](docs/deterministic-standards-constitution.md). It never runs code and never judges whether code works. The requirements are in the [Product Requirements Document (PRD)](docs/prd-deterministic-standards-checker.md), version 1.7. The owner and approver is Jon Belinfante.

## Current state

All four checkers are released: Bash at **1.2.0** (10 December 2026), Docker Compose and Dockerfile at **1.1.0** (7 December 2026), Python at **1.1.0** (8 December 2026). They are independent of each other (Compose decision 001; each has its own copy of what it needs). Each is one standard-library Python package, one checksum-verifiable file and one Claude plugin. Coverage is 100 per cent of lines and branches in each, and the four share one coverage tool (Repository decision 004).

| | Bash | Docker Compose | Dockerfile | Python |
|---|---|---|---|---|
| Folder, package | `bash/`, `bashcheck` | `docker-compose/`, `composecheck` | `docker/`, `dockerfilecheck` | `python/`, `pythoncheck` |
| Version, tag | 1.2.0, `v1.2.0` | 1.1.0, `compose-v1.1.0` | 1.1.0, `dockerfile-v1.1.0` | 1.1.0, `python-v1.1.0` |
| Standard | version 9, 177 rules in 30 families | version 1, 43 rules in 9 families | version 1, 52 rules in fifteen families | version 2, 189 Python rules in 23 rule families |
| Clauses, tests | 1,355 clauses, 1,625 tests | 219 clauses, 450 tests | 223 clauses, 482 tests | 2,242 Python clauses, 1,208 tests |
| Coverage | 3,083 arcs, 12,032 lines | 808 arcs, 3,320 lines | 618 arcs, 3,212 lines | 1,296 arcs, 6,587 lines |
| Single file, plugin | `bashcheck.pyz`, `bash-standard` | `composecheck.pyz`, `compose-standard` | `dockerfilecheck.pyz`, `dockerfile-standard` | `pythoncheck.pyz`, `python-standard` |
| Decisions | `bash/docs/decisions/` (001 to 031) | `docker-compose/docs/decisions/` (001 to 015) | `docker/docs/decisions/` (001 to 008) | `python/docs/decisions/` |
| Workflows | `ci.yml`, `release.yml` | `docker-compose-test.yml`, `docker-compose-release.yml` | `dockerfile-test.yml`, `dockerfile-release.yml` | `python-test.yml`, `python-release.yml` |

- **Bash.** **Version 1.2.0, Bash standard version 9** is the latest release, with 177 rules (interactive scripts and the second reserved library `interactive.sh`, decision 030; `CLEANUP_PATHS` rules, decision 029; a failed rule gives `incomplete` and exit 3, decision 028; the text report grouped by principle, decision 031). The baseline is Bash 5.0 (Bash decision 020) and the constitution is version 1. The standard's own functions live once, in the reserved library `runtime.sh`: medium and large scripts import it as `source "${SCRIPT_DIR}runtime.sh"`, small scripts keep their own copies, and libraries that call libraries say `# Depends:`. A medium or large script keeps a private run log (`start_run_log "$@"`, `end_run_log`, `trap_signals`; Bash decision 024). The parser refuses nesting beyond 64 levels (016) and a file that takes more than 5 seconds gets exit 3 and no verdict (015). `--trail FILE` writes an optional per-rule trail (017). Six reference scripts and the libraries `runtime.sh` and `interactive.sh` in `bash/testdata/comfort/` pass all 177 rules. `bash/tools/use_runtime.py` converts scripts to import `runtime.sh` (`--refresh` brings older blocks up to date). The plugin source is `bash/plugin/`, with the checker built in and pinned by digest.
- **Docker Compose.** One class per rule, its own standard-library YAML parser, no configuration (Compose decision 004). STRUCT-002 validates against a pinned Compose Specification schema built into the checker. Docker is never used. The env file is found beside each checked file (decision 013). The standard was approved by Jon on 28 November 2026; `compose-v1.1.0` carries the approved text (`compose-v1.0.0` does not). Documents: `docker-compose/docs/compose-standard.md`, the design, test strategy and delivery plan in `docker-compose/docs/design/`, and `docker-compose/README.md`.
- **Dockerfile.** Version 1 judges Linux images only; a Windows file fails STRUCT-007 as unsupported. A `RUN` may hold only simple shell (below). Four reference Dockerfiles in `docker/testdata/comfort/` pass every rule, and 132 sample Dockerfiles are an oracle (`docker/corpus/expected.json`, manifest `docker/corpus/FAILURES.md`). `make py-scripts` runs the Bash checker on the corpus scripts. The `docker buildx build --check` cross-check is recorded in `docker/docs/design/dockerfile-checker-docker-cross-check.md`. Documents: `docker/docs/dockerfile-standard.md`, `docker/docs/design/dockerfile-checker-*.md` and `docker/README.md`.
- **Python.** The standard is version 2 (189 Python rules in 23 rule families; version 1 approved 30 November 2026, version 2 on 7 December 2026 with the DOC-001 text widened and five rule texts corrected) in `python/docs/python-standard.md`. Every one of the 189 Python rules is built, with 2,242 Python clauses, 1,208 tests, 100 per cent line and branch coverage (1,296 arcs, 6,587 lines), a corpus of 269 files in `python/corpus/`, the single file `pythoncheck.pyz` (`make py-build`), the release tools and the workflows `python-test.yml` and `python-release.yml`. The checker meets its own standard (an empty baseline in `python/tests/`). It needs Python 3.12 or later (the other three stay at 3.9), a file declares its profile with `# python-kind:`, and the coverage run uses four workers (`make py-branch`). Package `pythoncheck`, prefix `PYT-`, tag `python-vX.Y.Z`, plugin `python-standard` (source in `python/plugin/`). Version 1.1.0 is released. Still to do: validation on real public files (D-2, waits for Jon). Documents: `python/README.md`, `python/docs/`, the delivery plan in `python/docs/design/`. **Fixers:** `python/tools/fixer/` holds `digest`, `pyfix`, `docs`, `namemap`, `overrides`, `statics`, `strsplit`, `tidy` and `pathconv`; its README is the reference for which to run for which finding. Use them before fixing findings by hand. They meet the standard with 100 per cent line and branch coverage (`make py-fixer-branch`, part of `make py-release`), and need black from `make fixer-env` (Repository decision 008).
- **The repository's own Python (5 December 2026).** Every tracked Python file outside `vendor/`, `testdata/` and `corpus/` passes the Python checker: 868 files, no findings. `vendor/` is left as it is (385 findings in 10 files). The verdicts on the sample files of Bash, Docker Compose and Dockerfile are unchanged. Released in 1.1.0, in Bash, Compose and Dockerfile: the plugin wrapper gives up after 600 seconds (exit 3, no verdict), and the editing hook no longer crashes on a `file_path` that is not text. PYT-SEC-011 now allows a bare `/tmp` or `/var/tmp` in a module-level tuple, list or set assigned whole to a name (approved by Jon).
- **Record keeping.** AC14 (the checker meets its own standard) is not applicable to any flavour: Python and the Compose spec are outside the Bash standard. Each requirement is mapped to its test in the flavour's test strategy.

## Repository layout

```
CLAUDE.md, README.md        project instructions and the introduction
docs/                       shared by every flavour: the PRD, the constitution, the product brief, the proposal
tools/                      repeated work as Python tools (edit_text.py, t.py, ship.py): see tools/README.md
python/tools/fixer/         the tools that fix Python-standard findings: python/tools/fixer/README.md is the reference for what to run and when
survey/                     a report-only survey of repeated, unused and weak Python code; no verdict, not a flavour (Repository decision 007; survey/README.md)
vendor/                     a pinned copy of covtrace, the coverage tool kept in its own repository (Repository decision 004)
bash/                       the Bash flavour
  bashcheck/                the product: parser, rules, orchestrator, verdict, command line; data/rules.json
  tests/                    unit, golden, determinism, safety, architecture and portability tests
  testdata/                 golden/BSH-<ID>/{pass,fail}/ samples and clauses.txt; comfort/ reference scripts
  plugin/                   source of the Claude plugin (skills, hook, check.py wrapper); built by tools/build_plugin.py
  tools/                    standard generator, clause tools, snapshots, single-file build, plugin build, release.py, plugin_install.py
  docs/                     the standard, design notes, decisions (one short note per choice)
  Makefile, CHANGELOG.md
docker-compose/                     the Docker Compose flavour (see docker-compose/README.md)
  docs/                     design, decisions, test strategy
  testdata/                 golden samples; comfort/ reference Compose files
docker/                     the Dockerfile flavour: `dockerfilecheck/`, the corpus of 132 files in `corpus/`, the standard and design documents in `docs/` (see docker/README.md)
```

Most commands are run from `bash/`. Docker Compose commands are run from `docker-compose/` (see `docker-compose/README.md`); the same targets exist there (`make py-test`, `py-coverage`, `py-branch`, `py-run`, `py-build`, `plugin-build`, `plugin-install`, `bump`, `versions`, `release`, `py-release` for the whole test pyramid) and run `python3 -m composecheck check --root DIR --env-file FILE FILE...`.

## Commands

```
python3 -m bashcheck check --root DIR FILE...     run the checker
make py-test      every test (about 30 seconds); run before calling any step done
make py-test-log  the same with each test named; output also kept in bash/logs/py-test-<UTC time>.log (not in git)
make py-run       check the reference scripts; must report no findings
make py-branch    line and branch coverage in one traced run, by the vendored covtrace (Bash: about 3 minutes in 4 worker processes, `JOBS=1` for one, `RECORD=--record` to refresh bash/tools/class_seconds.json; Compose and Dockerfile: seconds, and make py-coverage is lines only)
make py-docs      rewrite the rule tables of the standard from bashcheck/data/rules.json
make py-build     dist/bashcheck.pyz and its checksum
make plugin-build dist/plugin/, the Claude plugin with the checker built in (make plugin-install: into $HOME)
make release TAG=vX.Y.Z [DRY=--dry-run]   check, test, build, tag and publish a release (tools/release.py; gh logged in)
make plugin-compare   AC16: the plugin and the plain checker file give the same bytes on every folder of samples (about 3 minutes; `python3 -B -m tools.plugin_compare --checker FILE` for the Release file)
make bump VERSION=X.Y.Z   raise the version in every place, roll the CHANGELOG, write docs/releases/X.Y.Z.md (no commit); make versions checks (docs/releasing.md)
make plugin-install   build the plugin, add the marketplace, install it, and verify it (tools/plugin_install.py; claude on PATH)
python3 -B -m tools.use_runtime [--refresh] FILE...   convert scripts that carry the standard's blocks to import runtime.sh, or bring older blocks up to date (Bash decisions 023, 024; judges nothing)
python3 -B -m tools.make_clauses       rebuild testdata/golden/*/clauses.txt from tools/clauses/
python3 -B -m tools.clause_report      regenerate bash/docs/design/clause-coverage.md
python3 -B -m tools.snapshot           refresh the snapshots (read the diff)
```

**Use `tools/` first** for repeated work instead of writing it again. **To fix Python-standard findings, read [python/tools/fixer/README.md](python/tools/fixer/README.md) first:** it says which tool to run for which finding. The tools are `tools/edit_text.py` (exact text replacement that refuses when ambiguous), `tools/t.py bash|docker-compose [--coverage]` (tests, failures only) and `tools/ship.py -m TITLE [--all] [--merge]` (commit, push, open a pull request (PR), wait for checks, merge). The index is `tools/README.md`.

Run modules as `python3 -B -m ...`. Keep the repository on a local disk. In a cloud-synced folder, the suite ran about ten times slower, and a stale sync once broke it.

## How the code is organised (Bash flavour)

- The design is [bash/docs/design/bash-checker-solution-design.md](bash/docs/design/bash-checker-solution-design.md); the test strategy is [bash/docs/design/bash-checker-test-strategy.md](bash/docs/design/bash-checker-test-strategy.md). Read it before changing the code.
- One class per rule in `bashcheck/rules/<family>.py` or `<family>_<topic>.py` (`Rule`, `TreeRule` or `CommandRule`). The orchestrator, verdict, command line and parser are separate modules with one job each. `tests/test_architecture.py` enforces what may import what.
- Rule text, reason, fix and principles live in `bashcheck/data/rules.json`; the rule tables of the standard are generated from it (`make py-docs`), and a test fails if they are edited by hand.
- Adding a rule: the checklist is in [bash/README.md](bash/README.md). A rule is not done until it has a class, a catalogue entry, golden cases (pass and fail) and a test class.

## How the code is organised (Docker Compose flavour)

One class implements each rule. The checker has its own copy of the Bash pattern (Compose decision 001) and its own standard-library YAML parser. It has no configuration (Compose decision 004). STRUCT-002 validates against a pinned Compose Specification schema built into the checker, using the checker's own validator. Docker is not used, and the PRD is unchanged (Compose decisions 002, 003). The design is `docker-compose/docs/design/compose-checker-solution-design.md`, and section 10 of it gives the build as it stands. The test strategy is `docker-compose/docs/design/compose-checker-test-strategy.md`. The delivery plan is `docker-compose/docs/design/compose-checker-delivery-plan.md`.

## Source of truth

- The Bash standard is [bash/docs/bash-standard.md](bash/docs/bash-standard.md); the principles are in the [constitution](docs/deterministic-standards-constitution.md).
- The PRD is authoritative. If a design or implementation choice conflicts with it, stop and raise it. Do not quietly deviate.
- Cite PRD identifiers (IDs: F1–F11, AC1–AC22, section numbers) in design notes, commits and tests so every decision traces back to a requirement.
- Decisions the PRD already took (section 18) and decisions recorded in `bash/docs/decisions/` are closed. Do not re-litigate them.
- Do not expand scope. Non-goals (PRD section 6) stay out. They are: no correctness judgments, no inline waivers, no per-project dialects, no model or probabilistic logic in the verdict and no cross-file checks.

## Non-negotiable constraints

These shape every design choice. Treat a violation as a defect.

1. **Deterministic.** Same rules, config, input files and checker version give byte-identical output. The output depends on no env vars, locale, hostname or network. Only the per-file time limit reads a clock. It is 5 seconds, in `bashcheck/deadline.py`, and it gives exit 3 and no verdict (Bash decision 015). Stable ordering of files and findings. No timing-dependent parallelism. No floats in the verdict. Paths relative to a declared root. Explicit line-ending and encoding handling (PRD section 10, AC1–AC4).
2. **Pass or fail only.** No warning tier, no "cannot determine". Unparseable input fails under its own rule (F4, section 11).
3. **Rules live in the binary.** Each rule has an ID, a principle link and a rationale compiled in. Config tunes numeric thresholds only and can never enable, disable or reshape rules (F10, section 12, AC5, AC8).
4. **Parse, don't grep.** Rules are pure functions over a syntax tree, not regex over text (F2). Layout rules, comments and the byte-level input rules are the stated exceptions.
5. **Never execute, source or evaluate input.** Sourced files are not followed (F9, AC12).
6. **No inline waivers** or "disable rule" comments (F5).
7. **Single self-contained deliverable** per flavour: one checksum-verifiable file that needs only a supported interpreter on the target, nothing else (AC15, AC17 as amended in v1.3; Bash decision 008).
8. **Shared verdict contract** across all flavours: rule ID, principle, location (nested for embedded shell), plain reason, pass/fail. Header carries checker name, checker version, constitution version and input list. Wording is "conforms to standard X, version Y", never "this script is good" (section 11, AC9–AC11).
9. **The caller chooses the binary.** The tool never guesses file type.

## Testing standards

- **Golden tests are the specification.** Every rule has at least one passing and one failing case (AC6), one pair per clause of its text. A change to any golden result needs a `bash/CHANGELOG.md` entry stating what changed and why (AC18).
- Keep tests for: determinism (repeat runs, shuffled file order, different cwd, locale and environment), line endings and encodings, unparseable input, inputs that would cause side effects if executed (AC12), and no network or out-of-scope file access (AC3). `tests/test_every_rule_input.py` runs a sample of every rule through the safety and encoding guards.
- The comfort corpus of reference scripts must pass 100% (AC13). Do not generate sets of whole scripts for testing; add a whole script only when Jon asks for one.
- A test either runs or is deleted. None may skip itself because of the product's state. A test that needs a tool (Bash 5.0 or later, shfmt 3.14.1, a German locale) skips on a developer's machine without it, but **fails in CI** (`tests/helpers.py`, `need`). The workflows install these tools, and `bash/README.md` ("Develop") lists them. Add a new dependency to the workflows, `bash/README.md` and that list together.
- Run the full suite (`make py-test`) before calling any step done. Report failures with their output. Do not claim success on partial results.
- A change to the package should leave the verdict on the sample scripts unchanged unless a rule is meant to change; compare the full output before and after.

## Working agreements

- Prefer simple over clever, the same principle the product enforces. Choose the option that is easiest to read and to reproduce.
- Every Python function is at most 8 in cyclomatic complexity (Repository decision 003). `python3 tools/complexity.py` lists any over the limit, and the ratchet test `tools/test_complexity.py` fails on one (the baseline `tools/complexity-baseline.json` is empty). For a behaviour-preserving refactor use `tools/refactor_loop.py` and `tools/refactor_check.py`: the verdicts must stay byte-identical.
- A release is one command per flavour, `make ship-release VERSION=X.Y.Z` (Repository decision 002; `FLAGS="--first"` for a first release). It stops before the tag on any failure. `tools/test_drift.py` fails when the copies of the release tools drift apart (Python's is a rewrite, so only its function names are compared). The test workflows do not run coverage; the release gate (`make py-release`) does, and the Compose, Dockerfile and Python release workflows run it again. Coverage is measured by `covtrace`, kept in https://github.com/JonBelinfante/python_code_coverage_check and vendored in `vendor/python_code_coverage_check/` (Repository decision 004): change it in its repository, commit there, and run `tools/vendor_covtrace.py`; `tools/test_vendored.py` checks the copy against `SOURCE`. The Bash coverage run shares the test classes among workers, balanced by `bash/tools/class_seconds.json`; it logs each class with a UTC time, its duration and the load, and ends with a table of how each worker spent the run. A new slow test class should be split so the workers can share it, and the timings table refreshed with `--record`.
- Give a recommendation with a short reason, not an option survey, when a decision is needed. Ask the user only for choices that are genuinely theirs: what "compliant" means (a rule text or its behaviour), the principle set, scope.
- A change to a rule's text or behaviour needs Jon's approval and a changelog entry (Bash decision 010). Tests-only additions that match the text do not.
- Keep design notes short and in the repo (for example `bash/docs/decisions/NNN-title.md`), one decision per file.
- Pin every dependency. There are none at runtime; the checker uses the Python standard library only.
- Do not add configuration knobs, rule switches or escape hatches. If a rule is wrong, the fix is a tool release (PRD section 12), not a setting.
- The Compose flavour is independent of the Bash flavour (`docker-compose/docs/decisions/001-independent-of-bash.md`). It has its own copy of any module it needs and never imports `bashcheck`. Do not change anything under `bash/` for the Compose work.
- Do not commit until Jon asks. One exception: when building a flavour with the agents in `docs/agents/`, the orchestrating session may make checkpoint commits on the local branch `build/<flavour>`, never pushed and never on `main` (Jon, 16 December 2026). Do not recreate an archive or legacy folder; history is in `bash/CHANGELOG.md` and the decision notes.
- Use British English in docs and user-facing text, matching the PRD.

## Standing rules for the Dockerfile flavour

- **Embedded shell.** A `RUN` may hold only simple shell: at most five commands chained with `&&`, and no `if`, `for`, `while`, `case`, functions, here-documents, `eval`, `sudo` or `cd`. A pipe into a shell (`sh`, `bash`, `eval`) is never allowed, and a pipe is allowed only under `pipefail` (PRD v1.6, Dockerfile decision 002). Anything more is a script held outside the Dockerfile and copied in with `COPY`; the Bash checker judges that script as a separate file the caller chooses, and the Dockerfile rules judge only the *call* to it (absolute path, exec bit set by `COPY --chmod` or a prior `RUN chmod`, no `sh -c` wrapper). The Dockerfile checker never imports or runs `bashcheck`.
- **Dialect.** BuildKit syntax (`# syntax=`, heredocs, `RUN --mount`) is parsed, and only what the standard names is judged.
- **Scope of a run.** One named file at a time, chosen by the caller. A `.dockerignore` rule would be a cross-file check, so it is a later version.
- **Targets.** The rule set is selectable by target, and the caller chooses the profile. Windows images are out of scope for version 1 (Jon, 29 November 2026): a Windows file fails STRUCT-007 as unsupported. A Windows profile stays on the plan for a future release (Jon, 7 December 2026), and the STRUCT-007 text and the Dockerfile design say so.

## Gaps to close (7 December 2026)

- **No guard against new findings.** Only `python/` has a test that fails on a new Python-standard finding (`python/tests/test_own_standard.py`). Nothing stops one in the other folders.
- **Python validation.** Validation on real public files (D-2) waits for Jon.
- **Local tidy-up.** The worktrees `../checker-wt-trials` and `../checker-wt-sec011` and their merged branches can be removed.

## Open items

The open items below are deferred, not planned or out of scope by Jon's decision of 29 November 2026: see `docs/decisions/005-version-1-0-0.md`, which also lists what was accepted. Nothing here blocks version 1.0.0.

- **Bash.** `release.yml` creates the Release itself, with the same title and `LICENSE` and `NOTICE` attachments as `release.py`, when none exists. That path passed a test run on 29 November 2026, and the change that aligned the title and attachments has not been run end to end.
- **Compose.** Other platforms and Python versions (test strategy, section 13).
- **Dockerfile.** Validation on real public Dockerfiles (P10-2, with the source URL, commit and licence recorded beside each; Jon has none at the moment).
- **Coverage tool.** A Claude plugin that runs `covtrace`, built in its own repository.
- **Publication.** The repository is public under the Apache License 2.0 (`LICENSE`, `NOTICE`, `CITATION.cff`). Feedback and suggestions are welcome as issues and in Discussions; changes are not accepted (`CONTRIBUTING.md`), though anyone may clone and fork. `main` is protected against force pushes and deletion, and a repository rule ("Release tags are fixed") stops release tags being updated or deleted; there is an issue form for a concern about a rule, and Discussions is on. Before a release, scan with `gitleaks git --no-banner .`: the four planted fake tokens of the Dockerfile corpus are listed in `.gitleaksignore`. The clean-runner rebuild of each release can be run on demand: `gh workflow run release.yml -f tag=v1.0.0` (`docker-compose-release.yml`, `dockerfile-release.yml` and `python-release.yml` likewise).
- **Further flavours.** Java, only when Jon asks. Python is released (above).
- Later releases follow `docs/releasing.md` and are made only when Jon asks. Work only on the flavour asked for; a change to `bash/` is not part of work on Compose or Dockerfile.

## Definition of done

Python has no definition-of-done document yet; its delivery plan records its status.

- **Every flavour.** AC1 to AC4, AC6 to AC11, AC13, AC15, AC17 and AC18 hold, each backed by an automated test or a documented verification. AC9 applies because the verdict contract is shared. AC12 applies because the input is never run, built or interpolated, and a test proves that inputs with side effects are inert. The gates are the full suite, line and branch coverage at 100 per cent (`make py-branch`), the comfort corpus with no findings, a reproducible build, and the determinism, encoding, unparseable-input, hostile-input and no-side-effect tests; `make py-release` runs them. README, CHANGELOG, root README and this file are current.
- **Bash.** AC1 to AC18. AC16 (the plugin) is built, installed, run live and compared byte for byte with a plain hook. AC18 (a changelog entry for every golden change) is checked in CI for every flavour (`tools/changelog_check.py`, `changelog-check.yml`).
- **Compose and Dockerfile.** AC5, AC14, AC16 and AC22 do not apply (no configuration, no Bash standard); AC8 is kept by Compose decision 004 and Dockerfile decision 004. The requirement-to-test table is in each flavour's test strategy.
