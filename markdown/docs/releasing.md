# Releasing the Markdown checker

Owner: Jon Belinfante. Nothing here runs until he asks for a release. The common method is in the repository's [docs/releasing.md](../../docs/releasing.md). The tag is `markdown-vX.Y.Z`, and only `.github/workflows/markdown-release.yml` runs on it.

Run every command from `markdown/` with Python 3.12 or later. The folder's Makefile has the targets `bump`, `versions`, `release`, `ship-release`, `plugin-install` and `py-release`, as the other flavours do. The steps below name the modules they run.

1. **Write the CHANGELOG** under its top heading as you work. Before the first release the heading is `## 0.1.0 (in preparation)`.
2. **Check the version places:** `python3.12 -B -m tools.bump_version --check`.
3. **Bump** on a clean tree: `python3.12 -B -m tools.bump_version --version X.Y.Z`. It raises the version in every place, rolls the CHANGELOG and writes `docs/releases/X.Y.Z.md`. For the first release add `--first`: it only dates the `in preparation` heading. It does not commit. Commit it through a pull request.
4. **Build and check the single file:** `make py-build`, then `make release-check`.
5. **Build the plugin:** `make plugin-build`.
6. **Dry run:** `python3.12 -B -m tools.release --tag markdown-vX.Y.Z --dry-run`. It does every check, test and build, and creates no tag, push or Release. It needs a clean `main` level with `origin/main`, and it runs `make py-release`.
7. **The release** is the same command without `--dry-run`. It tags, pushes the tag and creates the GitHub Release with `markdowncheck.pyz`, its `.sha256`, the plugin archive and the release pack.
8. **`markdown-release.yml`** rebuilds the checker on a clean runner and compares its checksum with the one on the Release. Watch it with `gh run watch`.
9. **Check a download:** `python3 -I markdowncheck.pyz version` from another folder, and `sha256sum -c markdowncheck.pyz.sha256`.

The repository rule "Release tags are fixed" must also cover `markdown-v*`. Jon adds that pattern in the repository settings.

Only when Jon asks.
