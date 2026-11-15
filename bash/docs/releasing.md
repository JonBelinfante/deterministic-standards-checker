# Releasing

How a version of the checker is made, in order. Every step is a command, and each command refuses to go on if something is wrong. The binaries are never kept in git: they live on the GitHub Release, with a **release pack** that says what each release is. (Decisions 013, 019, 020 and 022.)

## The steps

`tools/release.sh` and `tools/plugin-installer.sh` import the standard's runtime library, `tools/runtime.sh`, which must stay beside them (decision 024); a script started through a link or by a bare name from `PATH` would not find it. A test holds that file to the standard's text. Each run of either script writes a log file (the path is printed at the end), and the script's own refusals appear in it.

1. **Finish the work and commit it.** Everything that is in the release is committed and pushed, and CI is green. The `CHANGELOG.md` has the changes under `## Unreleased`.
2. **Choose the version** (see the table below) and raise it:
   ```
   make bump VERSION=0.4.0        # or: python3 -B -m tools.bump_version --version 0.4.0 [--dry-run]
   ```
   This needs a clean tree and a version higher than the current one. It changes `bashcheck/version.py`, `plugin/.claude-plugin/plugin.json` and the version statements in the READMEs, `CLAUDE.md` and the design document. It turns `## Unreleased` in the CHANGELOG into `## 0.4.0 (date)` and starts a new empty `## Unreleased`. It writes the release record `docs/releases/0.4.0.md`. It does not commit. If any place is not as expected it writes nothing. Read the diff.
3. **Commit and push the bump** (for example "release version 0.4.0") and wait for CI to go green. `make versions` says at any time whether every place agrees; a test fails if they do not.
4. **Release:**
   ```
   tools/release.sh --tag v0.4.0 --dry-run     # every check, test and build; no tag, no push, no release
   tools/release.sh --tag v0.4.0
   ```
   It checks the tag against the version files, that you are on `main` and level with `origin/main` with nothing uncommitted, and that the tag is not used. It runs the tests, builds the checker and the plugin, builds the release pack, pushes an annotated tag and creates the GitHub Release with the five files below. It needs Bash 5.0 or later and `gh` (logged in).
5. **CI checks the release.** The tag push starts `release.yml` (it installs the same test tools as `ci.yml`: shfmt 3.14.1 and, on Ubuntu, a German locale; without them its tests would fail, see `bash/README.md`, "Develop"). It rebuilds on a clean runner and checks that the checksum in the Release equals its own. Look at the run (`gh run list --workflow release.yml`).
6. **Install it** where you use it: `tools/plugin-installer.sh`, then `/reload-plugins`.

## Choosing the version

| Change | Raise |
|---|---|
| The Bash standard changes: a rule is added, removed or changed, or the baseline moves (its version goes up by one) | the minor number (0.3.0 to 0.4.0) |
| A new feature of the command line or the plugin, with no change to the standard | the minor number |
| A fix, or tooling, documents or tests, with no change to any verdict | the patch number (0.4.0 to 0.4.1) |
| An incompatible change to the command line, the verdict format or the exit codes (not used before 1.0) | the major number |

This is the rule that has been followed so far. The owner can change it.

## What a release carries

On the GitHub Release (the checksum is also in its notes):

| File | What it is |
|---|---|
| `bashcheck.pyz` and `bashcheck.pyz.sha256` | The checker, one file. Reproducible: any machine builds the same bytes. |
| `bash-standard-plugin-X.Y.Z.tar.gz` | The Claude plugin, with the checker built in. |
| `release-pack-X.Y.Z.md` | The release record plus the build: the tag, the commit, the checksums, the machine. |
| `comfort-trail-X.Y.Z.jsonl` | The trail of the five reference scripts: what every rule did on each, with no time, host or path, so a later build can be compared byte for byte. |

In git, forever: `docs/releases/X.Y.Z.md`, the release record written by the bump (version, date, counts of rules, clauses and tests, the CHANGELOG section, the decisions since the previous release, and what the release carries). The checksums are not in it, because they depend on the build; the pack on the Release holds them.

## Checking a release afterwards

- A download: `python3 bin/check.py --verify SHA256`, with the checksum copied from the Release notes, not from the download.
- Behaviour: run the trail again on the reference scripts (`python3 -B -m bashcheck check --root testdata/comfort --trail new.jsonl testdata/comfort/*.sh`) and compare it with `comfort-trail-X.Y.Z.jsonl`.

## If something goes wrong

- `tools/release.sh` refuses before it tags when a check, a test or the build fails; fix it and run it again.
- If the tag was pushed but the Release was not created, finish with `gh release create` by hand (the five files are in `dist/`), or delete the tag on `origin` and here and run the script again. Never move a tag: a fix is a new version.
- If `release.yml` reports different checksums, the build on the clean runner differs from yours. Do not publish; find out why first.
