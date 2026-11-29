# 022: The version is raised by one command, and every release carries a pack

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [What was deliberately not decided or built](#what-was-deliberately-not-decided-or-built)
- [Consequences](#consequences)

<!-- tocstop -->

Date: 14 November 2026. Accepted by Jon Belinfante. He asked for the version change to be scripted, "consistent, controlled and part of a documented release pack". He chose from the options: one command with one source of truth for the bump, and a pack of record plus trail. This is a delivery decision under the Product Requirements Document (PRD): F8, AC13 to AC18. No rule, golden result or verdict changes.

## Context

Raising a version meant editing `bashcheck/version.py` and `plugin/.claude-plugin/plugin.json` by hand and remembering the CHANGELOG, the READMEs and the places that quote the version. `tools/release.sh` compared the tag with the two files. Nothing made the rest agree. A test in `tests/test_cli.py` had `0.3.0` typed into it. A release was told apart from the next only by its Release notes. `CLAUDE.md` also listed an evidence pack (a trail of the reference corpus kept with each release) as still to do.

## Decision

1. **`tools/bump_version.py` (`make bump VERSION=X.Y.Z`)** raises the version in one step:
   - It refuses a version that is not three numbers, or one that is not higher than the current one. It refuses a dirty tree. It refuses a CHANGELOG with no `## Unreleased` heading, or with nothing under it. It also refuses a heading for the new version that already exists, and a record that already exists.
   - It changes the nine places in one table (`PLACES` in the tool). It turns `## Unreleased` into `## X.Y.Z (date)`, and it starts a new `## Unreleased`. It also writes `docs/releases/X.Y.Z.md`.
   - Each place must match exactly once, or nothing is written. The tool writes the files to temporary names and renames them only when all are written. A failed write leaves the tree as it was. It never commits or tags. The diff is reviewed.
   - `--check` (`make versions`) says whether every place states the current version. A test runs it. `tools/release.sh` also runs it before tagging, so that a place cannot be forgotten.
2. **The release record** `docs/releases/X.Y.Z.md` is committed with the bump. It states what is known before the build: version, date, previous release, standard version, counts of rules, clauses and tests, the CHANGELOG section, the decisions added since the previous tag, and what the release carries.
3. **The release pack** is built by `tools/release_pack.py` during `tools/release.sh`, after the build and before the tag, and attached to the GitHub Release with the checker and the plugin:
   - `release-pack-X.Y.Z.md`: the record plus the tag, the commit, the Python and Bash versions, the machine, and the Secure Hash Algorithm (SHA-256) of the checker and of the plugin archive.
   - `comfort-trail-X.Y.Z.jsonl`: the `--trail` of the five reference scripts, made by the command line itself (decision 017).
   `release.yml` builds the same pack when it has to create the Release.
4. **The process is written down** in `docs/releasing.md`, with the rule used to choose the number (a change to the standard raises the minor number; a fix or tooling raises the patch number). That rule is the default that has been followed; the owner can change it.

## What was deliberately not decided or built

- **No commit or tag by the bump.** The bump is a change you read before it is part of history.
- **The checksums are not committed.** They depend on the build, and they are in the pack and the Release notes. Only the record, which does not depend on the build, is in git.
- **No automatic choice of the number.** The tool does not decide between a minor and a patch.
- **The pack is not signed.** It says what a release is; it does not prove who made it.

## Consequences

- Tools: `tools/bump_version.py` and `tools/release_pack.py`. The Makefile targets are `bump` and `versions`. `tools/release.sh` builds and attaches the pack and checks the places. `release.yml` builds and attaches it too. The documents `docs/releasing.md` and `docs/releases/`.
- Tests: `tests/test_bump_version.py` runs on a copy of the files set to a fixed version, so it never depends on the real one. It includes the failed-write and refuse cases. `tests/test_release_pack.py` and the check that the repository agrees with itself follow. `tests/test_cli.py` reads `VERSION` instead of a typed number.
- A rehearsal in a throwaway clone with a local remote and a stand-in `gh` ran the whole flow: bump, commit, release. It found two faults, and both were fixed. The bump wrote files one by one, and it crashed after changing some of them when `docs/releases/` did not exist. Its tests assumed the repository was at the version 0.3.0.
- `v0.3.0` and earlier have no record or pack; releases from the next one on do.
- Known gap (when written): the flow had been run for real against GitHub only for earlier releases. It has since been used for `v0.4.0` and `v0.4.1`, which carry the release pack. `release.yml`'s "create the Release" path is still unproven.
