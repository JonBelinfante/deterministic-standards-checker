# Releasing the Java checker

Owner: Jon Belinfante. Nothing here runs until he asks for a release. The common method is in the repository's `docs/releasing.md`.

No version of the Java checker has been released. Two parts of this page wait for later tasks and are marked below: the plugin
(B-5) and the target `make py-release` (B-6). The first release is `java-v0.1.0` or a later version that Jon names.

1. **Write the CHANGELOG** under `## Unreleased` as you work. A change to a golden result needs an entry that says what changed and why (PRD AC18).
2. **Bump**, on a clean tree on `main`: `make bump VERSION=X.Y.Z FIRST=--first` for the first release, and `make bump VERSION=X.Y.Z` afterwards. It raises the version in every place, rolls `## Unreleased` into `## X.Y.Z (date)` and writes `docs/releases/X.Y.Z.md`. Commit and push the change through a pull request. `make versions` says whether every place agrees.
3. **Release**: `make release TAG=java-vX.Y.Z DRY=--dry-run` first, from `java/`. It checks the tag and the version places, that you are on a clean, pushed `main` and that the tag is free. It builds the checker twice and compares the bytes, then builds the plugin archive and the release pack. The whole test pyramid is `make py-release` (B-6; plugin steps wait for B-5).
4. Without `DRY`, the same command then tags (`java-vX.Y.Z`, annotated), pushes the tag and creates the GitHub Release with `javacheck.pyz`, `javacheck.pyz.sha256`, the plugin archive and the release pack. The prefix matters: no other flavour's workflow may run for a Java tag.
5. **`java-release.yml`** runs on the tag: it rebuilds the checker on a fresh runner and checks that the checksum in the Release equals its own. Watch it: `gh run watch`.
6. **Install the plugin** on your machine (B-5): `make plugin-install`, which needs `claude` on PATH. Then `/reload-plugins` in any open Claude Code session.
7. Check a download: `python3.12 -I javacheck.pyz version` from another folder, and `sha256sum -c javacheck.pyz.sha256`.

Steps 2 to 6 are one command from the root of the repository, `python3 tools/ship_release.py --flavour java --version X.Y.Z --dry-run` (drop `--dry-run` to release). It stops at the first failure and never reaches the tag before the gate has passed (`tools/ship_release.py`, Repository decision 002).

One manual step is Jon's, and is needed only for a release: add the pattern `java-v*` to the repository rule "Release tags are fixed", so that a Java tag cannot be moved or deleted.

Only when Jon asks.
