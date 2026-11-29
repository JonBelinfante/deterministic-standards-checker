# CLAUDE.md

> **Decision numbers are per flavour.** Repository-wide decisions, on continuous integration (CI) and security, are in `docs/decisions/` ("Repository decision N"). "Bash decision N" is in `bash/docs/decisions/`; "Compose decision N" is in `docker-compose/docs/decisions/`. Release tags differ too: Bash `vX.Y.Z`, Compose `compose-vX.Y.Z`, Dockerfile `dockerfile-vX.Y.Z`.

> **Starting a session, or resuming after the conversation was compacted?** Read this file, then [bash/README.md](bash/README.md) (how to use, develop and extend the checker). Decisions already taken are in `bash/docs/decisions/`.

## What this is

A local, deterministic checker judges whether code is **written to a house standard**. It is grounded in the eight principles of the [constitution](docs/deterministic-standards-constitution.md). It never runs code and never judges whether code works. The requirements are in the [Product Requirements Document (PRD)](docs/prd-deterministic-standards-checker.md). Version 1.6 (21 November 2026) covers embedded shell in a Dockerfile. Version 1.3 was approved on 2026-11-10. The PRD was amended for fix advice, rule applicability, the accepted interpreter, the per-file time limit and the optional trail. The owner and approver is Jon Belinfante.

## Where we are (28 November 2026)

