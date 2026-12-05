# Changelog (Dockerfile checker)

Each entry says what changed and why. A change to a golden result needs an entry (PRD AC18). Dates are written in words.

## Unreleased

- **Changed: the plugin's wrapper gives up on a checker run after 600 seconds.** `check.py` then behaves as for a checker that exited 3: it prints no verdict, says on standard error that the checker did not finish within 600 seconds, and exits 3 (the editing hook passes the message back and exits 2, as for any failed run). Before, it waited without limit. No verdict changed. With this and the wrapper's file test no longer using `os.path`, the PYT-IO-003 and PYT-IDIOM-003 exceptions noted below are cleared.

- **Fixed: the plugin's editing hook no longer crashes on a record whose `file_path` is not text** (null or a number). It now does nothing and exits 0, as for a record with no path. No verdict changed.

- **Internal only: the package and its tests meet the house Python standard,** except PYT-DYN-005 in `tests/test_registry.py` and PYT-IDIOM-003 and PYT-IO-003 in the plugin wrapper. The `override` decorator of `rules/base.py` is removed, and each overriding method has its own docstring. Rule bases are abstract classes and a rule's ID is `rule_id`. The verdicts on every sample file are byte-identical.

- **Internal only: `dockerfile-release.yml` attaches `LICENSE` and `NOTICE` when it creates the Release itself,** as `release.py` does.

- **Internal only: the changelog rule is checked in CI** (AC18). `tools/changelog_check.py`, run by `changelog-check.yml` on every pull request, fails when a flavour's `testdata/golden/` changes and its `CHANGELOG.md` does not.


## 1.0.0 (28 November 2026)

- **Internal only: the coverage tool is the shared `covtrace`** (Repository decision 004). `tools/coverage.py` and `tools/branch.py` are replaced by the vendored copy in `vendor/python_code_coverage_check/`. One traced run gives lines and arcs, so `make py-release` and the workflows run the suite once for coverage, not twice. The figures are unchanged (601 arcs and 2,134 lines, all covered).

## 0.1.1 (28 November 2026)

- **Internal refactor only: every function is at most 8 in cyclomatic complexity** (Repository decision 003). The functions of `dockerfilecheck/` over 8 (the shell scanner, the instruction parser, the secret rules) were split into small helpers; a ratchet test fails any new function over 8. Behaviour is unchanged: the JSON verdict over every sample file is byte-identical before and after, the suite passes, and the coverage gate is unchanged. No change to the standard, to any rule or to any golden result.
- **Release tooling only: `make ship-release`, `--first`, and the bump edits the root README** (Repository decision 002). `make ship-release VERSION=X.Y.Z` chains the bump, the pull request and merge, `make release`, the release workflow and the plugin install, and stops before the tag on any failure. `make bump` also raises the root README. `make bump FIRST=--first` is for a first release. No change to the checker, the standard or any golden result.

## 0.1.0 (27 November 2026)

The first release of the Dockerfile checker. Standard version 1, constitution version 1.

- **The standard.** 52 rules in 15 families (PKG-005 judges only an `npm install` that names no package, so `npm install -g tool` passes; approved by Jon on 23 November 2026), drawn from the sample corpus and approved on 21 November 2026 (`docs/dockerfile-standard.md`, Dockerfile decision 001). The rule tables of the standard are generated from `dockerfilecheck/data/rules.json`.
- **The checker.** A Python package using the standard library only: a Dockerfile parser (continuations, directives, the eighteen instructions, exec and shell form, here-documents, a shell tokeniser for `RUN`), the shared facts, 52 rule classes and the shared verdict contract. It never builds, runs or fetches anything, and a finding never prints a value back (Dockerfile decision 002 and the security review of 21 November 2026).
- **Embedded shell.** A `RUN` may hold only simple shell: at most five commands, no branches, loops, functions, here-documents, `eval`, `sudo` or `cd`, and no pipe into a shell. Anything more is a script outside the Dockerfile, checked by the Bash checker (Dockerfile decision 002; PRD version 1.6).
- **Targets.** Version 1 judges Linux images. A Windows file fails STRUCT-007 as unsupported, and the Linux rules are not applicable to it (Dockerfile decision 006).
- **No configuration.** No option names a rule or a limit (Dockerfile decision 004).
- **Proved.** One passing and one failing golden sample for every clause (223 clauses); the four reference Dockerfiles of the standard pass every rule; the 132 sample Dockerfiles behave as `corpus/expected.json` says; determinism, safety, encoding and limits tests; line and branch coverage at 100 per cent.
- **Built.** The single file `dockerfilecheck.pyz` (reproducible, with a SHA-256), and release tools as the Compose flavour has (`make bump`, `make release`; Dockerfile decision 007).
- **Claude plugin.** `dockerfile-standard` (Dockerfile decision 008): two skills, a wrapper that verifies the checker's checksum, and an optional hook; `make plugin-build`, `make plugin-install`. The skills' examples are tested against all 52 rules.
- **Cross-checked with Docker.** `docker buildx build --check` over the 136 files; the agreement and every difference are recorded (`docs/design/dockerfile-checker-docker-cross-check.md`). Two corpus and example faults it found were fixed.
