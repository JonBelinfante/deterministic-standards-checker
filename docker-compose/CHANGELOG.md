# Changelog

## Unreleased

- **Internal only: no rule module imports another.** The findings for names that services use and no section defines moved from `rules/resources.py` to the helper `rules/undefined.py`, which `rules/resources.py` and `rules/declared.py` both use. No verdict changed.

- **Changed: the plugin's wrapper gives up on a checker run after 600 seconds.** `check.py` then behaves as for a checker that exited 3: it prints no verdict, says on standard error that the checker did not finish within 600 seconds, and exits 3 (the editing hook passes the message back and exits 2, as for any failed run). Before, it waited without limit. No verdict changed. The patterns of the pinned schema are now compiled from literals, so the PYT-RE-001 and PYT-RE-003 exceptions noted below are cleared; a pattern with no compiled form stops the run.

- **Fixed: the plugin's editing hook no longer crashes on a record whose `file_path` is not text** (null or a number). It now does nothing and exits 0, as for a record with no path. No verdict changed.

- **Internal only: the package and its tests meet the house Python standard**, except PYT-TYPE-009 on the parser's own `Mapping` and `Sequence` classes, PYT-RE-001 and PYT-RE-003 on the patterns of the pinned schema, and PYT-DYN-005 in `tests/test_registry.py`. Rule bases are abstract classes, a rule's ID is `rule_id`, `DidNotRun` is `DidNotRunError`, `rules/secrets.py` and `rules/struct.py` are now `secret.py` and `structure.py`, and `rules/ports.py` and `rules/declared.py` are split off. The verdicts on every sample file are byte-identical.

- **Internal only: `docker-compose-release.yml` attaches `LICENSE` and `NOTICE` when it creates the Release itself,** as `release.py` does.

- **Tests only: the YAML parser is fed random input** (`tests/test_parser_fuzz.py`). About 2,800 seeded cases (random bytes, random pieces of YAML, mutated real files, every cut of a real file, deep and long input) give a tree or a `ParseError` and never another exception. Nothing in the checker changed.

- **Internal only: the changelog rule is checked in CI** (AC18). `tools/changelog_check.py`, run by `changelog-check.yml` on every pull request, fails when a flavour's `testdata/golden/` changes and its `CHANGELOG.md` does not.

- **The Compose standard is approved** by Jon Belinfante on 28 November 2026. The status line of `docs/compose-standard.md` and the test strategy now say so; no rule text changed. The `compose-v1.0.0` release carries the earlier "not yet approved" line, because the approval came after the tag.

## 1.0.0 (28 November 2026)

- **Internal only: the coverage tool is the shared `covtrace`** (Repository decision 004). `tools/coverage.py` and `tools/branch.py` are replaced by the vendored copy in `vendor/python_code_coverage_check/`. One traced run gives lines and arcs, so `make py-release` and the workflows run the suite once for coverage, not twice. The figures are unchanged (855 arcs and 2,604 lines, all covered).

## 0.1.3 (28 November 2026)

- **Internal refactor only: every function is at most 8 in cyclomatic complexity** (Repository decision 003). The functions of `composecheck/` over 8 (the YAML reader, the rules, the catalogue) were split into small helpers; a ratchet test fails any new function over 8. Behaviour is unchanged: the JSON verdict over every sample file is byte-identical before and after, the suite passes, and the coverage gate is unchanged. No change to the standard, to any rule or to any golden result.
- **Release tooling only: `make ship-release`, `--first`, the bump edits the root README, and `make py-reference` reruns only when needed** (Repository decision 002). `make ship-release VERSION=X.Y.Z` chains the bump, the pull request and merge, `make release`, the release workflow and the plugin install, and stops before the tag on any failure. `make bump` also raises the root README, and `FIRST=--first` is for a first release. The recorded official-validator results now state a digest of their inputs; `make py-reference` reruns the official validator (which needs the pinned packages from PyPI) only when the digest differs, and a test fails if the record is stale. No change to the checker, the standard or any golden result.

