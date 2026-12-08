# Releasing the Python checker

Owner: Jon Belinfante. Nothing here runs until he asks for a release. The common method is in the repository's `docs/releasing.md`.

1. **Write the CHANGELOG** under `## Unreleased` as you work.
2. **Bump**, on a clean tree on `main`: `make bump VERSION=X.Y.Z`. It raises the version in `pythoncheck/version.py`, the plugin manifest and the comfort snapshot, rolls `## Unreleased` into `## X.Y.Z (date)` and writes `docs/releases/X.Y.Z.md`. Run `make py-snapshot` and review the diff. Commit and push the change through a pull request. `make versions` says whether every place agrees. A first release uses `make bump VERSION=X.Y.Z FIRST=--first`: the version is already in the tree, so it only dates the `## X.Y.Z (in preparation ...)` heading and writes the record. The bump changes no README and not `CLAUDE.md`: after a release, edit the version, date and test count in the root `README.md` and `CLAUDE.md` by hand.
3. **Release**: `make release TAG=python-vX.Y.Z DRY=--dry-run` first. It checks the tag and version places. It also checks that you are on a clean, pushed `main` and that the tag is free. It runs `make py-release` (the whole test pyramid: tests, line and branch coverage at 100 per cent (the package and `tools/fixer`, which needs `make fixer-env` once), complexity, the reference files, the standard's tables, the corpus record, the single-file build and its release check), and it builds the plugin archive and the release pack. It does not cover other platforms: CI runs Ubuntu and macOS on Python 3.12 to 3.14.
4. Without `DRY`, the same command then tags (`python-vX.Y.Z`, annotated), pushes the tag and creates the GitHub Release with `pythoncheck.pyz`, `pythoncheck.pyz.sha256`, the plugin archive, `release-pack-X.Y.Z.md` and `comfort-trail-X.Y.Z.json`. The prefix matters: no other flavour's workflow may run for a Python tag.
5. **`python-release.yml`** runs on the tag: it rebuilds the checker on a fresh runner and checks that the checksum in the Release equals its own. Watch it: `gh run watch`.
6. **Install the plugin** on your machine: `make plugin-install` (needs `claude` on PATH). It builds the marketplace under `~/.claude/local-marketplaces/pythoncheck` and adds or refreshes it, reinstalls `python-standard@pythoncheck`, runs the installed `check.py` on a reference file and confirms that the plugin is enabled. Then `/reload-plugins` in any open Claude Code session.
7. Check a download: `python3 -I pythoncheck.pyz version` from another folder, and `sha256sum -c pythoncheck.pyz.sha256`.

Steps 2 to 6 are one command, `make ship-release VERSION=X.Y.Z` (add `FLAGS="--first"`, `--dry-run` or `--no-install`): it bumps on a branch, merges the pull request, runs `make release`, watches `python-release.yml` and installs the plugin. It stops at the first failure and never reaches the tag before the gate has passed (`tools/ship_release.py`, Repository decision 002).

Only when Jon asks.
