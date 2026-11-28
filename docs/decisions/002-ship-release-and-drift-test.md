# Repository decision 002. One release command, and a test that the copies of the tools do not drift

Status: **agreed by Jon, 27 November 2026** ("do these in order", after the review of the build process).

## Decision

1. **One command for a release.** `tools/ship_release.py` (one copy, in the repository's `tools/`) chains the steps for any flavour: branch and `make bump`, `tools/ship.py` (pull request, checks, squash-merge), `make release`, the wait for the release workflow, and `make plugin-install`. Each flavour's Makefile has a thin `ship-release` target that calls it. The chain stops at the first failure, and `make release` itself refuses before it tags. `/reload-plugins` stays a step Jon takes. A release is still made only when Jon asks.
2. **A skipped check does not block a merge.** `tools/ship.py` reads `gh pr checks --json name,bucket` after waiting. It merges when every check has passed or been skipped and at least one has passed. A failed, cancelled or pending check stops it. (The `full` job of Bash CI is skipped on a pull request by design.)
3. **The bump edits the root README and can make a first release.** Each `bump_version.py` raises the version, the example output and the dated release row in the root `README.md`. `--first` dates the `in preparation` CHANGELOG heading and writes the record without changing the version.
4. **The copies of the tools are checked against each other.** Each flavour keeps its own copy of the release and build tools (Compose decision 001). `tools/test_drift.py` compares, function by function, every function the three copies share, with the flavour's names, comments and docstrings set aside. A difference is allowed only when `PAIR` (Compose against Dockerfile) or `BASH` (Bash against Compose) records it with a reason, and an entry whose copies have become the same must be removed. The test reads the sources and runs none of them. It runs in `tools-test.yml`, which now also starts when a flavour's `tools/` changes.
5. **The reference run of the Compose schema validator runs only when its inputs changed.** The recorded results state a digest of their inputs. `make py-reference` compares it with the inputs now, with the standard library alone, and installs the pinned packages only when it differs. If it differs and pip cannot install them, it stops with a message. Hashes of the packages were not vendored: the wheels differ for each platform and Python version.

## Why

The review of the build process found five problems: a first release had no path, the root README had to be edited by hand, a skipped check blocked the merge, the Compose gate could not run on a machine whose pip cannot reach PyPI, and a fix to one tool had to be repeated by hand in three copies. The first run of the drift test found two real differences already (listed in `PAIR`, not changed).

## What it does not do

- It does not make the copies one copy. Independence of the flavours stays (Compose decision 001).
- It does not port Bash's one-run coverage to the other two flavours. That would change their behaviour, and nobody asked for it.
