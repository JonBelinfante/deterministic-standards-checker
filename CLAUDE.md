# CLAUDE.md

> **Decision numbers are per flavour.** "Bash decision N" is in `bash/docs/decisions/`; "Compose decision N" is in `docker/docs/decisions/`. Release tags differ too: Bash `vX.Y.Z`, Compose `compose-vX.Y.Z`.

> **Starting a session, or resuming after the conversation was compacted?** Read this file, then [bash/README.md](bash/README.md) (how to use, develop and extend the checker). Decisions already taken are in `bash/docs/decisions/`.

## What this is

A local, deterministic checker that judges whether code is **written to a house standard**, grounded in the eight principles of the [constitution](docs/deterministic-standards-constitution.md). It never runs code and never judges whether code works. The requirements are the [PRD](docs/prd-deterministic-standards-checker.md) (v1.5; v1.3 approved 2026-11-10; amended for fix advice, rule applicability, the accepted interpreter, the per-file time limit and the optional trail). The owner and approver is Jon Belinfante.

## Where we are (20 November 2026)

- **Bash flavour: built and released.** Python package `bashcheck/` in `bash/`, standard library only (Bash decision 008). **Version 0.8.0, Bash standard version 8** is the latest release: `v0.8.0` (20 November 2026; Bash decision 025: names ending `_file`, `_path` or `_dir` are locations, not secrets, and the new BSH-SEC-008). Release tools are Python since Bash decision 026 (`tools/release.py`, `tools/plugin_install.py`; after `v0.8.0`, unreleased). Before it: `v0.7.1` (16 November 2026; plugin skill enhancement), `v0.7.0` (15 November 2026, with the release pack of Bash decision 022; Bash decision 024: the traceable run log; there is no 0.6.0). 170 rules in 29 families, one class each, all implemented. Earlier releases: `v0.5.0` (14 November 2026, Bash standard version 6, with the release pack of Bash decision 022), `v0.4.1`, `v0.4.0`, `v0.3.0` and `v0.2.0`. Baseline Bash 5.0 (Bash decision 020), constitution version 1.
- **Proved.** 1,304 clauses, each with a passing and a failing golden sample. 1,441 tests. Five complete reference scripts and the `runtime.sh` library in `bash/testdata/comfort/` (small, medium and large; four import `runtime.sh`) pass all 170 rules. The portability corpus (33 checks) and a signal check passed for 0.7.0 on macOS, Bash 5.0.18, Debian 13 and Alpine 3.24 (15 November). CI (`.github/workflows/ci.yml`) runs the suite on Ubuntu and macOS with Python 3.9 and 3.13, with shfmt 3.14.1, Bash 5 and (Ubuntu) a German locale installed, so no test is skipped there; `release.yml` installs the same tools, rebuilds each release on a clean runner and compares the checksum. `v0.7.0` was checked this way: the published checksum, the rebuilt one and the one in the installed plugin are the same. The 3.10 to 3.12 runs of Bash decision 013 were made on 12 November and not repeated.
- **Docker Compose flavour: built and released.** Latest `compose-v0.1.1` (20 November 2026; plugin skills and release tooling) on `compose-v0.1.0` (the checker with secrets management, Compose decision 014). Standard version 1, 43 rules in 9 families, 418 tests, 100 per cent line and branch coverage, the single file `composecheck.pyz`, the CI workflows `docker-test.yml` and `docker-release.yml`, and the Claude plugin `compose-standard`. Independent of Bash (Compose decision 001). Documents: `docker/docs/compose-standard.md` (not yet approved); `docker/docs/design/compose-checker-solution-design.md` (design, and where the build differs, section 10); `docker/docs/design/compose-checker-test-strategy.md` (test strategy; requirement status in section 9; the 219 clauses in `docker/tools/clauses/`); `docker/docs/design/compose-checker-delivery-plan.md` (phases and commits, section 6); Compose decisions 001 to 015 in `docker/docs/decisions/` (all agreed; 013 amends 007 and 010: the env file is found beside each file; 015: the release tools); `docker/docs/releasing.md`; `docker/README.md` (use and develop).
- **What the standard is, in short.** Versions 3 to 7: function names (Bash decision 018); the Bash 5.0 baseline and millisecond log time (020); library imports by one `source` line in three forms (021: LIB-001, LIB-002); the standard's own functions held once in a reserved library `runtime.sh`, imported only as `source "${SCRIPT_DIR}runtime.sh"` by medium and large scripts, with small scripts keeping their own copies, `# Depends:` for libraries calling libraries, `start_run_log` first and `require_commands` after the argument loop in large scripts, temporary directories removed by clean-up, and a narrower BAN-013 (023: LIB-003 to LIB-005). Version 7 (024): the run log of a medium or large script is a private `SCRIPT-UTCSTAMP-PID.log` file (`start_run_log "$@"`) whose first lines record the process, user, host, directory, script path and option names (never values); `end_run_log` removes the temporary paths, writes the last line and prints `log: PATH`; `trap_signals` ends the log with the true status on SIGTERM, SIGINT and SIGHUP (OBS-008). `bash/tools/use_runtime.py` converts scripts that carry the blocks, and `--refresh` brings an earlier version up to date. Also built: the parser split, a nesting limit of 64 (016) and a time limit of 5 seconds per file (015), the optional per-rule trail `--trail FILE` (017), the Claude plugin (019: `bash/plugin/`, `make plugin-build`, `make plugin-install`, the checker built into it and pinned by digest), `bash/tools/release.sh`, `bash/tools/plugin-installer.sh`, `bash/tools/bump_version.py` and the release pack (022).
- **Reviewed.** The owner has reviewed every rule's clause list (eight rounds; the behaviour it settled is in the baseline of `bash/CHANGELOG.md`). All code-quality proposals are done (`bash/docs/design/code-quality-review.md`). The owner accepted Bash decision 023 on 14 November (a change request reviewed against the constitution and the PRD; neither changed).
- **Not done (Bash).** The Claude plugin (AC16) is built and installed on the owner's machine (reloaded after the 0.8.0 install, 20 November); it was run live on 13 and 14 November (the skill loads, the installed `check.py` conforms a reference script, the hook delivered findings to the model). The byte comparison with a plain pre-commit hook is not done. The path of `release.yml` that creates a Release itself is unproven. Git Bash is covered by reasoning, which the owner accepted.
- **Record keeping.** AC14 (the checker meets its own standard) is recorded as not applicable: Python is outside the Bash standard. Each requirement is mapped to its test in `bash/docs/design/bash-checker-test-strategy.md`. AC14 is also not applicable to Docker Compose (the compose spec is not a shell standard).

