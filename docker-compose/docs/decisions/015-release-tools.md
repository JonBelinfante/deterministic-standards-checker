# 015. Release tools for the Compose flavour, in Python

Status: **agreed by Jon, 20 November 2026** (asked to replicate what the Bash flavour has).

## Decision

The Compose flavour gets the release tooling the Bash flavour has, as its own copy (decision 001). The tools are written in Python with the standard library, because the flavour is Python and the Bash standard does not apply to it.

| Bash | Compose | What it does |
| --- | --- | --- |
| `tools/bump_version.py` | `tools/bump_version.py` | Raises the version in every place, rolls `## Unreleased` in the CHANGELOG, writes `docs/releases/X.Y.Z.md`; `--check` says whether the places agree |
| `tools/release_pack.py` | `tools/release_pack.py` | Writes `release-pack-X.Y.Z.md` (record, checksums, commit, machine) and `comfort-trail-X.Y.Z.json` |
| `tools/release.sh` | `tools/release.py` | Checks versions and git state, runs `make py-release`, builds the plugin archive and pack, tags `compose-vX.Y.Z`, pushes, creates the GitHub Release |
| `tools/plugin-installer.sh` | `tools/plugin_install.py` | Builds the marketplace, adds it to Claude Code, installs the plugin, runs the installed `check.py`, confirms it is enabled |
| `release.yml` (`v*.*.*`) | `docker-compose-release.yml` (`compose-v*.*.*`) | Rebuilds on a clean runner and compares the published checksum |

Makefile targets: `bump VERSION=`, `versions`, `release TAG= [DRY=--dry-run]`, `plugin-install`.

## Consequences

- The CHANGELOG has a `## Unreleased` section; a release is made by `make bump` then a commit then `make release`.
- The plugin archive is `compose-standard-plugin-X.Y.Z.tar.gz`; a release carries the checker, its checksum, the archive, the pack and the trail.
- Nothing changes under `bash/`. The two workflows have separate tag patterns, so neither runs for the other's tag.
- The tools are tested against fakes (`tests/test_release_tools.py`). They are outside the package, whose coverage is held at 100 per cent.

Update, 20 November 2026: the Bash flavour adopted the same Python tools (Bash decision 026), so both flavours release the same way.
