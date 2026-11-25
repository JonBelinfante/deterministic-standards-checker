# 012. The Compose checker ships as a Claude plugin, built like the Bash plugin

Status: **proposed.** It was built in phase 11 and awaits Jon's review. It follows decision 019 of the Bash checker, which is accepted.

## Decision

1. **Same paradigm as the Bash plugin.** The plugin `compose-standard` carries no rules. It has two skills, a wrapper script and an optional hook.
   - `compose-standard`: how to write a Compose file to the standard. Short `SKILL.md`; the standard and the comfort examples load on demand.
   - `compose-check`: how to run the checker and fix what it reports, stage by stage (Input, Format, Structure, Constructs).
2. **The checker file is built, never committed.** `make plugin-build` builds `composecheck.pyz` (reproducible) and assembles the plugin in `dist/plugin/`. It copies or generates the standard, the examples and the stage of every rule from the repository. `tools/build_plugin.py` is the only build; the plugin's tests fail if the source and the checker disagree.
3. **The wrapper checks the file before it runs it.** `bin/check.py` (standard library only) compares the checker's Secure Hash Algorithm 256 (SHA-256) with the checksum file beside it and with a digest written into `check.py` at build time. It stops with exit 3 unless all three agree. `--verify SHA256` compares the checker with a checksum published in a release. As for Bash, this catches damage and a careless swap. It does not protect against someone who can rewrite the whole folder.
4. **The wrapper passes the checker's output through unchanged.** `--plan` only groups the same findings by stage and rule; it adds no rule. `--env-file` is required, as on the command line.
5. **The hook is optional and off by default.** It runs only when `COMPOSECHECK_HOOK=1` is set, and only for a written `.yaml` or `.yml` file with a `.env` or `.env.example` beside it. Without an env file it says nothing rather than guess.
6. **Installation and release.** A person installs from a local folder with the Claude Code plugin commands, as the Bash plugin is installed. Publishing (a tarball on a GitHub Release, a Compose release workflow) is a later step, after the first release is cut by hand.

## Consequences

- `plugin/` (hand-written source), `tools/build_plugin.py`, `make plugin-build`, and `tests/test_plugin.py` (14 tests) are added. `make py-release` includes the plugin build.
- The wrapper is outside `composecheck/` and imports nothing from it; the architecture test is unchanged.
- The plugin is tested through its command line in a separate process, as Claude Code runs it. It is not counted in the line and branch gates, which measure the package.
- Not yet done: installing the plugin into Claude Code on this machine and running it live (the Bash plugin was run live on 13 and 14 November); a platform check of the wrapper on macOS and Windows (test strategy, section 13, gap 1).
