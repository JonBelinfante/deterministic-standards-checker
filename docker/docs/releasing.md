# Releasing the Docker Compose checker

Owner: Jon Belinfante. Nothing here runs until he asks for a release.

1. Check the tree is clean and on `main` (after the feature branch is merged).
2. Update `composecheck/version.py` to the new version and `CHANGELOG.md` (move "not yet released" to the date).
3. `make py-release`. It runs the whole test pyramid in order and stops at the first failure: the tests, line and branch coverage (100 per cent each), the comfort corpus, the single-file build and its release check, and the reference run. See the test strategy, section 13. It does not cover other platforms or Python versions (section 13, gap 1): run the suite there by hand before the tag.
4. The checksum is in `dist/composecheck.pyz.sha256` (made by `make py-release`). The plugin is in `dist/plugin/` (also made by `make py-release`): install it by hand and run it once in Claude Code before the tag.
5. Run the file with only the interpreter from another folder: `python3 -I dist/composecheck.pyz version`.
6. Tag `compose-vX.Y.Z` and push the tag. The prefix matters: the Bash release workflow runs on `v*.*.*` tags, and must not run for a Compose release. The CI workflow builds and checks the file again on a fresh runner.
7. Publish the release with the file and its checksum. Only when Jon asks (B-6).
