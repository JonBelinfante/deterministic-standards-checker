# Dockerfile decision 007. Release tools for the Dockerfile flavour, in Python

Status: **in the approved delivery plan (task P9-4, approved 21 November 2026)**. The plan asks for it to be written down here, for Jon to confirm with the first release.

## Decision

The Dockerfile flavour gets the release tooling the Compose flavour has (Compose decision 015), as its own copy (decision 003), written in Python with the standard library:

| Tool | What it does |
| --- | --- |
| `tools/bump_version.py` | Raises the version in every place (`dockerfilecheck/version.py`, the plugin manifest, the comfort snapshot) and rolls `## Unreleased` in the CHANGELOG. It writes `docs/releases/X.Y.Z.md`. `--check` says whether the places agree. |
| `tools/release_pack.py` | Writes `release-pack-X.Y.Z.md` (record, checksums, commit, machine) and `comfort-trail-X.Y.Z.json`. |
| `tools/release.py` | Checks versions and git state, and runs `make py-release`. Builds the plugin archive and the pack. Tags `dockerfile-vX.Y.Z` and pushes. Creates the GitHub Release. |
| `.github/workflows/dockerfile-release.yml` (`dockerfile-v*.*.*`) | Rebuilds on a clean runner and compares the published checksum. |

Makefile targets: `bump VERSION=`, `versions`, `release TAG= [DRY=--dry-run]`.

## Consequences

- The CHANGELOG has a `## Unreleased` section; a release is made by `make bump`, a commit, then `make release`. The first release, `dockerfile-v0.1.0`, is made from the version already in the tree (`0.1.0`). The CHANGELOG heading for that version is dated when Jon asks for the release. `make bump` serves the releases after it.
- The plugin archive and `plugin_install.py` came with the plugin (decision 008). The release carries `dockerfile-standard-plugin-X.Y.Z.tar.gz`, and `make bump` also raises the plugin manifest.
- Nothing changes under `bash/` or `docker-compose/`. The three release workflows have separate tag patterns (`v*`, `compose-v*`, `dockerfile-v*`), so none runs for another's tag.
- The tools are tested (`tests/test_release_tools.py`) against fakes; they are outside the package whose coverage is held at 100 per cent.
- A release is made only when Jon asks.