## Repository layout

```
CLAUDE.md, README.md        project instructions and the introduction
docs/                       shared by every flavour: the PRD, the constitution, the product brief, the proposal
tools/                      repeated work as Python tools (edit_text.py, t.py, ship.py): see tools/README.md
bash/                       the Bash flavour
  bashcheck/                the product: parser, rules, orchestrator, verdict, command line; data/rules.json
  tests/                    unit, golden, determinism, safety, architecture and portability tests
  testdata/                 golden/BSH-<ID>/{pass,fail}/ samples and clauses.txt; comfort/ reference scripts
  plugin/                   source of the Claude plugin (skills, hook, check.py wrapper); built by tools/build_plugin.py
  tools/                    standard generator, clause tools, snapshots, single-file build, plugin build, release.py, plugin_install.py
  docs/                     the standard, design notes, decisions (one short note per choice)
  Makefile, CHANGELOG.md
docker/                     the Docker Compose flavour (built and released, latest compose-v0.1.1; see docker/README.md)
  docs/                     design, decisions, test strategy
  testdata/                 golden samples; comfort/ reference Compose files
```

Most commands are run from `bash/`. Docker Compose commands are run from `docker/` (see `docker/README.md`); the same targets exist there (`make py-test`, `py-coverage`, `py-branch`, `py-run`, `py-build`, `plugin-build`, `plugin-install`, `bump`, `versions`, `release`, `py-release` for the whole test pyramid) and run `python3 -m composecheck check --root DIR --env-file FILE FILE...`.