- **Bash flavour: built and released.** The Python package `bashcheck/` in `bash/` uses only the standard library (Bash decision 008). **Version 1.0.0, Bash standard version 8** is the latest release: `v1.0.0` (28 November 2026; no rule changed, the version marks the first stable release of all three checkers), on `v0.8.2` (28 November 2026), `v0.8.1` (27 November 2026) and `v0.8.0` (20 November 2026). Bash decision 025 states that names ending `_file`, `_path` or `_dir` are locations, not secrets, and it adds the new BSH-SEC-008. Release tools are Python since Bash decision 026 (`tools/release.py`, `tools/plugin_install.py`). Bash decision 027 sets the release gate and coverage (item 9: CI does not run coverage, `make py-release` does). Before it came `v0.7.1` (16 November 2026; plugin skill enhancement) and `v0.7.0` (15 November 2026, with the release pack of Bash decision 022; Bash decision 024 is the traceable run log). There is no 0.6.0. There are 170 rules in 29 families, one class each, and all are implemented. Earlier releases are `v0.5.0` (14 November 2026, Bash standard version 6, with the release pack of Bash decision 022), `v0.4.1`, `v0.4.0`, `v0.3.0` and `v0.2.0`. The baseline is Bash 5.0 (Bash decision 020), and the constitution is version 1.
- **Proved.** 1,307 clauses, each with a passing and a failing golden sample. 1,560 tests, with 100 per cent line and branch coverage of `bashcheck/` (3,021 arcs, 8,073 lines). Five complete reference scripts and the `runtime.sh` library in `bash/testdata/comfort/` pass all 170 rules. The five scripts are small, medium and large, and four import `runtime.sh`. For 0.7.0, the portability corpus (33 checks) and a signal check passed on macOS, Bash 5.0.18, Debian 13 and Alpine 3.24 (15 November). CI (`.github/workflows/ci.yml`) runs the suite on Ubuntu and macOS with Python 3.9 and 3.13. It installs shfmt 3.14.1, Bash 5 and, on Ubuntu, a German locale, so no test is skipped there. `release.yml` installs the same tools, rebuilds each release on a clean runner and compares the checksum. `v0.7.0` was checked this way: the published checksum, the rebuilt one and the one in the installed plugin are the same. The 3.10 to 3.12 runs of Bash decision 013 were made on 12 November and not repeated.
- **Docker Compose flavour: built and released.** Latest `compose-v1.0.0` (28 November 2026) on `compose-v0.1.3` (28 November 2026; internal refactor and release tooling only), `compose-v0.1.2` (27 November 2026; no value is printed back in a finding, and the release ships the licence), `compose-v0.1.1` (20 November 2026; plugin skills and release tooling) and `compose-v0.1.0` (the checker with secrets management, Compose decision 014). Standard version 1, 43 rules in 9 families, 429 tests, 100 per cent line and branch coverage, the single file `composecheck.pyz`, the CI workflows `docker-compose-test.yml` and `docker-compose-release.yml`, and the Claude plugin `compose-standard`. Independent of Bash (Compose decision 001). The documents are these. `docker-compose/docs/compose-standard.md` was approved by Jon on 28 November 2026 (the `compose-v1.0.0` release still carries the earlier "not yet approved" line; the next release carries the approved text). `docker-compose/docs/design/compose-checker-solution-design.md` is the design, and section 10 gives where the build differs. `docker-compose/docs/design/compose-checker-test-strategy.md` is the test strategy. Section 9 gives the requirement status, and the 219 clauses are in `docker-compose/tools/clauses/`. `docker-compose/docs/design/compose-checker-delivery-plan.md` gives the phases and commits in section 6. Compose decisions 001 to 015 are in `docker-compose/docs/decisions/`, and all are agreed. Decision 013 amends 007 and 010: the env file is found beside each file. Decision 015 covers the release tools. `docker-compose/docs/releasing.md` and `docker-compose/README.md` (use and develop) complete the list.
- **What the standard is, in short.** Versions 3 to 7 cover these points. Bash decision 018 sets function names. Bash decision 020 sets the Bash 5.0 baseline and millisecond log time. Bash decision 021 sets library imports to one `source` line in three forms (LIB-001, LIB-002). The standard's own functions are held once, in a reserved library `runtime.sh`. Medium and large scripts import it only as `source "${SCRIPT_DIR}runtime.sh"`, and small scripts keep their own copies. Libraries that call libraries use `# Depends:`. In large scripts, `start_run_log` comes first and `require_commands` comes after the argument loop. Clean-up removes temporary directories. Bash decision 023 narrows BAN-013 (LIB-003 to LIB-005). In version 7 (Bash decision 024), the run log of a medium or large script is a private `SCRIPT-UTCSTAMP-PID.log` file (`start_run_log "$@"`). Its first lines record the process, user, host, directory, script path and option names, never values. `end_run_log` removes the temporary paths, writes the last line and prints `log: PATH`. `trap_signals` ends the log with the true status on SIGTERM, SIGINT and SIGHUP (OBS-008). `bash/tools/use_runtime.py` converts scripts that carry the blocks, and `--refresh` brings an earlier version up to date. Also built: the parser split, a nesting limit of 64 (016) and a time limit of 5 seconds per file (015). Also built: the optional per-rule trail `--trail FILE` (017). Also built: the Claude plugin (019), in `bash/plugin/`, with the checker built into it and pinned by digest. It is built with `make plugin-build` and installed with `make plugin-install`. Release tools: `bash/tools/release.sh`, `bash/tools/plugin-installer.sh`, `bash/tools/bump_version.py` and the release pack (022).
- **Reviewed.** The owner has reviewed every rule's clause list (eight rounds; the behaviour it settled is in the baseline of `bash/CHANGELOG.md`). All code-quality proposals are done (`bash/docs/design/code-quality-review.md`). The owner accepted Bash decision 023 on 14 November (a change request reviewed against the constitution and the PRD; neither changed).
- **Not done (Bash).** The Claude plugin (AC16) is built and installed on the owner's machine, and it was reloaded after the 0.8.0 install on 20 November. It was run live on 13 and 14 November: the skill loads, the installed `check.py` conforms a reference script, and the hook delivered findings to the model. The byte comparison with a plain pre-commit hook is not done. The path of `release.yml` that creates a Release itself is unproven. Git Bash is covered by reasoning, which the owner accepted.
- **Dockerfile flavour, built and released.** Latest `dockerfile-v1.0.0` (28 November 2026) on `dockerfile-v0.1.1` (28 November 2026; internal refactor and release tooling only), `dockerfile-v0.1.0` (27 November 2026). Phase D is done except P10-2. Phases A, B and C are approved. The checker `dockerfilecheck/` in `docker/` uses only the standard library. It has the parser, the shared facts, all 52 rules in fifteen families, the verdict and the command line. It has 479 tests and 223 clauses, each with a passing and a failing sample, and 100 per cent line and branch coverage. The four reference Dockerfiles are in `testdata/comfort/`. The 132 sample Dockerfiles serve as an oracle (`corpus/expected.json`). The single file is `dockerfilecheck.pyz`, and the CI workflows are `dockerfile-test.yml` and `dockerfile-release.yml`. The release tools are set out in Dockerfile decision 007. The Claude plugin `dockerfile-standard` is built (decision 008; not yet installed or run live). The `docker buildx build --check` cross-check is done (`docker/docs/design/dockerfile-checker-docker-cross-check.md`). The Bash check of the corpus scripts is `make py-scripts` (P10-4). Not done: validation on real public Dockerfiles (P10-2; Jon has none at the moment). Documents: `docker/README.md`, `docker/docs/dockerfile-standard.md`, `docker/docs/design/dockerfile-checker-*.md` (delivery plan section 6 is the status), decisions 001 to 008.
- **Record keeping.** AC14 (the checker meets its own standard) is recorded as not applicable: Python is outside the Bash standard. Each requirement is mapped to its test in `bash/docs/design/bash-checker-test-strategy.md`. AC14 is also not applicable to Docker Compose (the compose spec is not a shell standard).

