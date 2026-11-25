# Dockerfile decision 008. The Dockerfile checker ships as a Claude plugin, built like the Bash and Compose plugins

Status: **built 23 November 2026 at Jon's request (delivery plan P10-1); for Jon's review.** Follows Bash decision 019 and Compose decision 012.

## Decision

1. **Same paradigm as the other plugins.** The plugin `dockerfile-standard` carries no rules. It has two skills, a wrapper script and an optional hook:
   - `dockerfile-standard`: how to write a Dockerfile to the standard. A short `SKILL.md` with the one pattern for secrets and the way to move complex shell into a script; the standard and the four reference Dockerfiles load on demand.
   - `dockerfile-check`: how to run the checker and fix what it reports, stage by stage (Input, Format, Structure, Constructs), with the common fixes.
2. **The checker file is built, never committed.** `make plugin-build` builds `dockerfilecheck.pyz` (reproducible). It assembles the plugin in `dist/plugin/`, with the standard, the examples and the stage of every rule copied or generated from the repository. `tools/build_plugin.py` is the only build.
3. **The wrapper checks the file before it runs it.** `bin/check.py` (standard library only) compares the checker's Secure Hash Algorithm 256 (SHA-256) with the checksum file beside it and with a digest written into `check.py` at build time. It stops with exit 3 unless all three agree. `--verify SHA256` compares the checker with a checksum published in a release. It catches damage and a careless swap. It does not protect against someone who can rewrite the whole folder.
4. **The wrapper passes the checker's output through unchanged.** `--plan` only groups the same findings by stage and rule. There is no `--env-file`: this checker reads no environment file.
5. **The hook is optional and off by default.** It runs only when `DOCKERFILECHECK_HOOK=1` is set, and only for a written file named `Dockerfile`, `*.Dockerfile` or `Dockerfile.*`. Its report names rules, lines and constructs and never a value, as the checker's output does.
6. **The skills are tested.** Every Dockerfile example in the skills must conform to all 52 rules. Every rule the skills name must exist. Every family of the standard must be named.
7. **Installation.** `make plugin-install` builds the marketplace under `~/.claude/local-marketplaces/dockerfilecheck` and adds or refreshes it. It reinstalls `dockerfile-standard@dockerfilecheck`. It runs the installed `check.py` on a reference file and confirms the plugin is enabled. It needs `claude` on PATH and changes the user's Claude Code setup, so Jon runs it.

## Consequences

- `plugin/` (hand-written source), `tools/build_plugin.py`, `tools/plugin_install.py`, `make plugin-build`, `make plugin-install`, `tests/test_plugin.py` and `tests/test_plugin_skills.py` are added. `make py-release` includes the plugin build, and the release carries `dockerfile-standard-plugin-X.Y.Z.tar.gz`.
- The wrapper is outside `dockerfilecheck/` and imports nothing from it; the architecture test is unchanged. It is not counted in the line and branch gates, which measure the package.
- Not yet done: installing the plugin into Claude Code and running it live (as the Bash plugin was run on 13 and 14 November); a platform check of the wrapper on Windows.
