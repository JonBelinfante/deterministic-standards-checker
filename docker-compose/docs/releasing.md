# Releasing the Docker Compose checker

Owner: Jon Belinfante. Nothing here runs until he asks for a release. Decision 015.

1. **Write the CHANGELOG** under `## Unreleased` as you work.
2. **Bump**, on a clean tree on `main`: `make bump VERSION=X.Y.Z`. It raises the version in `composecheck/version.py`, the plugin manifest and the comfort snapshot, rolls `## Unreleased` into `## X.Y.Z (date)` and writes `docs/releases/X.Y.Z.md`. Run `make py-snapshot`, review the diff, commit and push (through a pull request). `make versions` says whether every place agrees. The root `README.md` also states the Compose version (the releases table and the example output). Raise it by hand in the same commit: a test fails until you do.
3. **Release**: `make release TAG=compose-vX.Y.Z DRY=--dry-run` first. It checks the tag and version places, that you are on a clean, pushed `main` and that the tag is free. It runs `make py-release` (the whole test pyramid: tests, line and branch coverage at 100 per cent, the comfort corpus, the single-file build and its release check, the reference run). It builds the plugin archive and the release pack. It does not cover other platforms or Python versions (test strategy, section 13, gap 1): run the suite there by hand first.
4. Without `DRY`, the same command then tags (`compose-vX.Y.Z`, annotated), pushes the tag and creates the GitHub Release with `composecheck.pyz`, `composecheck.pyz.sha256`, `compose-standard-plugin-X.Y.Z.tar.gz`, `release-pack-X.Y.Z.md` and `comfort-trail-X.Y.Z.json`. The prefix matters. The Bash release workflow runs on `v*.*.*` tags, and it must not run for a Compose release.
5. **`docker-compose-release.yml`** runs on the tag. It rebuilds the checker on a fresh runner and checks that the checksum in the Release equals its own. Watch it with `gh run watch`.
6. **Install the plugin** on your machine with `make plugin-install` (needs `claude` on PATH). It builds the marketplace under `~/.claude/local-marketplaces/composecheck`, then adds or refreshes it. It reinstalls `compose-standard@composecheck`, runs the installed `check.py` on a reference file and confirms the plugin is enabled. Then `/reload-plugins` in any open Claude Code session.
7. Check a download by running `python3 -I composecheck.pyz version` from another folder, and `sha256sum -c composecheck.pyz.sha256`.

Only when Jon asks (B-6).