## Repository layout

```
CLAUDE.md, README.md        project instructions and the introduction
docs/                       shared by every flavour: the PRD, the constitution, the product brief, the proposal
tools/                      repeated work as Python tools (edit_text.py, t.py, ship.py): see tools/README.md
vendor/                     a pinned copy of covtrace, the coverage tool kept in its own repository (Repository decision 004)
bash/                       the Bash flavour
  bashcheck/                the product: parser, rules, orchestrator, verdict, command line; data/rules.json
  tests/                    unit, golden, determinism, safety, architecture and portability tests
  testdata/                 golden/BSH-<ID>/{pass,fail}/ samples and clauses.txt; comfort/ reference scripts
  plugin/                   source of the Claude plugin (skills, hook, check.py wrapper); built by tools/build_plugin.py
  tools/                    standard generator, clause tools, snapshots, single-file build, plugin build, release.py, plugin_install.py
  docs/                     the standard, design notes, decisions (one short note per choice)
  Makefile, CHANGELOG.md
docker-compose/                     the Docker Compose flavour (built and released, latest compose-v1.0.0; see docker-compose/README.md)
  docs/                     design, decisions, test strategy
  testdata/                 golden samples; comfort/ reference Compose files
docker/                 the Dockerfile flavour (built and released, latest `dockerfile-v1.0.0`: the corpus of 132 files in `docker/corpus/`, the standard and design documents in `docker/docs/`, `dockerfilecheck/` and `tools/`; see "Dockerfile flavour: the plan")
```

Most commands are run from `bash/`. Docker Compose commands are run from `docker-compose/` (see `docker-compose/README.md`); the same targets exist there (`make py-test`, `py-coverage`, `py-branch`, `py-run`, `py-build`, `plugin-build`, `plugin-install`, `bump`, `versions`, `release`, `py-release` for the whole test pyramid) and run `python3 -m composecheck check --root DIR --env-file FILE FILE...`.

## Commands

```
python3 -m bashcheck check --root DIR FILE...     run the checker
make py-test      every test (about 30 seconds); run before calling any step done
make py-test-log  the same with each test named; output also kept in bash/logs/py-test-<UTC time>.log (not in git)
make py-run       check the reference scripts; must report no findings
make py-branch    line and branch coverage in one traced run, by the vendored covtrace (Bash: about 3 minutes, it was 12 to 20, in 4 worker processes, `JOBS=1` for one, `RECORD=--record` to refresh bash/tools/class_seconds.json; Compose and Dockerfile: seconds, and make py-coverage is lines only)
make py-docs      rewrite the rule tables of the standard from bashcheck/data/rules.json
make py-build     dist/bashcheck.pyz and its checksum
make plugin-build dist/plugin/, the Claude plugin with the checker built in (make plugin-install: into $HOME)
make release TAG=vX.Y.Z [DRY=--dry-run]   check, test, build, tag and publish a release (tools/release.py; gh logged in)
make bump VERSION=X.Y.Z   raise the version in every place, roll the CHANGELOG, write docs/releases/X.Y.Z.md (no commit); make versions checks (docs/releasing.md)
make plugin-install   build the plugin, add the marketplace, install it, and verify it (tools/plugin_install.py; claude on PATH)
python3 -B -m tools.use_runtime [--refresh] FILE...   convert scripts that carry the standard's blocks to import runtime.sh, or bring older blocks up to date (Bash decisions 023, 024; judges nothing)
python3 -B -m tools.make_clauses       rebuild testdata/golden/*/clauses.txt from tools/clauses/
python3 -B -m tools.clause_report      regenerate bash/docs/design/clause-coverage.md
python3 -B -m tools.snapshot           refresh the snapshots (read the diff)
```