## 0.1.2 (27 November 2026)

- **No value is printed back in a finding** (security review). ENV-005 no longer quotes the port text, the default or the value from the env file; ENV-001 no longer quotes the invalid expression; VOLUME-005 no longer quotes the bind-mount source. The findings name the variable or key and the position only; the rule, the position and the result are unchanged, so no golden result changed. New test `tests/test_no_secret_in_output.py` plants a marker in every kind of value position and requires that it appears in no output.
- **Shipped with the licence.** The release assets and the plugin archive carry `LICENSE` and `NOTICE` (Apache 2.0). No rule, standard text or golden result changed.

## 0.1.1 (20 November 2026)

- Release tooling, as the Bash flavour has (decision 015): `make bump`, `make versions`, `make release`, `make plugin-install`, the release pack, and the workflow `docker-compose-release.yml` on `compose-v*.*.*` tags. The plugin skills `compose-standard` and `compose-check` teach the single secrets pattern and common fixes; a test runs their example through every rule.

## 0.1.0 (20 November 2026)

- The env file is found beside each checked file: `.env`, else `default.env`, else none. `--env-file` is optional and overrides it (decision 013). The verdict header lists the env files used as `envFiles`.

The first release of the Docker Compose checker: standard version 1, 43 rules in 9 families, constitution version 1.

- Judges one file at a time, complete files and components (`# compose-kind:` on line 1).
- Rules: STRUCT (7), LAYOUT (2), SERVICE (6), NETWORK (3), VOLUME (5), SECRET (8), CONFIG (4), NAMING (3), ENV (5).
- Secrets management (decision 014): SECRET-005 requires a path under `/run/secrets/` as the value of a sensitive variable (a bare `${VAR}`, `${VAR:?msg}` or no value is reported); SECRET-007 reports a secret passed by a build argument, a command line word or a label key (names ending FILE, PATH or DIR are locations); SECRET-008 reports a `/run/secrets/NAME` value the service does not mount. An alias or merge key in `environment`, `labels`, `build.args` or `secrets` is reported by the rules that read it.
- STRUCT-002 validates against the pinned Compose Specification schema, commit
  `3a4a6995e4a971f6173dff9130cb3e38e6738651`, SHA-256 `d549057ebc2925f39f62799eab0db7b9e2c18b35b6c00595199116da3ed10e64`
  (decisions 002 and 003). The verdict header names both.
- Own YAML subset parser; anchors, aliases, merge keys and a second document are reported (STRUCT-007), never resolved.
- Output: text and JSON. Exit codes 0, 1, 2 and 3.
- Single-file deliverable `composecheck.pyz`, reproducible, with its SHA-256.
- Claude plugin `compose-standard` (decision 012): two skills (write to the standard; check and fix in stage order), a wrapper that verifies the checker before running it, and an optional hook that is off by default. Built by `make plugin-build`; not committed.
- Decisions taken for this version: 001 (independent of Bash), 002 (built-in schema), 003 (one pinned schema),
  004 (no configuration), 005 (mechanical definitions), 006 (Docker also enforces), 007 (env file input),
  008 (no anchors, aliases or merge keys), 009 (nesting limit 64), 010 (env file named relative to the root),
  011 (scalar typing and bare references), 012 (plugin), 013 (env file beside the file), 014 (secrets management).

Test: 377 tests; line coverage of the package is 100 per cent (`make py-coverage`); branch coverage is 100 per cent (`make py-branch`, an approximation: if, for and while arcs; not the parts of a boolean expression or exception paths). The schema validator's reference results: 30 invalid files give the same failing paths as the official JSON Schema validator (`testdata/reference/`).

Known limits: the schema check is the pinned schema's, not Docker's; the checker does not combine files; a file
that is valid but wrong for the application is not judged (PRD section 6).
