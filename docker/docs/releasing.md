# Releasing the Dockerfile checker

Owner: Jon Belinfante. Nothing here runs until he asks for a release. Dockerfile decision 007.

1. **Write the CHANGELOG** under `## Unreleased` as you work.
2. **Bump**, on a clean tree on `main`: `make bump VERSION=X.Y.Z`. It raises the version in `dockerfilecheck/version.py`, the plugin manifest and the comfort snapshot, rolls `## Unreleased` into `## X.Y.Z (date)` and writes `docs/releases/X.Y.Z.md`. Run `make py-snapshot` and review the diff. Commit and push the change through a pull request. `make versions` says whether every place agrees. The root `README.md` also states the Dockerfile version (the releases table and the example output); raise it by hand in the same commit: a test fails until you do. The first release, `0.1.0`, has no bump: the version is already in the tree, and its CHANGELOG heading gets its date.
3. **Release**: `make release TAG=dockerfile-vX.Y.Z DRY=--dry-run` first. It checks the tag and version places. It also checks that you are on a clean, pushed `main` and that the tag is free. It runs `make py-release` (the whole test pyramid: tests, line and branch coverage at 100 per cent, the reference Dockerfiles, the single-file build and its release check), and it builds the plugin archive and the release pack. It does not cover other platforms or Python versions (test strategy, section 13, gap 1). Run the suite there by hand first.
4. Without `DRY`, the same command then tags (`dockerfile-vX.Y.Z`, annotated), pushes the tag and creates the GitHub Release with `dockerfilecheck.pyz`, `dockerfilecheck.pyz.sha256`, `dockerfile-standard-plugin-X.Y.Z.tar.gz`, `release-pack-X.Y.Z.md` and `comfort-trail-X.Y.Z.json`. The prefix matters. The Bash release workflow runs on `v*.*.*` tags, and the Compose one runs on `compose-v*.*.*` tags. Neither may run for a Dockerfile release.
5. **`dockerfile-release.yml`** runs on the tag: it rebuilds the checker on a fresh runner and checks that the checksum in the Release equals its own. Watch it: `gh run watch`.
6. **Install the plugin** on your machine: `make plugin-install` (needs `claude` on PATH). It builds the marketplace under `~/.claude/local-marketplaces/dockerfilecheck` and adds or refreshes it. It reinstalls `dockerfile-standard@dockerfilecheck`. It then runs the installed `check.py` on a reference file and confirms that the plugin is enabled. Then `/reload-plugins` in any open Claude Code session.
7. Check a download: `python3 -I dockerfilecheck.pyz version` from another folder, and `sha256sum -c dockerfilecheck.pyz.sha256`.

Only when Jon asks.
