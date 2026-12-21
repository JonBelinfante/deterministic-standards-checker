# Bash checker

<!-- toc -->

- [Use](#use)
- [The Claude plugin](#the-claude-plugin)
- [Sharing code between scripts](#sharing-code-between-scripts)
- [Guarantees and limits](#guarantees-and-limits)
- [Develop](#develop)
  - [How it is tested](#how-it-is-tested)
  - [Adding a rule](#adding-a-rule)
- [What is not done](#what-is-not-done)

<!-- tocstop -->

The Bash flavour of the [deterministic standards checker](../README.md). It judges whether a Bash script is written to the [Bash standard](docs/bash-standard.md): 177 rules in 30 families, each tied to a principle in the [constitution](../docs/deterministic-standards-constitution.md). It never runs the script and never judges whether it works.

Version 1.2.0 · Bash standard version 9 · constitution version 1 · Python 3.9 or later, standard library only.

## Use

Run from this folder (`bash/`), with the source tree or with the single file.

```bash
python3 -m bashcheck check --root DIR [--config FILE] [--format text|json] [--trail FILE] FILE...
python3 -m bashcheck rules [--format text|json]
python3 -m bashcheck explain [--format text|json] RULE-ID
python3 -m bashcheck version
```

- `check` reads the named files, which must be inside `--root`. It prints one verdict. Paths in the output are relative to the root.
- `--trail FILE` also writes a record of every rule execution on every file, for lineage, proof of behaviour and audit (see **The trail** below). It is off by default.
- `rules` lists every rule, and `explain` prints one rule with its principle, reason and fix.
- Exit codes: `0` every file conforms, `1` at least one does not, `2` usage or input error, `3` internal error. A file that takes longer than 5 seconds to check is also an internal error and gets no verdict.
- You choose which files to check. The checker does not guess file types or search for files.

**The verdict.** Each finding has the file, line and column, the rule identifier (ID), the principle, what was found, why it matters and how to fix it. The header names the checker, its version, the standard version, the constitution version and the input list. A passing file reads "conforms to the Bash standard, version 9". The JavaScript Object Notation (JSON) form carries the same fields.

**The trail.** `--trail FILE` writes JSON Lines, one record per line. The first record is a `run` record (versions, thresholds, a hash of the rule data). Each file then has a `file` record (its size, its tier, whether it parsed, and its Secure Hash Algorithm 256-bit (SHA-256)) and one `rule` record for each of the 177 rules in ID order. Last, a `result` record includes a hash of the verdict. A rule is `clean`, `findings` (with the line and column of each) or `not-applicable` with a reason: `outside-tier`, `no-tree` (the file does not parse) or `nothing-to-check`. The trail has no time, host, user or absolute path, so the same inputs give the same trail byte for byte. It is written only after a complete run. A run that stops (exit 2 or 3) leaves no trail, and an old one is removed first. A trail that cannot be written is exit 2 and prints no verdict. It never changes the verdict or the exit code. About 160 lines for each file checked.

**Settings.** `--config FILE` takes one `name = integer` per line, with `#` comments. The eleven names are the limits in section 4 of the [standard](docs/bash-standard.md) (`max_line_length`, `max_function_lines`, `max_nesting_depth`, `max_list_chain`, `max_pipeline_stages`, `max_file_lines`, `max_elif_branches`, `max_heredoc_lines`, `max_function_params`, `max_small_lines`, `max_medium_lines`). An unknown or repeated name is an error. Settings cannot enable, disable or change a rule.

**The single file.** Download it with its checksum. Set `v` to a version from the
[Releases page](https://github.com/JonBelinfante/deterministic-standards-checker/releases) (Bash tags are `vX.Y.Z`):

```bash
v=X.Y.Z   # put the version here, for example 1.2.3
base=https://github.com/JonBelinfante/deterministic-standards-checker/releases/download/v$v
curl -fLO "$base/bashcheck.pyz" -O "$base/bashcheck.pyz.sha256"
shasum -a 256 -c bashcheck.pyz.sha256
python3 -I bashcheck.pyz check --root DIR FILE...
```

Or build it from a clone, in `bash/`. The `dist/` folder is not in git:

```bash
make py-build           # writes dist/bashcheck.pyz and dist/bashcheck.pyz.sha256
python3 dist/bashcheck.pyz check --root DIR FILE...
```

The build is reproducible, so the same source gives the same bytes on macOS and Linux. Check a download with the checksum file: `sha256sum -c bashcheck.pyz.sha256` (on macOS, `shasum -a 256 -c`).

## The Claude plugin

A thin Claude Code plugin ([decision 019](docs/decisions/019-claude-plugin-built-not-committed.md)) with no rules of its own. It has two skills and an optional hook:

- `bash-standard`: tells Claude how to write a conforming script. It starts from a reference script and reads the full standard only when needed.
- `bash-check`: runs the checker (`bin/check.py`) and tells Claude to fix the findings stage by stage. First, `check.py` verifies the SHA-256 of `bashcheck.pyz`. Claude then checks again after each group.
- Hook (off by default): after Claude writes or edits a `.sh` file, runs the check and sends the findings back. Switch it on with `BASHCHECK_HOOK=1` in the environment that starts Claude Code.

The checker file is built, never committed to git. The folder `dist/` is not tracked, so the file is in no commit and not in the history. Needs Python 3.9 or later and `make`. Releasing also needs `git`, `tar` and the GitHub command-line interface (CLI) `gh` (see **Release**).

**Build** (writes `dist/plugin/`, a marketplace holding the plugin):

```bash
make plugin-build
```

**Try it without installing**, for one session:

```bash
claude --plugin-dir dist/plugin/bash-standard
```

**Deploy to `$HOME` with one command.** `claude` must be on your PATH (for the macOS command-line install, see the Claude Code documentation). From this folder:

```bash
make plugin-install
```

It builds the plugin and its marketplace into `$HOME/.claude/local-marketplaces/bashcheck`. `MARKETPLACE_ROOT` changes the base folder. It adds the marketplace, or refreshes it if it is already added. It then installs the plugin, replacing an installed copy, and checks the result. The check runs the installed `check.py` on a reference script, which must report that it conforms. It also reads `claude plugin list --json`, where the plugin must be listed and enabled. Any failed step is exit 1 and says which. It is safe to run again. Then run `/reload-plugins` in any session that is already open. It is `tools/plugin_install.py` (Python, standard library; Bash decision 026).

**Deploy to `$HOME` by hand.** This builds the plugin into `$HOME/.claude/local-marketplaces/bashcheck` (or the folder you name), then you add it once in Claude Code:

```bash
python3 -B -m tools.build_plugin --install
claude plugin marketplace add "$HOME/.claude/local-marketplaces/bashcheck"
claude plugin install bash-standard@bashcheck
```

Inside a session the same steps are `/plugin marketplace add ...` and `/plugin install bash-standard@bashcheck`. The skills appear as `/bash-standard:bash-standard` and `/bash-standard:bash-check`, and Claude uses them when you write or check Bash.

**Update.** Run `make plugin-install` again and then `/reload-plugins` (or start a new session). Claude Code installs a copy of the plugin under `~/.claude/plugins/cache/`. So rebuilding the marketplace folder alone does not change the installed plugin. The script uninstalls and installs again. Bump `version` in `plugin/.claude-plugin/plugin.json` (and `bashcheck/version.py`) at each release.

**Remove.** `claude plugin marketplace remove bashcheck` (this also uninstalls the plugin), then delete the folder.

**Install the GitHub CLI.** `gh` is a dependency of `tools/release.py` only. The checker, the plugin and the tests do not need it. Install it once, then log in once:

```bash
brew install gh                  # macOS (Homebrew)
sudo apt install gh              # Debian and Ubuntu, if your release has it; otherwise follow https://github.com/cli/cli#installation
winget install --id GitHub.cli   # Windows
gh auth login                    # choose GitHub.com, HTTPS, and log in with the browser
gh auth status                   # must say you are logged in to github.com
```

The login needs permission to create releases on the repository (the default `repo` scope is enough). The tool stops if `gh` is not installed. Without a login, `gh release create` fails after the tag is pushed (see the notes below), so run `gh auth status` before the real run.

**Release.** A release is a git tag plus a GitHub Release holding the built files. The files are not in git. They are in no commit, `git clone` does not download them, and they add nothing to the clone size. GitHub stores them on the project's Releases page, beside the git repository. They are still on the project page, and whoever can open the project can open its Releases. The whole process, in order, is in [docs/releasing.md](docs/releasing.md). In short, raise the version with `make bump VERSION=X.Y.Z`, commit and push, and then `make release` publishes it. The bump changes every place that states the version, the CHANGELOG and a release record, all or nothing. It does not commit. Each release carries a pack, `release-pack-X.Y.Z.md` and `comfort-trail-X.Y.Z.jsonl`, besides the checker and the plugin. It needs Python 3.9 or later, `git`, `make` and the GitHub CLI `gh`, logged in (see **Install the GitHub CLI** below). Run it from this folder, on a clean `main` that is pushed, with the version already raised by `make bump` (every place that states it must equal the tag without its `v`; `make versions` checks):

```bash
make release TAG=vX.Y.Z DRY=--dry-run       # every check, test and build; no tag, no push, no release
make release TAG=vX.Y.Z                     # the same, then tag, push the tag and create the GitHub Release
python3 -B -m tools.release --tag vX.Y.Z --install-plugin    # and also install the plugin into $HOME
```

The tool does these steps in order and stops at the first failure. It checks that the tag is `v` and three numbers. It checks that every place that states the version agrees with it. It checks that you are on `main`, with nothing uncommitted and level with `origin/main`, and that the tag exists neither here nor on `origin`. It runs `make py-release` (the whole gate: the tests, line and branch coverage, complexity, the reference scripts, the standard's tables, the single-file build and its release check, and the plugin build). It packs the plugin archive `dist/bash-standard-plugin-X.Y.Z.tar.gz` and the release pack, creates an annotated tag and pushes it. It creates the Release with `bashcheck.pyz`, its checksum file, the plugin archive and the checksum in the notes. `RELEASE_BRANCH` and `RELEASE_REMOTE` change the branch and remote (defaults `main` and `origin`). Exit codes: 0 done, 1 a check or step failed, 2 usage error.

- Always do the `--dry-run` first. Tagging and publishing cannot be undone cleanly: never move a tag; a fix is a new version.
- If the push or the Release fails after the tag is pushed, the tag exists. Finish with `gh release create` by hand, or delete the tag on `origin` and here, and run the script again.
- The tool is Python (Bash decision 026) and is tested against fakes in `tests/test_release_tools.py`. The tag, push and Release steps were first run against a throwaway clone with a local remote and a stand-in `gh`, and then for real for each release.
- Only `bashcheck.pyz` is reproducible (decision 013), so its checksum is the one to publish and compare. A person using a release downloads the archive and unpacks it into a folder under `$HOME`. They add that folder as a marketplace, as in **Deploy** above. They then check `bashcheck.pyz` against the checksum in the Release notes (`shasum -a 256` on macOS, `sha256sum` on Linux). That check against a value published outside the plugin folder is the one the build-time digest cannot give.
- **Continuous integration (CI) also checks it.** `.github/workflows/release.yml` runs when a tag `v*.*.*` is pushed (and by hand for an existing tag: Actions, release, Run workflow). It rebuilds on a clean Ubuntu runner, runs the tests, and checks that the tag and both version files agree. If the Release already exists, it checks that the checksum in the Release notes equals its own build. The reproducible build makes this a real second opinion on the one made on your machine. If no Release appears after about two minutes, it creates one. The "creates one" path passed a test run on 29 November 2026, and the change that aligned its title and attachments has not been run end to end; the "checks the one that exists" path is the normal one.
- **Check a download against the published checksum.** Copy the 64-digit checksum from the Release notes (not from the downloaded folder), then run `python3 bin/check.py --verify SHA256` from the unpacked plugin. It exits 0 and says the file matches, or exits 3 and shows both values. This is the check against a value published outside the plugin folder; the build-time digest inside `check.py` cannot give it.

**Use it from a terminal**, without Claude:

```bash
python3 "$HOME/.claude/local-marketplaces/bashcheck/bash-standard/bin/check.py" --plan script.sh
```

Exit codes are the checker's (`--verify SHA256` compares the checker file with a published checksum: 0 matches, 3 does not, 2 bad usage). The plugin runs `bashcheck.pyz` with `python3`. Before it does, the wrapper requires the file's SHA-256 to equal both the checksum file beside it and a digest written into `check.py` at build time; if not, or if the file is missing, it is exit 3 and nothing is run. This catches damage and a careless swap. It does not catch someone who can rewrite the whole folder. Only a checksum published with a release will do that. Output without `--plan` is byte-identical to `python3 -m bashcheck check --format json`. If a run has not finished after 600 seconds, the wrapper gives no verdict and exits 3.

Done and not done: every release is published on GitHub with a tarball and the checksum in its notes (see the Releases page and `docs/releases/`). The plugin has run on macOS only. The install commands were run for real on 13 November (the skill loads and the installed `check.py` conforms a reference script); the hook was run live on 14 November with `BASHCHECK_HOOK=1` (a nested `claude -p` run writing a bad `.sh` file): the `PostToolUse` hook fired and ran the checker. The model received and quoted the findings.

## Sharing code between scripts

**Built (standard version 5, decision 021).** A script may import a library instead of copying code. A library is an ordinary `name.sh` file whose header says `# script-kind: library`. It has no shebang, no `set`, no `main`, no `exit` and no `trap`. It runs nothing when it is loaded. It holds only `readonly` constants and functions named `name::function`, where `name` is the file name without `.sh`. A script imports it with one top-level `source` line, after its other constants, in one of three forms:

| The path is relative to | Written | Notes |
| --- | --- | --- |
| The script (preferred) | `source "${SCRIPT_DIR}../common/text-tools.sh"` | Declare `readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"` straight after `SCRIPT_NAME`. It is the folder the script was started from, with its trailing `/` and not resolved through a soft link. |
| The current directory | `source './common/text-tools.sh'` | Works only when the script is started from the right folder; it fails loudly otherwise. |
| A directory the environment names | `source "${LIB_DIR}/text-tools.sh"` | The name ends `_DIR` and is imported in the environment block. |

Rules LIB-001 and LIB-002 check the form. The checker never opens, follows or evaluates the imported file (product requirements (PRD) F9): a library is checked as a file of its own, by listing it among the files you pass. What an imported function does is outside what the checker can see. Any other `source`, apart from the configuration file line, is still reported. See [decision 021](docs/decisions/021-library-imports.md).

**The standard's own functions in one library, `runtime.sh` (decisions 023 and 024, standard version 7).** `log`, `die`, `on_error`, `require_commands`, `require_integer`, `start_run_log`, `end_run_log`, `cleanup`, `on_signal` and `trap_signals`, and the state they use (`RUN_LOG`, `CLEANUP_PATHS`, `INTEGER_PATTERN`, `RUN_LOG_DIR`), are held once in a reserved library, so a script no longer copies them. The reference copy is [testdata/comfort/runtime.sh](testdata/comfort/runtime.sh).

- **Who uses it.** Medium and large scripts import `runtime.sh`; importing it makes a script at least medium (TIR-002). Small scripts keep their own `log` and `die`, because the constitution gives the smallest scripts a one-file log and the larger ones a new file for each run. A script that does not import it may still carry the blocks itself, copied exactly.
- **How it is imported.** Only as `source "${SCRIPT_DIR}runtime.sh"`, once, as the first library import (LIB-005), after `readonly SCRIPT_DIR=...`. No other form, because the others can point outside the project. A soft link is not resolved. So `runtime.sh` must sit beside the path that the script is started by. If it does not, the script stops at the import line with Bash's own message and status 1, before any log exists.
- **What the checker checks.** The file named `runtime.sh` is compared with the standard's text, word for word, comments and blank lines aside (LIB-004); each script's import line is checked as written. A passing script means "the import is correct", not "`log` is correct". **Your project** makes sure `runtime.sh` is in the repository and is passed to the checker in the same run as the scripts that import it (for example in a pre-commit hook or a CI step).
- **Why it is allowed.** The constitution's P6 forbids unseen code and hidden dependence. A library that is in the repository, checked by the same checker and named at the import line is seen code. Neither the constitution nor the PRD changed.
- **The log.** `start_run_log "$@"` creates `RUN_LOG_DIR/SCRIPT-UTCSTAMP-PID.log`, which is private (mode 600). Its name ends in `.log` and holds the script, the Coordinated Universal Time (UTC) start time and the process. Its first lines name the process, the user and host, the directory and script path, and the option names (never their values: `--token SECRET` is recorded as `--token`). At the end `end_run_log` removes the temporary paths, writes `finished with status N after S seconds` and prints `log: PATH` on standard error, so the whole record can be shown with `cat` (decision 024). The log is kept; only the temporary files are removed. `RUN_LOG_DIR` defaults to the temporary directory, which the system may clear. A project that wants to keep its logs sets it.
- **Signals.** The script calls `trap_signals` after its two traps. A SIGTERM, SIGINT or SIGHUP then logs `interrupted by SIGNAME` and ends the run with 143, 130 or 129. The log therefore ends with the true status, and the temporary files are removed. SIGKILL cannot be caught (no `finished` line), and a trap waits for a foreground command if only the script is signalled (decision 024, OBS-008).
- **The order in `main`.** `start_run_log "$@"` first, then the argument loop, the check of the positional arguments, `check_environment`, and (large scripts) `require_commands` with the `# Requires:` list (OBS-001, REQ-004). `--help` and a usage error therefore work on a machine that lacks one of the script's tools. `start_run_log` checks `date`, `id`, `mktemp` and `mv` itself.
- **Temporary directories.** `mktemp -d` works like `mktemp`: the result is added to `CLEANUP_PATHS` on the next statement, and nothing else may be added (ERR-004). `cleanup` removes everything in the list with `rm -rf` (ERR-005 accepts the array form `${list[@]:?message}`).
- **Libraries calling libraries.** A library that calls another library's function lists its stem in a `# Depends:` header line after `# Requires:`; the call needs no `# Requires:` entry (LIB-003). The checker checks the line, not that the file exists.
- **BAN-013** reports `-c` only when it is an option of the shell itself, so `bash ./tool.sh --flag -c "text"` passes and `bash -c "$cmd"` still fails.
- **Three conventions.** (1) ShellCheck cannot follow `source "${SCRIPT_DIR}..."`: write `# shellcheck source=./name.sh` above the import and set `source-path=SCRIPTDIR` in the project's ShellCheck configuration (HDR-005 allows it; it forbids only `shellcheck disable`). (2) `SCRIPT_DIR` has one form. Command substitution is not allowed in top-level constants, so `dirname` and `cd ... && pwd` are rejected. (3) A library may assume `log`, `die` and `SCRIPT_NAME` exist, because the importing script supplies them. The checker cannot verify that.
- **Existing scripts.** `python3 -B -m tools.use_runtime FILE...` removes the functions and state that are exactly the standard's text, adds `SCRIPT_DIR` and the import, and prunes `# Requires:`. It is a convenience outside the checker and judges nothing: run the checker on the result. Small scripts and scripts whose blocks were edited are left as they are.
- **Upgrading from 0.5.0 (standard version 6 to 7; breaking).** Run `python3 -B -m tools.use_runtime --refresh FILE...` on the scripts and on every copy of `runtime.sh` (add `--check` to see what it would change). It replaces only text that is exactly an earlier version's. The call becomes `start_run_log "$@"`. `trap_signals` is added after `trap cleanup EXIT`, and `runtime.sh` is replaced. A script that carries its own blocks also gets `end_run_log`, `on_signal` and `trap_signals`, and `id` and `mv` in `# Requires:`. Then run the checker. If a script that carries its own blocks is now over 400 lines (LAY-010), make it import the library instead: `python3 -B -m tools.use_runtime FILE`, and put a copy of `runtime.sh` beside it. Tried on the real files of the `v0.5.0` tag: they conform afterwards.

The decisions are [023](docs/decisions/023-runtime-library.md) (the library, released in 0.5.0) and [024](docs/decisions/024-run-log.md) (the run log, released in 0.7.0); the design is sections 3.12 and 3.13 of the [solution design](docs/design/bash-checker-solution-design.md) and the tests are sections 8.4 and 8.5 of the [test strategy](docs/design/bash-checker-test-strategy.md).

## Guarantees and limits

- Same rules, settings, files and version give byte-identical output: no environment, locale, hostname or network, and a stable order of files and findings. The only clock is the 5-second limit per file, which ends the run with exit 3 and no verdict and never changes a verdict.
- A file nested more than 64 levels deep fails under PRS-001 (decision 016). The checker never fails with a traceback on hostile input.
- Pass or fail only. A file that cannot be parsed fails under PRS-001; bytes that are not 8-bit Unicode Transformation Format (UTF-8) text, terminated by line feed (LF), fail under PRS-002.
- The input is never executed, sourced or evaluated. Nothing but the named files and the rule data is opened, and the only file ever written is the trail, when you name one.
- No inline waivers. A comment cannot disable a rule.
- One file at a time: no check looks across files. The content of a configuration file that a script reads is not checked.
- Interactive scripts (prompts, colour output) are outside the standard. See [Known gaps](docs/bash-standard.md) for the full list.

## Develop

**What the tests need besides Python 3.9 or later** (the checker itself needs only Python):

| Tool | Why | macOS | Ubuntu / Debian |
| --- | --- | --- | --- |
| Bash 5.0 or later | the tests that run real scripts (the runtime library, signals, the release and installer scripts) | `brew install bash` (the system one is 3.2) | already there (Ubuntu 24.04 has 5.2) |
| shfmt 3.14.1 | two tests compare the parser with it, an independent check | `brew install shfmt` | `go install mvdan.cc/sh/v3/cmd/shfmt@v3.14.1` (the apt package is an older version) |
| A German locale (`de_DE.UTF-8`) | one test checks the log time where the decimal mark is a comma | already there | `sudo apt-get install locales && sudo locale-gen de_DE.UTF-8` |

`gh` (the GitHub CLI) is needed only to cut a release, and Docker only for the portability runs on other systems. The CI workflows install the three tools above (`.github/workflows/ci.yml` and `release.yml`). **A missing tool skips its tests on your machine, with the reason, and fails them in CI.** GitHub sets `CI=true`. `tests/helpers.py` (`need`) turns the skip into a failure, so a green pipeline never means a check was skipped. With all three installed the suite has no skip.

```bash
make py-test      # every Python test (about a minute)
make py-test-log  # the same, with each test named; the output is also kept in logs/py-test-<UTC time>.log (not in git)
make py-run       # check the reference scripts: must report no findings
make py-branch    # line and branch coverage must both be 100 per cent: one traced run in four worker processes, about 3 minutes (JOBS=1 for one process; RECORD=--record refreshes tools/class_seconds.json); by the vendored covtrace, Repository decision 004
make py-docs      # rewrite the rule tables of docs/bash-standard.md from rules.json
make py-build     # dist/bashcheck.pyz and its checksum
make plugin-build # dist/plugin/, the Claude plugin with the checker built in (see The Claude plugin)
```

Run modules as `python3 -B -m ...` so no `__pycache__` is written into the repository.

| Where | What |
| --- | --- |
| `bashcheck/cli.py` | Arguments, output, exit codes. Nothing else. |
| `bashcheck/orchestrator.py` | Runs the rules over the files and orders the findings. |
| `bashcheck/rules/` | One class per rule, one or more modules per family; `registry.py` lists them. |
| `bashcheck/outline/` | The parser: text in, block tree out. A set of small modules (cursor, lexer, words, here-documents, one parser for each kind of command) joined by `parser.py`; it refuses more than 64 levels of nesting. |
| `bashcheck/deadline.py` | The time limit: five seconds for each file. The only place that reads a clock. |
| `bashcheck/trail.py` | The optional trail (`--trail FILE`): a record of every rule execution, rendered from the verdict. |
| `bashcheck/libraries.py` | Shared facts for LIB-001 to LIB-005 and the library parts of CFG-008, STX-001, STX-002, REQ-002, TIR-002 and STX-004. They cover the permitted forms of import, what counts as a call into an imported library, the `# Depends:` line, and the reserved `runtime.sh` (its name, its one import, and the names and state it supplies). |
| `bashcheck/names.py`, `effects.py` | Shared facts for NAM-006, NAM-007 and FUN-004: the pinned word lists, and what a function visibly does (deletes, stops a process, runs unseen code) |
| `bashcheck/layout.py`, `spacing.py` | The shared "where should each line be" behind FMT-001, 002, 004 and 005, and which rule names a line whose spacing differs from the print |
| `bashcheck/writes.py`, `statements.py` | Shared facts: the variables a statement sets, and where a statement sits and what a word assigns or expands |
| `bashcheck/commands.py` | Which command a simple command really runs (looks through `sudo`, `env`, ...) |
| `bashcheck/blocks.py`, `header.py`, `tier.py` | Shared facts: canonical blocks, the header, the size tier of a script |
| `bashcheck/verdict.py`, `describe.py` | The verdict and what `rules`, `explain` and `version` print |
| `bashcheck/catalogue.py`, `config.py`, `sources.py` | The rule data, the thresholds, the files |
| `bashcheck/data/rules.json` | Every rule's text, reason, fix and principles. The tables in the standard are generated from it. |
| `tests/` | Mirrors the package. `test_architecture.py` enforces what may import what. |
| `testdata/` | Golden samples (`golden/BSH-<ID>/pass`, `fail`, with `clauses.txt`) and the reference scripts (`comfort/`) |
| `plugin/` | The hand-written source of the Claude plugin: manifest, two skills, hook, the `bin/check.py` wrapper. `tools/build_plugin.py` adds the built checker, the standard and the reference scripts. |
| `tools/` | The standard document generator, the clause tools, snapshots, comparison with shfmt, the single-file build, the plugin build, the test log (`make py-test-log`) and `use_runtime.py`. `use_runtime.py` converts scripts that carry the standard's blocks to import `runtime.sh` (decision 023). With `--refresh`, it brings blocks of an earlier standard version up to date (decision 024; `tools/runtime_history.py` keeps the earlier texts). |
| `docs/` | The standard, the [solution design](docs/design/bash-checker-solution-design.md), the [test strategy](docs/design/bash-checker-test-strategy.md), the [definition of done](docs/definition-of-done.md) and the [decisions](docs/decisions/) (one short note per choice) |
| `CHANGELOG.md` | Every change to a golden result, with the reason |

### How it is tested

Each rule's text is split into clauses. Every clause has a passing and a failing sample under `testdata/golden/BSH-<ID>/`, with the expected `line:col` of each finding. Whole-file tests then check three things. The five reference scripts in `testdata/comfort/` pass every rule. A full run agrees with each rule on its own, and output is deterministic. See the [test strategy](docs/design/bash-checker-test-strategy.md) for the argument and for how each acceptance criterion (AC) is covered. The criteria run from AC1 to AC22. Platforms and Python versions are recorded in [decision 013](docs/decisions/013-single-file-build-and-cross-platform-proof.md) and `tests/portability/`.

### Adding a rule

1. Read the rule in `bashcheck/data/rules.json` (text, why, fix, tier scope). If the text leaves a case open, write the definition with an example and ask the standard's owner. What "compliant" means is the owner's decision (decision 010).
2. Write the golden cases first, by hand: `testdata/golden/BSH-<FAMILY>-<NNN>/pass/*.sh` and `fail/*.sh`, each with a `.expected` file listing `line:col` of that rule's findings (empty for a pass). One pair per clause (`clauses.txt` is built by `tools/make_clauses.py` from the rows in `tools/clauses/`).
3. Write the class in a module of its family, `bashcheck/rules/<family>.py` or `<family>_<topic>.py` (keep each under 500 lines; what a family's modules share goes in `<family>_shared.py`), named `Family` plus the number (BSH-ERR-004 is `Err004`). Subclass `Rule`, `TreeRule` or `CommandRule`, set `rule_id`, and return `Outcome(applicable, findings)`. Report where and what; the reason and fix come from the catalogue. Put shared facts in a named module, not inside a rule.
4. Add it to `bashcheck/rules/registry.py`. A new shared module must be added to the allowed imports in `tests/test_architecture.py`.
5. Add a test class in `tests/rules/test_<family>.py`: a passing case, failing cases, edge cases and applicability. Positions are 1-based lines and **byte** columns.
6. Run `make py-test`. The tests that count rules (`tests/test_registry.py`, `tests/test_cli.py`) need their numbers updated. The reference scripts (`make py-run`) must stay at zero findings.
7. Refresh the snapshots with `python3 -B -m tools.snapshot` and read the diff before keeping it. If a rule text changed, run `make py-docs`.
8. Add a `CHANGELOG.md` line for any change to a golden result.

## What is not done

- Windows (Git Bash) has not been run and is out of scope ([decision 005](../docs/decisions/005-version-1-0-0.md)). `tests/portability/run-corpus.sh` is ready to run there.
- The Python 3.10 to 3.13 runs on Linux and the cross-system checksum comparison of 12 November (decision 013) were made before the parser split, the limits and the trail. CI runs the suite on Ubuntu and macOS with Python 3.9. `release.yml` rebuilds each release on a clean runner and compares the checksum (it ran for `v0.4.1`; run it on demand with `gh workflow run release.yml -f tag=vX.Y.Z`). The full 3.9 to 3.14 matrix has not been repeated.
- `release.yml` creates the Release itself, with the same title and the same `LICENSE` and `NOTICE` attachments as `tools/release.py`, when none exists. That path passed a test run, and the change that aligned the title and the attachments has not been run end to end.
