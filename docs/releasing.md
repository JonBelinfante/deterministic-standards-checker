# Release strategy

<!-- toc -->

- [Licence and what is published](#licence-and-what-is-published)
- [Principles](#principles)
- [What differs and what is shared](#what-differs-and-what-is-shared)
- [The sequence, for every flavour](#the-sequence-for-every-flavour)
- [The whole sequence in one command](#the-whole-sequence-in-one-command)
- [Choosing the version](#choosing-the-version)
- [What a release carries](#what-a-release-carries)
- [What the gate does not cover](#what-the-gate-does-not-cover)
- [Checking a release afterwards](#checking-a-release-afterwards)
- [If something goes wrong](#if-something-goes-wrong)

<!-- tocstop -->

How the six checkers are released, and why they are released the same way. This page covers what is common. The commands for each flavour are in its own page: [Bash](../bash/docs/releasing.md), [Docker Compose](../docker-compose/docs/releasing.md), [Dockerfile](../docker/docs/releasing.md), [Python](../python/docs/releasing.md), [Markdown](../markdown/docs/releasing.md) and [Java](../java/docs/releasing.md). The supply-chain rules for the continuous integration (CI) that does the releasing are in [Repository decision 001](decisions/001-ci-supply-chain.md).

Owner and approver: Jon Belinfante. **A release is made only when he asks.** Nothing in this page runs on its own.

## Licence and what is published

The checkers are open source under the Apache License 2.0: [LICENSE](../LICENSE), with the notice in [NOTICE](../NOTICE). The source is public, so each release is also a copy of the source at that tag.

Each release publishes:

- the checker file and its SHA-256 checksum
- the plugin archive
- the release pack and the comfort trail
- the documentation that the release names
- `LICENSE` and `NOTICE`, which every release carries and every plugin archive includes

Before the repository is made public, check the history for anything that must not be published, such as a secret or a personal detail. Making the repository public is a step Jon takes; nothing in this page does it.

## Principles

1. **Each flavour releases alone.** Bash, Compose, Dockerfile, Python, Markdown and Java have their own version, standard version, tag, workflow, release tools and changelog. A release of one never builds, tags or changes another.
2. **The binary is never kept in git.** The checker is built on release and lives on the GitHub Release, with its Secure Hash Algorithm 256 (SHA-256) checksum. Git holds the source and the release record only.
3. **The build is reproducible.** The same source gives the same bytes on any machine. A clean CI runner rebuilds each release and compares its checksum with the one on the Release. If they differ, the release is not to be used until the cause is found.
4. **Every step refuses to go on if something is wrong.** The release tool checks before it tags; it never repairs by itself.
5. **A tag is never moved.** A fix is a new version.
6. **A changed verdict has a recorded reason.** Every change to a golden result has a changelog entry saying what changed and why (Product Requirements Document (PRD), AC18), so a user can read what a new version will do differently before taking it.

## What differs and what is shared

| | Bash | Docker Compose | Dockerfile | Python | Markdown | Java |
| --- | --- | --- | --- | --- | --- | --- |
| Tag | `vX.Y.Z` | `compose-vX.Y.Z` | `dockerfile-vX.Y.Z` | `python-vX.Y.Z` | `markdown-vX.Y.Z` | `java-vX.Y.Z` |
| Release workflow | `release.yml` | `docker-compose-release.yml` | `dockerfile-release.yml` | `python-release.yml` | `markdown-release.yml` | `java-release.yml` |
| Checker file | `bashcheck.pyz` | `composecheck.pyz` | `dockerfilecheck.pyz` | `pythoncheck.pyz` | `markdowncheck.pyz` | `javacheck.pyz` |
| Plugin archive | `bash-standard-plugin-X.Y.Z.tar.gz` | `compose-standard-plugin-X.Y.Z.tar.gz` | `dockerfile-standard-plugin-X.Y.Z.tar.gz` | `python-standard-plugin-X.Y.Z.tar.gz` | `markdown-standard-plugin-X.Y.Z.tar.gz` | `java-standard-plugin-X.Y.Z.tar.gz` |
| Release gate | `make py-release`, run by `make release` (Bash: about 4 minutes, because of the coverage run in four workers; Compose and Dockerfile: seconds. Coverage is not run in Bash CI) | `make py-release` | `make py-release` | `make py-release` (Python 3.12 or later) | `make py-release` (Python 3.12 or later) | `make py-release` (Python 3.12 or later) |
| Run from | `bash/` | `docker-compose/` | `docker/` | `python/` | `markdown/` | `java/` |
| Steps | [bash/docs/releasing.md](../bash/docs/releasing.md) | [docker-compose/docs/releasing.md](../docker-compose/docs/releasing.md) | [docker/docs/releasing.md](../docker/docs/releasing.md) | [python/docs/releasing.md](../python/docs/releasing.md) | [markdown/docs/releasing.md](../markdown/docs/releasing.md) | [java/docs/releasing.md](../java/docs/releasing.md) |

The prefixes matter. The Bash workflow runs on `v*.*.*`. The Compose one runs on `compose-v*.*.*`, the Dockerfile one runs on `dockerfile-v*.*.*`, the Python one runs on `python-v*.*.*`, the Markdown one runs on `markdown-v*.*.*`, and the Java one runs on `java-v*.*.*`. So no workflow runs for another flavour's tag.

## The sequence, for every flavour

1. **Write the changelog** under `## Unreleased` as the work is done.
2. **Bump** on a clean tree: `make bump VERSION=X.Y.Z`. It raises the version in every place, rolls `## Unreleased` into `## X.Y.Z (date)`, and writes `docs/releases/X.Y.Z.md` in the flavour's folder. It does not commit. `make versions` says whether every place agrees, and a test fails if they do not. For Bash, Compose and Dockerfile the bump also raises the version and the dated release row in the root [README](../README.md). The Python bump changes no README and not `CLAUDE.md`: edit those by hand after the release. A first release (`make bump VERSION=X.Y.Z FIRST=--first`) only dates the `in preparation` heading of the CHANGELOG, and its README text is written by hand once.
3. **Commit and push the bump** through a pull request, and wait for CI to go green.
4. **Dry run:** `make release TAG=<prefix>X.Y.Z DRY=--dry-run`. It does every check, test and build, and creates no tag, push or Release.
5. **Release:** the same command without `DRY`. It checks the tag against the version files, that you are on a clean `main` level with `origin/main`, and that the tag is free. It runs the whole test gate and builds the checker, the plugin archive and the release pack. It then pushes an annotated tag and creates the GitHub Release. It needs `gh`, logged in.
6. **CI checks the release.** The tag starts the flavour's release workflow, which rebuilds on a clean runner and compares checksums. Watch it with `gh run watch`.
7. **Install the plugin** where it is used: `make plugin-install`, then `/reload-plugins`.

## The whole sequence in one command

`make ship-release VERSION=X.Y.Z` in the flavour's folder (add `FLAGS="--first"`, `--dry-run` or `--no-install`) does steps 2 to 7 up to the plugin reload: it bumps on a branch `release/<tag>`, merges the pull request, runs `make release`, watches the release workflow and installs the plugin. For Bash the gate includes the 12 to 20 minute coverage run, which CI does not run. It stops at the first failure and cannot reach the tag before the gate has passed. `/reload-plugins` stays a step you take. The tool is `tools/ship_release.py`, one copy for every flavour ([Repository decision 002](decisions/002-ship-release-and-drift-test.md)).

## Choosing the version

A flavour's version is the checker's. Its **standard version** is a separate integer, shown in every verdict header, that goes up when the standard changes.

| Change | Raise |
| --- | --- |
| The standard changes (a rule is added, removed or changed, or the baseline moves) | the minor number |
| A new feature of the command line or the plugin, with no change to the standard | the minor number |
| A fix, or tooling, documents or tests, with no change to any verdict | the patch number |
| An incompatible change to the command line, the verdict format or the exit codes (not used before 1.0) | the major number |

This is the rule written down for Bash and followed so far. Compose and Dockerfile follow the same practice and have not written it separately. The owner can change it.

## What a release carries

On the GitHub Release (the checksum is also in its notes):

| File | What it is |
| --- | --- |
| the checker (`.pyz`) and its `.sha256` | One file, reproducible, needing only Python 3.9 or later (3.12 for Python, Markdown and Java) |
| the plugin archive | The Claude plugin, with the checker built in, verifies the checksum before it runs the checker. |
| `release-pack-X.Y.Z.md` | The release record plus the build: the tag, the commit, the checksums, the machine |
| the comfort trail | What every rule did on each reference file, with no time, host or path, so a later build can be compared byte for byte |

In git, for ever: `docs/releases/X.Y.Z.md` in the flavour's folder, with the version, the date, the counts, the changelog section and the decisions since the previous release. It holds no checksums, because they depend on the build. The pack on the Release holds them.

## What the gate does not cover

CI runs the tests on the platforms in each flavour's workflow. It does not cover every platform or Python version, and some checks stay manual:

- **Other platforms and Python versions** are not all run. Bash CI runs Ubuntu and macOS on Python 3.9, Compose and Dockerfile run Ubuntu on Python 3.9, and Python, Markdown and Java run Ubuntu and macOS on 3.12 to 3.14. Windows is out of scope ([decision 005](decisions/005-version-1-0-0.md)). Bash is run on macOS, Debian, Alpine and Bash 5.0 with its portability corpus.
- **The plugin installed on a real machine** is run by the owner (`make plugin-install`).
- **The path of `release.yml` that creates a Release itself** was exercised on 29 November 2026 and made a complete Release with the same checksum. Its title and its `LICENSE` and `NOTICE` attachments were then aligned with `release.py`; that step passes a syntax check and has not been run end to end.
- **A release tag cannot be moved or deleted.** A repository rule ("Release tags are fixed") blocks updating or deleting `v*`, `compose-v*`, `dockerfile-v*`, `python-v*` and `markdown-v*` tags (the pattern `java-v*` is still to be added by Jon, and is needed only for a Java release); creating a new tag is allowed. To correct a mistaken tag, switch the rule off in the repository's Settings, then Rules, make the change, and switch it on again.
- **Real-world files** (Dockerfile validation on public Dockerfiles) are not part of the gate.

## Checking a release afterwards

- A download: compare its SHA-256 with the one in the Release notes (not the one beside the download), for example `sha256sum -c` on the `.sha256` file, or `python3 -I <checker>.pyz version` from another folder.
- Behaviour: run the reference files again and compare with the comfort trail on the Release.

## If something goes wrong

- The release tool refuses before it tags when a check, a test or the build fails. Fix the cause and run it again.
- If the tag was pushed but the Release was not created, finish with `gh release create` by hand (the files are in `dist/`). Or delete the tag on `origin` and locally, and run the release again. Never move a tag.
- If the release workflow reports a different checksum, do not publish. The build on the clean runner differs from yours, and the cause has to be found first.