**Use `tools/` first** for repeated work instead of writing it again. The tools are `tools/edit_text.py` (exact text replacement that refuses when ambiguous), `tools/t.py bash|docker-compose [--coverage]` (tests, failures only) and `tools/ship.py -m TITLE [--all] [--merge]` (commit, push, open a pull request (PR), wait for checks, merge). The index is `tools/README.md`.

Run modules as `python3 -B -m ...`. Keep the repository on a local disk. In a cloud-synced folder, the suite ran about ten times slower, and a stale sync once broke it.

## How the code is organised (Bash flavour)

- The design is [bash/docs/design/bash-checker-solution-design.md](bash/docs/design/bash-checker-solution-design.md); the test strategy is [bash/docs/design/bash-checker-test-strategy.md](bash/docs/design/bash-checker-test-strategy.md). Read it before changing the code.
- One class per rule in `bashcheck/rules/<family>.py` (`Rule`, `TreeRule` or `CommandRule`). The orchestrator, verdict, command line and parser are separate modules with one job each. `tests/test_architecture.py` enforces what may import what.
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
- A release is one command per flavour, `make ship-release VERSION=X.Y.Z` (Repository decision 002; `FIRST=1` for a first release). It stops before the tag on any failure. `tools/test_drift.py` fails when the three copies of the release tools drift apart. CI does not run coverage; the release gate (`make py-release`) does. Coverage is measured by `covtrace`, kept in https://github.com/JonBelinfante/python_code_coverage_check and vendored in `vendor/python_code_coverage_check/` (Repository decision 004): change it in its repository, commit there, and run `tools/vendor_covtrace.py`; `tools/test_vendored.py` checks the copy against `SOURCE`. The Bash coverage run shares the test classes among workers, balanced by `bash/tools/class_seconds.json`; it logs each class with a UTC time, its duration and the load, and ends with a table of how each worker spent the run. A new slow test class should be split so the workers can share it, and the timings table refreshed with `--record`.
- Give a recommendation with a short reason, not an option survey, when a decision is needed. Ask the user only for choices that are genuinely theirs: what "compliant" means (a rule text or its behaviour), the principle set, scope.
- A change to a rule's text or behaviour needs Jon's approval and a changelog entry (Bash decision 010). Tests-only additions that match the text do not.
- Keep design notes short and in the repo (for example `bash/docs/decisions/NNN-title.md`), one decision per file.
- Pin every dependency. There are none at runtime; the checker uses the Python standard library only.
- Do not add configuration knobs, rule switches or escape hatches. If a rule is wrong, the fix is a tool release (PRD section 12), not a setting.
- The Compose flavour is independent of the Bash flavour (`docker-compose/docs/decisions/001-independent-of-bash.md`). It has its own copy of any module it needs and never imports `bashcheck`. Do not change anything under `bash/` for the Compose work.
- Do not commit until Jon asks. Do not recreate an archive or legacy folder; history is in `bash/CHANGELOG.md` and the decision notes.
- Use British English in docs and user-facing text, matching the PRD.

## What comes next