## Commands

```
python3 -m bashcheck check --root DIR FILE...     run the checker
make py-test      every test (about 30 seconds); run before calling any step done
make py-test-log  the same with each test named; output also kept in bash/logs/py-test-<UTC time>.log (not in git)
make py-run       check the reference scripts; must report no findings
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

**Use `tools/` first** for repeated work instead of writing it again: `tools/edit_text.py` (exact text replacement that refuses when ambiguous), `tools/t.py bash|docker [--coverage]` (tests, failures only) and `tools/ship.py -m TITLE [--all] [--merge]` (commit, push, PR, wait for checks, merge); the index is `tools/README.md`.

Run modules as `python3 -B -m ...`. Keep the repository on a local disk: in a cloud-synced folder the suite ran about ten times slower and a stale sync once broke it.

## How the code is organised (Bash flavour)

- The design is [bash/docs/design/bash-checker-solution-design.md](bash/docs/design/bash-checker-solution-design.md); the test strategy is [bash/docs/design/bash-checker-test-strategy.md](bash/docs/design/bash-checker-test-strategy.md). Read it before changing the code.
- One class per rule in `bashcheck/rules/<family>.py` (`Rule`, `TreeRule` or `CommandRule`). The orchestrator, verdict, command line and parser are separate modules with one job each. `tests/test_architecture.py` enforces what may import what.
- Rule text, reason, fix and principles live in `bashcheck/data/rules.json`; the rule tables of the standard are generated from it (`make py-docs`), and a test fails if they are edited by hand.
- Adding a rule: the checklist is in [bash/README.md](bash/README.md). A rule is not done until it has a class, a catalogue entry, golden cases (pass and fail) and a test class.

## How the code is organised (Docker Compose flavour)

One class per rule, its own copy of the Bash pattern (Compose decision 001), its own standard-library YAML parser, no configuration (Compose decision 004). STRUCT-002 validates against a pinned Compose Specification schema built into the checker, with its own validator; Docker is not used and the PRD is unchanged (Compose decisions 002, 003). Design: `docker/docs/design/compose-checker-solution-design.md`; the build as it stands is in its section 10. Test strategy: `docker/docs/design/compose-checker-test-strategy.md`; delivery plan: `docker/docs/design/compose-checker-delivery-plan.md`.

## Source of truth

- The Bash standard is [bash/docs/bash-standard.md](bash/docs/bash-standard.md); the principles are in the [constitution](docs/deterministic-standards-constitution.md).
- The PRD is authoritative. If a design or implementation choice conflicts with it, stop and raise it. Do not quietly deviate.
- Cite PRD IDs (F1–F11, AC1–AC22, section numbers) in design notes, commits and tests so every decision traces back to a requirement.
- Decisions the PRD already took (section 18) and decisions recorded in `bash/docs/decisions/` are closed. Do not re-litigate them.
- Do not expand scope. Non-goals (PRD section 6) stay out: no correctness judgments, no inline waivers, no per-project dialects, no model or probabilistic logic in the verdict, no cross-file checks.

## Non-negotiable constraints

These shape every design choice. Treat a violation as a defect.

1. **Deterministic.** Same rules, config, input files and checker version give byte-identical output. No env vars, locale, hostname or network, and no clock except the per-file time limit of 5 seconds in `bashcheck/deadline.py`, which gives exit 3 and no verdict (Bash decision 015). Stable ordering of files and findings. No timing-dependent parallelism. No floats in the verdict. Paths relative to a declared root. Explicit line-ending and encoding handling (PRD section 10, AC1–AC4).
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
- A test either runs or is deleted. None may skip itself because of the product's state. A tool a test needs (Bash 5.0 or later, shfmt 3.14.1, a German locale) skips on a developer's machine but **fails in CI** (`tests/helpers.py`, `need`), and the workflows install it; the list is in `bash/README.md` ("Develop"). Add a new dependency to the workflows, `bash/README.md` and that list together.
- Run the full suite (`make py-test`) before calling any step done. Report failures with their output. Do not claim success on partial results.
- A change to the package should leave the verdict on the sample scripts unchanged unless a rule is meant to change; compare the full output before and after.

## Working agreements

- Prefer simple over clever, the same principle the product enforces. Choose the option that is easiest to read and to reproduce.
- Give a recommendation with a short reason, not an option survey, when a decision is needed. Ask the user only for choices that are genuinely theirs: what "compliant" means (a rule text or its behaviour), the principle set, scope.
- A change to a rule's text or behaviour needs Jon's approval and a changelog entry (Bash decision 010). Tests-only additions that match the text do not.
- Keep design notes short and in the repo (for example `bash/docs/decisions/NNN-title.md`), one decision per file.
- Pin every dependency. There are none at runtime; the checker uses the Python standard library only.
- Do not add configuration knobs, rule switches or escape hatches. If a rule is wrong, the fix is a tool release (PRD section 12), not a setting.
- The Compose flavour is independent of the Bash flavour (`docker/docs/decisions/001-independent-of-bash.md`). It has its own copy of any module it needs and never imports `bashcheck`. Do not change anything under `bash/` for the Compose work.
- Do not commit until Jon asks. Do not recreate an archive or legacy folder; history is in `bash/CHANGELOG.md` and the decision notes.
- Use British English in docs and user-facing text, matching the PRD.

## What comes next

0. **Docker Compose flavour.** Released (`compose-v0.1.1`). Later releases: `docker/docs/releasing.md` (`make bump`, `make release`), only when Jon asks. Coverage: lines and branches at 100 per cent (`make py-coverage`, `make py-branch`). Work only on the Compose flavour when asked for it; do not change anything under `bash/`. Open: Compose standard approval; the plugin installed on a machine and run live; other platforms and Python versions (test strategy, section 13).
1. **Bash open items.** Byte comparison of the plugin route with a plain pre-commit hook on the corpus; the path of `release.yml` that creates a Release itself is unproven; Git Bash is covered by reasoning.
2. **Further flavours (Dockerfile, Python, Java) only when asked.** Keep the verdict contract shared and the Bash rule library separable (file profile and fragment profile), so the Dockerfile flavour can reuse it. Shell reset per build stage in Dockerfiles needs a real build to test.
3. **Windows (Git Bash) portability.** Run `tests/portability/run-corpus.sh` on Git Bash if a Windows machine becomes available.

## Definition of done (Bash release)

All of AC1–AC18 hold and each is backed by an automated test or a documented verification (`bash/docs/design/bash-checker-test-strategy.md`, section 6). AC14 is recorded as not applicable. What remains is AC16 (the plugin is built and installed; the hook and the byte comparison with a pre-commit hook remain) and the release steps above. AC18 (a changelog entry for every golden change) is kept by discipline, not by a test.

## Definition of done (Docker Compose flavour)

All of AC1–AC4, AC6–AC11, AC13, AC15, AC17–AC18 must hold and each be backed by an automated test or documented verification. AC9 and AC12 apply (the verdict contract is shared; Docker interpolates the input, so AC12 needs a test). AC15 and AC17 hold with no PRD change (the deliverable needs only the interpreter). AC5, AC14, AC16, AC22 do not apply; AC8 is kept by Compose decision 004 (no configuration). The test strategy document `docker/docs/design/compose-checker-test-strategy.md` maps each requirement to its test (section 9).
