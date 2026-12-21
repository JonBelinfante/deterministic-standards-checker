# 019: The Claude plugin is a thin plugin, and the checker file inside it is built, not committed

Date: 12 November 2026. Accepted by Jon Belinfante. This is a delivery decision that concerns AC16 and F8 of the Product Requirements Document (PRD). It is not a change to the standard: no rule, golden result or verdict changes.

## Context

AC16 asks for a thin Claude plugin that runs the checker and relays the verdict. The plugin must do three things for a Bash script. It must tell Claude what the standard requires before it writes, run the checker on demand, and give feedback that Claude can act on one step at a time. Three shapes were considered.

| Shape | Verdict |
| --- | --- |
| Claude Code plugin with two skills and an optional hook | **Chosen.** The checker is already a deterministic command line that takes files and prints JavaScript Object Notation (JSON), so nothing else is needed. |
| Model Context Protocol (MCP) server | Not now. It adds a running process and a protocol for no gain. It could be added later beside the plugin. It would serve clients other than Claude Code, over the same command line. |
| LangChain or another agent framework | No. Claude Code is the agent. A framework would add a second loop and runtime dependencies (decision 008). |

## Decision

1. **The plugin carries no rules and no opinions.** The rules stay in `bashcheck.pyz`. The plugin has two skills, one wrapper script and an optional hook.
   - `bash-standard`: how to write a Bash script that conforms. Short `SKILL.md`; the full standard and the reference scripts are loaded only when needed.
   - `bash-check`: how to run the checker and how to fix what it reports, in the order the checker reports it (input, format, structure, constructs).
2. **The checker file is built, never committed to git.** `dist/` stays out of git, so it is in no commit and not in the history. ("Not in git" is the claim. The project's page on GitHub does hold the release files, on its Releases page, beside the git repository. `git clone` does not download them, and whoever can open the project can open them.) `make plugin-build` builds `bashcheck.pyz` (reproducible, decision 013) and assembles the plugin in `dist/plugin/`. The standard, the reference scripts and the stage table inside the plugin are copied or generated from the repository at build time, so they cannot drift from the checker. A test fails if the plugin source and the checker disagree.
3. **The wrapper checks the file before it runs it.** `bin/check.py` (Python, standard library only) compares the Secure Hash Algorithm 256 (SHA-256) of `bashcheck.pyz` with the checksum file beside it and with a digest the build wrote into `check.py` itself. It stops with exit 3 unless all three agree. Replacing the checker therefore takes two changes, not one. This catches damage and a careless swap. It is **not** protection against someone who can rewrite the whole plugin folder: the digest and the checker travel together. That protection comes only from comparing against a checksum published with a release, which is a later step (consequences, last item). It passes the checker's output through unchanged, so the bytes equal those of the command line and of a pre-commit hook. `--plan` only regroups the same findings by stage and rule; it adds no rule and no judgement.
4. **The hook is optional and off by default.** `hooks/hooks.json` can run the wrapper after a write to a `.sh` file. It is installed with the plugin. It does nothing unless `BASHCHECK_HOOK=1` is set. The reason is that scripts outside the standard would only get noise.
5. **Release and deploy.** A release builds the plugin in continuous integration (CI) and attaches `bash-standard-plugin.tar.gz` and its checksum to the release. A person starts `tools/release.sh` by hand, and it runs the steps (checks, tests, build, tag, push, GitHub Release; `--dry-run` stops before the tag). A person installs from a local folder under `$HOME` with `tools/plugin-installer.sh`, which builds, adds the marketplace, installs and verifies (see the README). The installed plugin is a copy under `~/.claude/plugins/cache/`, so it is replaced by uninstalling and installing again. Publishing to a shared marketplace is a later step and would use a release branch, so `main` never holds a binary.

## Consequences

- `tools/build_plugin.py`, `plugin/` (the hand-written source), `make plugin-build` and `make plugin-install` are added, with `tests/test_plugin.py`.
- The architecture test is unchanged: the plugin is outside `bashcheck/` and imports nothing from it.
- The checker's own rules for Bash do not apply to the plugin: it holds no Bash (the wrapper is Python), so AC14 stays not applicable.
- The plugin has been tested on macOS only. Its contract is the checker's command line, so nothing in it depends on the platform; Linux and Git Bash are to be repeated with the other release steps.
- The plugin executes `bashcheck.pyz` with `python3` (the skills, the wrapper and, when switched on, the hook). The checker never runs the script it checks. The only automatic execution is the hook, which is off by default.
- Known gaps: the digest check does not stop a rewritten plugin folder (item 3). `check.py --verify SHA256` compares the checker file with the checksum published in a Release (added with `v0.3.0`+; it is a manual step for the person installing). `.github/workflows/release.yml` rebuilds on a tag and checks the Release. The plugin does not fix files itself (Claude does, from the findings). The hook cannot tell whether a script is meant to follow the standard. The first release (`v0.2.0`) was cut on 12 November 2026. By 14 November, `v0.3.0` to `v0.4.1` had followed. A published checksum therefore exists to verify against, but `check.py` does not do it yet.