- **Publication (not started).** The checkers are open source under the Apache License 2.0 (`LICENSE`, `NOTICE`). The source is to be public, so the repository must be made public, which is Jon's step, after a check of its history for secrets and personal details (`docs/releasing.md`). Nothing is published or committed until Jon asks.
0. **Docker Compose flavour.** Released (`compose-v1.0.0`). Later releases: `docker-compose/docs/releasing.md` (`make bump`, `make release`), only when Jon asks. Coverage: lines and branches at 100 per cent (`make py-coverage`, `make py-branch`). Work only on the Compose flavour when asked for it; do not change anything under `bash/`. Still open: the plugin installed on a machine and run live, and other platforms and Python versions (test strategy, section 13).
1. **Bash open items.** The clean-runner rebuild of `v1.0.0` (`release.yml`, run 46188856040) did not start because GitHub refused the job for a billing hold; the checksum was compared by a local rebuild instead, and the run is to be re-run once billing is fixed (`gh run rerun`). Byte comparison of the plugin route with a plain pre-commit hook on the corpus; the path of `release.yml` that creates a Release itself is unproven; Git Bash is covered by reasoning.
2. **Dockerfile flavour (built, released, latest `dockerfile-v1.0.0`).** Phases A to C are approved. Phase D is done except P10-2 (validation on real public Dockerfiles). The corpus has 132 Dockerfiles in `docker/corpus/` on branch `feature/dockerfile-corpus`: 43 good, poor and edge cases, 69 single-defect failures, 12 near-misses and 8 legacy-style files. The manifest is `docker/corpus/FAILURES.md`. Real public Dockerfiles are a validation step after the build. Phase B: Jon approved the Dockerfile standard (`docker/docs/dockerfile-standard.md`, version 1, 52 rules over fifteen rule families, in the Compose standard's format) on 21 November 2026. Dockerfile decision 001 holds the decisions behind it. Phase C: Jon approved `docker/docs/design/dockerfile-checker-{solution-design,test-strategy,delivery-plan}.md` and Dockerfile decisions 002 to 006 on 21 November 2026. Decision 002 amended the PRD to v1.6: embedded shell is judged by the Dockerfile standard's own simple-shell rules, and a pipe is allowed only under `pipefail`. Work in the strict order of phases A to D below. A phase is finished only when Jon has approved its deliverables in writing; do not start the next phase before that. Python and Java are further flavours, only when asked.
3. **Windows (Git Bash) portability.** Run `tests/portability/run-corpus.sh` on Git Bash if a Windows machine becomes available.

## Dockerfile flavour: the plan (strict order)

The Dockerfile checker judges whether a `Dockerfile` is **written to a house standard**, as the Bash and Compose checkers do for their inputs. It never builds an image, never runs `docker`, and never judges whether the image works. The constraints in "Non-negotiable constraints" apply unchanged; the shared verdict contract (item 8) is the same. The old idea of reusing the Bash rule library for embedded shell is replaced by the decision under "Open decisions" (item 1).

**Naming (agreed pattern, confirm in phase C).** The folder is `docker/`. The Compose flavour is in `docker-compose/`, renamed from `docker/` on 21 November 2026 to free the name. The package is `dockerfilecheck`, and rule IDs are `DKF-<FAMILY>-<NNN>`. The single file is `dockerfilecheck.pyz`, and tags are `dockerfile-vX.Y.Z`. Decisions go in `docker/docs/decisions/` ("Dockerfile decision N"). The CI workflows are `dockerfile-test.yml` and `dockerfile-release.yml`, and the Claude plugin is `dockerfile-standard`. The flavour is independent of Bash and Compose, and a decision like Compose decision 001 is written in phase C. It has its own copy of any module it needs, and it never imports `bashcheck` or `composecheck`. Do not change anything under `bash/` or `docker-compose/` for this work.

### Phase A. The corpus of sample Dockerfiles

Goal: a set of real and realistic Dockerfiles to define the standard against, before any rule is written.

- Collect a spread, not a pile. Cover three size classes: small (single stage, a few instructions), medium (multi-stage build, a non-root user, a healthcheck) and large (several stages, build arguments, many `RUN` steps, `COPY --from`, heredocs). Also cover several languages and base images (a compiled language, a scripting language, a static site, a database image). Include deliberately poor files (`latest` tags, `ADD` of a URL, `curl | sh`, root user, secrets in `ARG` or `ENV`, no `.dockerignore`) so the rules have something to catch.
- Sources: authored for the corpus (Jon has no sample files). Real public Dockerfiles, with source URL, commit and licence recorded beside each, are a **validation step after the build**, not an input to the rules (Jon, 21 November 2026). Do not generate sets of whole files (Testing standards): a file is added only when it is real or Jon asks for it.
- Keep them in `docker/corpus/`. Add a `SOURCES.md` index with the file, origin, licence, size class, what it is good for and its known problems. Add also a `NOTES.md` of observed patterns. It records the instructions used and the constructs that are hard to parse: line continuations, heredocs, parser directives, `ONBUILD`, `SHELL` and variable expansion in `FROM`. It also records what the Bash rules would say about the embedded shell.
- Exit criteria (Jon approves): at least 30 files across the size classes. Every file is indexed, and the patterns found are listed in `NOTES.md`.

### Phase B. The Dockerfile standard

Goal: the rules, written as a standard in the same form as the Bash and Compose standards.

- `docker/docs/dockerfile-standard.md`: version 1, "what every Dockerfile must do" on one page, families of rules, each rule with an ID, a principle link (P1 to P8), the text, the reason and the fix, worked PASS and FAIL examples, and a version history. Write the rule table in `data/rules.json` form from the start so it can be generated (`make py-docs`).
- Draw the rules from the corpus, one rule per observed problem. Do not draw them from a general list of best practice. The expected families are provisional, to be checked against the corpus:
  - structure and parser directives.
  - base images (pinned tag or digest, no `latest`, no mutable tags).
  - stages and ordering.
  - `COPY` and `ADD`.
  - `RUN` hygiene (package lists, cache cleanup, one concern per layer, no `curl | sh`).
  - users and privileges (non-root, explicit `USER`).
  - secrets (no secret in `ARG`, `ENV` or a layer; build secrets by mount).
  - `ENV` and `ARG`.
  - `HEALTHCHECK`.
  - `ENTRYPOINT` and `CMD` (exec form).
  - `EXPOSE`.
  - labels.
  - layout, naming and comments.
- Each rule must be mechanical and decidable from the file alone (no cross-file checks, no network, no registry lookups). A rule that needs a judgement is either dropped or reduced to the part that can be decided, with the reduction stated in its text.
- Exit criteria (Jon approves). Every rule text is agreed. The corpus is run through the rules on paper, showing which file breaks which rule. No rule contradicts the constitution or the PRD. A rule's text or behaviour changes only with Jon's approval and a changelog entry.

### Phase C. Solution design and test strategy

Goal: the design and the test plan, in line with the patterns already set, before code.

- `docker/docs/design/dockerfile-checker-solution-design.md`: same sections as the Compose design (goal, decisions, scope, modular design with the component table and the layering of shared facts, the rule interface and class shape, the flow for one file, the verdict, exit codes and failure modes, determinism, hostile and large input, open points). The component structure is the one in use: parser (here a Dockerfile instruction parser with line continuations, heredocs and parser directives), source and encoding handling, catalogue (`rules.json`), orchestrator, rules (one class per rule, registry), verdict, command line, deadline, single-file build, plugin. `tests/test_architecture.py` enforces what may import what.
- `docker/docs/design/dockerfile-checker-test-strategy.md` uses the same form as the Compose strategy. It covers the test pyramid (unit, golden per clause, determinism, safety, system and release gate). It has the requirement-to-test table (AC1 to AC22, with the ones that do not apply stated). It sets out the golden-sample layout (`testdata/golden/DKF-<ID>/{pass,fail}/`) and the comfort corpus of reference Dockerfiles that must pass every rule. It also covers 100 per cent line and branch coverage and the CI gaps.
- `docker/docs/design/dockerfile-checker-delivery-plan.md`: phases and tasks, one commit and push per phase.
- **Rule applicability by target (Jon, 21 November 2026).** Version 1 judges Linux images only. A Windows profile (`dockerfile-windows`, for example .NET Framework on `servercore`/IIS, with its own rules and corpus) is planned. The design must therefore make the rule set selectable by target, as Bash does with tiers. The caller chooses the profile explicitly. A Windows file under the Linux profile is reported as unsupported (STRUCT-007), not as wrong.
- Decisions, one note each, all agreed by Jon before phase D. They cover these points:
  - independence from Bash and Compose.
  - no configuration, as Compose decision 004.
  - how embedded shell in `RUN` is judged. It is decided that simple shell goes inline under Dockerfile rules, and complex shell goes in scripts outside the Dockerfile, checked by the Bash checker (see "Open decisions").
  - the parser's supported subset, and what is reported rather than resolved: variable expansion, heredocs, `ONBUILD` and `SHELL`.
  - the verdict header for this flavour.
- Exit criteria (Jon approves): design, test strategy and delivery plan agreed; each requirement of the PRD mapped to a test or marked not applicable with a reason.

### Phase D. Build the solution and its tests

Goal: the checker, built to the design, with the same module structure as Bash and Compose.

- Order of work follows the delivery plan:
  1. parser.
  2. source and verdict.
  3. orchestrator and command line.
  4. catalogue and registry.
  5. rules, family by family.
  6. golden samples and clause tables for every rule (`tools/clauses/`, `make py-clauses`).
  7. comfort corpus and snapshot.
  8. single-file build and release check.
  9. plugin.
  10. CI workflows.
  11. release tooling as Compose decision 015 (`bump_version`, `release_pack`, `release`, `plugin_install`).
- Every rule is done only with a class, a catalogue entry, golden cases (pass and fail, one pair per clause) and a test class. A change to any golden result needs a changelog entry.
- Before any step is called done, these gates must pass. Run the full suite. Line and branch coverage must be 100 per cent. The comfort corpus must report no findings. The build must be reproducible. The determinism, encoding, unparseable-input, hostile-input and no-side-effect tests must pass. Use `tools/t.py dockerfile` (add the flavour to it in this phase) and `make py-release`.
- Commit and push once per delivery-plan phase on a feature branch; squash into `main` through a pull request (`tools/ship.py`). Tag and release (`dockerfile-vX.Y.Z`) only when Jon asks.
- Exit criteria: the Definition of done (Dockerfile flavour) below.

### Open decisions (Jon's to take)

1. **Embedded shell. DECIDED by Jon, 21 November 2026.** A `RUN` may hold only simple shell. The Dockerfile standard states the rules for it itself, for example: one concern per `RUN`, `&&` chains of a stated length, no `curl | sh`, no pipes into a shell, package-manager hygiene and no `eval`. Phase B sets the exact limits from the corpus. Anything with complexity (branches, loops, functions, variables built up, more than the limit of commands) is not written inside the Dockerfile. Such work goes into a script held outside the Dockerfile and copied in with `COPY`. The script is **checked by the Bash checker** (`bashcheck`, the Bash standard), and the Dockerfile only executes it (`RUN /scripts/setup.sh`). The Dockerfile rules therefore (a) judge simple inline shell with Dockerfile-specific rules, (b) report a `RUN` that exceeds the simple limits and say to move it to a script, and (c) judge the *call* to a script (absolute path, exec bit set by `COPY --chmod` or a prior `RUN chmod`, no `sh -c` wrapper), never its contents. The Dockerfile checker does **not** import or run `bashcheck`, because the flavours stay independent (Compose decision 001 pattern). The script is checked by running the Bash checker on it as a separate file, which the caller chooses (rule 9). Phase B writes "simple" into the standard. **Starting limit APPROVED by Jon, 21 November 2026:** a `RUN` may chain up to five commands with `&&` and may not use `if`, `for`, `while`, `case`, functions, here-documents or `eval`. A pipe into a shell (`sh`, `bash`, `eval`) is never allowed; a pipe into `sha256sum` and similar is allowed. Anything beyond that is a script.
2. **Dockerfile dialects.** Plain Dockerfile syntax only, or also BuildKit syntax (`# syntax=`, heredocs, `RUN --mount`)? Recommendation: parse BuildKit syntax (it is in the corpus) and judge only what the standard names.
3. **Files other than `Dockerfile`.** Should `.dockerignore` and `*.Dockerfile` naming be in scope for version 1, or later? Recommendation: judge one named file at a time, as the caller chooses (rule 9). A `.dockerignore` rule is a later version because it is a cross-file check.

## Definition of done (Dockerfile flavour)

All of AC1 to AC4, AC6 to AC11, AC13, AC15, AC17 and AC18 hold. Each is backed by an automated test or a documented verification. AC9 applies because the verdict contract is shared. AC12 applies because the Dockerfile is never built or run, and a test proves that inputs with side effects are inert. AC5, AC14, AC16 and AC22 follow the Compose pattern (state each as applicable or not in the test strategy). Phases A to C are approved by Jon. Phase D passes its gates. Documents (README, CHANGELOG, root README and this file) are current.

## Definition of done (Bash release)

All of AC1–AC18 hold and each is backed by an automated test or a documented verification (`bash/docs/design/bash-checker-test-strategy.md`, section 6). AC14 is recorded as not applicable. What remains is AC16 (the plugin is built and installed; the hook and the byte comparison with a pre-commit hook remain) and the release steps above. AC18 (a changelog entry for every golden change) is kept by discipline, not by a test.

## Definition of done (Docker Compose flavour)

All of AC1–AC4, AC6–AC11, AC13, AC15, AC17–AC18 must hold and each be backed by an automated test or documented verification. AC9 and AC12 apply (the verdict contract is shared; Docker interpolates the input, so AC12 needs a test). AC15 and AC17 hold with no PRD change (the deliverable needs only the interpreter). AC5, AC14, AC16, AC22 do not apply; AC8 is kept by Compose decision 004 (no configuration). The test strategy document `docker-compose/docs/design/compose-checker-test-strategy.md` maps each requirement to its test (section 9).
