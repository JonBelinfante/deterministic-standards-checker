# Changelog

Every change to a golden result is recorded here with what changed and why (PRD AC18). Versions follow the checker version in `bashcheck/version.py`. Changes after the baseline below are listed above it, newest first.

## Unreleased

Nothing yet.

## 0.7.0 (15 November 2026)

**The Bash standard is now version 7, with 169 rules: the run log of a medium or large script is a traceable `.log` file that always ends neatly** (decision 024; there is no 0.6.0). Neither the constitution nor the PRD changes, and small scripts are not affected. This is a **breaking** change for medium and large scripts: see *Upgrading from 0.5.0*.

### What you get

- **A file that can be traced to one execution.** `start_run_log "$@"` creates `RUN_LOG_DIR/SCRIPT-UTCSTAMP-PID.log` (for example `rotate-logs.sh-20261115T094358Z-4321.log`): `mktemp` makes it private (mode 600) and `mv` renames it so the name ends in `.log`. Its first lines say which execution it is: the process, the user and host, the directory and the script path, and the **names** of the options. The word after an option and every positional argument are only counted, so `--token SECRET` is recorded as `--token` and a secret cannot reach the log (OBS-007).
- **A log that always ends.** `cleanup` (the EXIT trap) calls the new `end_run_log`, which removes the temporary paths of the run (a failure is a WARN and does not stop it), writes the last line, `finished with status N after S seconds`, and prints `log: PATH` on standard error so the whole record can be shown with `cat`. Before, the last line was written first, so a failure while removing the temporary paths could leave the log without its ending. Temporary directories (`mktemp -d`) are removed too.
- **Signals.** A SIGTERM, SIGINT or SIGHUP now logs `interrupted by SIGNAME` and ends the run with 143, 130 or 129, so the log ends with the true status. Before, a script killed by SIGTERM was logged as `finished with status 0` while it exited 143. SIGKILL cannot be caught by any script, so a log with no `finished` line shows it; and if only the script is signalled while it waits for an external command, Bash runs the trap when that command ends (Ctrl-C reaches both and is prompt). The standard states both limits.

### Upgrading from 0.5.0

- **What changes in a script:** the call becomes `start_run_log "$@"`; a line `trap_signals` follows `trap cleanup EXIT` (after a blank line); `runtime.sh` is replaced by the new file; a script that carries its own copies of the blocks also gets `end_run_log`, `on_signal` and `trap_signals`, and `id` and `mv` in `# Requires:`.
- **One command does it:** `python3 -B -m tools.use_runtime --refresh FILE...` (add `--check` to see what it would change). It replaces only text that is exactly an earlier version's, so a block someone edited is left for the checker to report. It was run on the real files of the `v0.5.0` tag and they conform afterwards.
- **If a script that carries its own blocks is then over 400 lines (LAY-010):** run `python3 -B -m tools.use_runtime FILE` to make it import `runtime.sh`, and put a copy of `runtime.sh` beside it. The portability probe was one such case.
- **A script that imports `runtime.sh` must be started by a path.** The import is relative to the script, so a link or a bare name from `PATH` would not find the library.

### Rules and golden results that changed (AC18)

- **New rule OBS-008:** a medium or large script calls `trap_signals` after its two traps and before `main "$@"`; it also holds `on_signal` and `trap_signals` to the standard's text when a script carries them. Samples: call-after-the-traps-and-before-main, the-functions-are-canonical (passing); no-call, call-after-main, call-before-the-traps, call-with-an-argument, changed-on-signal, changed-trap-signals (failing).
- **OBS-001:** the call is `start_run_log "$@"`; the file name and the first lines are described. Its samples call `start_run_log "$@"`; one new failing sample (a bare call, `called-without-the-arguments`); the failing positions moved down because the function is longer.
- **OBS-005:** the first statement of `cleanup` must be `end_run_log "${status}"`, and a function named `end_run_log` must be the standard's text. Samples rewritten: logging `finished` directly now fails; wrong arguments and a changed `end_run_log` are reported.
- **CLI-006:** `>&2` is also allowed inside `end_run_log`. New passing sample.
- **STX-004:** a medium script also defines `end_run_log`, `on_signal` and `trap_signals`. The medium sample now misses six functions (`medium-needs-six-more`). The TIR-001 and TIR-002 samples that define a tier's functions gain them.
- **STX-001, STX-002, SUB-004, OBS-004, UNU-002:** the call `trap_signals` is allowed among the traps; the `trap` command inside `trap_signals` is not counted as one of the script's traps; a `trap` action that expands a variable (`"on_signal ${name}"`) still names the function it calls. New passing samples.
- **SEC-001:** the template given to `mktemp` may contain `$$` (`mktemp` adds the random part); in any other file name it is still reported. New passing sample.
- **LIB-004:** pins the new `runtime.sh`; its samples hold the new text.
- 169 rules, 1,293 clauses.

### Tools and tests

- **`tools/use_runtime.py`:** `--refresh` (above), with the earlier texts kept in `tools/runtime_history.py`; `convert` puts the import after the constants. 21 tests in `tests/test_use_runtime.py`, including an upgrade of a version-6 project that ends with every rule passing.
- **Behaviour tests with real Bash:** `tests/test_runtime_library.py` (a script that imports `runtime.sh` behaves like one with the text pasted in; the file name, mode, trace lines, no option value ever written, the end record) and `tests/test_runtime_signals.py` (real SIGTERM, SIGINT, SIGHUP and SIGKILL; a signal while a foreground command runs). The child of the signal tests starts with SIGINT at its default, because a process started from a background job inherits it as ignored and Bash cannot trap that.
- **A guard on the documents:** `tests/test_docs_current.py` reads the real rule, clause and family counts and the standard version, checks the sentences in the current documents that state them, and checks that every Markdown link resolves. A commit that changes a count without its documents now fails the suite.
- **Every copy of `runtime.sh`** in the repository is found and held to the standard's text (`tests/test_repo_scripts.py`).
- **The repository's own scripts:** `tools/release.sh` and `tools/plugin-installer.sh` import `tools/runtime.sh` (362 and 311 lines before, 241 and 190 now); the portability probe `tests/portability/run-corpus.sh` imports its own copy kept beside it (its own blocks took it over the 400-line limit). Each run of the first two leaves a log and prints its path.
- **Portability:** the 33-check corpus passes on macOS (Bash 5.3.20), Bash 5.0.18, Debian 13 (5.2.37) and Alpine 3.24 (5.3.9, BusyBox); a signal check (SIGTERM and SIGHUP) on the same four gives the same exit status, the same last log lines and no leftovers. Git Bash is still covered by reasoning.
- **A flaky test fixed:** `tests/test_trail.py` looked for the process number anywhere in the trail, and a short number can occur inside a SHA-256 (it failed the CI run on the `v0.5.0` tag on the digits `2209`). It now looks for it, and for the user and host names, only as whole tokens.

## 0.5.0 (14 November 2026)

**The Bash standard is now version 6, with 168 rules: the standard's own functions are held once in a reserved library, `runtime.sh`** (decision 023, accepted by the owner on 14 November 2026; it follows step 1 of decision 021). 42 clauses are added (1,278 in all). Neither the constitution nor the PRD changes. A script that carries its own copies of the blocks is still valid, so no existing script breaks except by the changes marked *breaking* below.

- **LIB-004 (new).** The file named `runtime.sh` declares `script-kind: library` and holds the standard's runtime library word for word (`RUN_LOG_DIR`, `INTEGER_PATTERN`, `RUN_LOG`, `CLEANUP_PATHS`, and `log`, `die`, `on_error`, `require_commands`, `require_integer`, `start_run_log`, `cleanup`). Comments and blank lines are not compared. STX-101 and STX-103 do not apply to it; CFG-005 lets it read `SCRIPT_NAME`; FLO-006 treats its `on_error` and `cleanup` as trap handlers.
- **LIB-005 (new).** A script imports it only as `source "${SCRIPT_DIR}runtime.sh"`, once, as the first library import, and defines none of its functions again and does not declare `RUN_LOG_DIR` or `INTEGER_PATTERN` (the library makes them read-only, so a second `readonly` would stop the script). Importing it makes a script at least medium (TIR-002), the functions it supplies count as defined (STX-004) and are not external commands (REQ-002, REQ-003), and the script must not declare `RUN_LOG` or `CLEANUP_PATHS` (OBS-002, ERR-007). ARR-003 and UNU-001 ignore the state it declares. `SCRIPT_DIR` and the import are template, not own code, so a script's tier does not change with the import.
- **LIB-003 (new).** A library that calls another library's `stem::function` lists the stem in `# Depends:` (after `# Requires:`; HDR-004 gives the order), the call is not an external command (REQ-002), and every stem listed is called. In a library a call to `log`, `die` or another runtime function is not an external command either. An executable has no such line.
- **OBS-001 and REQ-004 (changed, *breaking*).** `start_run_log` is the first statement of `main` (it used to follow `require_commands`). In a large script `require_commands` comes straight after the argument loop, the check of the positional arguments and `check_environment`, so `--help` and a usage error work when a tool is missing. Golden results: the passing samples `after-require-commands` and `straight-after-require-commands` of OBS-001 now fail (one is kept as a failing sample), and `require-commands-not-first` is removed; REQ-004's samples are rewritten around the argument loop and its failing samples report the call (or `main`).
- **The canonical `start_run_log` and `cleanup` (changed, *breaking*).** `start_run_log` checks `date` and `mktemp` itself (a `for` loop over `command -v`). `cleanup` removes with `rm -rf -- "${CLEANUP_PATHS[@]:?no paths to remove}"`, so a directory made with `mktemp -d` is removed too (the old `rm -f` left it behind). The reference scripts, the standard's example, the repository's own scripts and every golden sample that carries these functions were updated.
- **ERR-004 (changed).** Nothing but the result of a `mktemp` may be added to `CLEANUP_PATHS`, because the clean-up now removes recursively. Golden result: `different-variable-added` reports a second finding (the append of a path that did not come from `mktemp`); new failing sample `another-path-added`.
- **ERR-005 (changed).** An array target is guarded as `${list[@]:?message}` (new passing sample `guarded-array`, failing sample `unguarded-array`).
- **BAN-013 (changed).** `-c` is reported only when it is an option of the shell itself, before the first word that is not an option (the script, or a script held in a variable). `--` ends the options; `-o`, `+o`, `-O`, `--rcfile` and `--init-file` take a value. `bash ./tool.sh --flag -c "text"` used to be reported and now passes; `bash -c`, `sh -c`, `bash -ec` and `bash -o pipefail -c` are still reported.
- **The reference scripts.** `testdata/comfort/runtime.sh` is new. `count-lines.sh`, `disk-check.sh`, `rotate-logs.sh` and `whole-script-proof.sh` now import it; `hello.sh` (small) keeps its own `log` and `die`. The standard's example stays self-contained. `whole-script-proof.sh` builds its listing file from the report path instead of `RUN_LOG_DIR`.
- **`tools/use_runtime.py` (new, outside the checker).** Converts a script that carries the standard's blocks exactly: removes them and their state, adds `SCRIPT_DIR` and the import, prunes `# Requires:` and the `require_commands` list.
- **Tests.** `tests/test_runtime_library.py` (8) runs a script that imports `runtime.sh` and the same script with the text pasted in, and compares exit status, standard error and output, the run log and what is left on disk; it also covers `--help` with a tool missing, a missing library and a soft link. `tests/rules/test_lib.py` gains the LIB-003 to LIB-005 classes. The 33-check portability corpus passes with the rewritten scripts on macOS (Bash 5.3.20), Bash 5.0.18, Debian 13 (5.2.37) and Alpine 3.24 (5.3.9).
- **Documents.** The standard (the checklist, the shape, the LIB section, the tier text, the history), the solution design (section 3.12), the test strategy (section 8.4), decision 023, the README section "Sharing code between scripts", and the `bash-standard` skill describe the change.


## 0.4.1 (14 November 2026)

**Documentation only: the standard is easier to read. No rule, golden result or verdict changes.**

- **New section "What every executable must do"** at the top of `docs/bash-standard.md`: one table of requirements with the rules that check each (help, exit codes, `main`, logging, traps, header, quoting), so a reader no longer has to find them across the families.
- **The version history moved** from the opening status line to a new section 7. The status line is now two sentences.
- **Stale statements corrected:** the portability harness is 33 checks (it said 27); "draft" removed from the Why wording and Appendix A; the decisions of 13 and 14 November (standard versions 4 and 5) are listed, and the 12 November entry no longer says the standard is version 3.
- **The `bash-standard` skill** has a new "Command line" rule of thumb (help, exit codes, standard output and error).

## 0.4.0 (14 November 2026)

**The Bash standard is now version 5, with 165 rules: an executable may import a library** (decision 021, step 1 of 2). 31 clauses are added (1,236 in all). A script with no import is unaffected, and all five reference scripts still conform. What changed:

- **LIB-001 and LIB-002 (new).** A library is imported only by a top-level `source "PATH"` line in one of three forms: relative to the current directory (`source './common/text-tools.sh'`, starting `./` or `../`), relative to the script (`source "${SCRIPT_DIR}../common/text-tools.sh"`), or relative to a directory the environment names (`source "${LIB_DIR}/text-tools.sh"`, the variable ending `_DIR` and imported in the environment block). `readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"` is declared once, after `SCRIPT_NAME`, by a script that uses it; it is the starting folder with its trailing `/` (empty for a bare name), from parameter expansion alone.
- **A library is named `name.sh`, like any script (owner's decision).** NAM-005 has one pattern for both kinds and the kind comes only from the header; a name ending `.lib.sh` is now reported. STX-103's prefix is the file name without `.sh`. **Changed golden results:** NAM-005 (two clauses and three samples replaced).
- **BAN-005 changed.** The path given to `source` is one quoted string: double quotes when it expands, single quotes when it does not (QUO-004). **Changed golden result:** a single-quoted path was reported and now passes.
- **CFG-008, STX-001, STX-002, REQ-002** each gained one part: a correct import is LIB-001's and not a stray `source`; library imports are an element of the top-level order and a permitted top-level command; a call `stem::function` into an imported library is not an external command.
- `tests/test_library_import.py` builds an executable and a library in separate folders: both conform, the script runs from four working directories, the current-directory form fails from another folder, the environment form follows its variable, and a missing library stops the script.
- Not built: step 2, moving the standard's own blocks (`log`, `die`, ...) into one shared library. It needs decisions from the owner (see decision 021).

Also unreleased, not rule changes:

- **The version is raised by one command, and every release carries a pack** (decision 022). `make bump VERSION=X.Y.Z` (`tools/bump_version.py`) refuses a version that is not higher, a dirty tree and an empty Unreleased section, changes the version in every place that states it, rolls the CHANGELOG and writes `docs/releases/X.Y.Z.md`, all or nothing; `make versions` checks that the places agree, a test does the same, and `tools/release.sh` refuses to tag if they do not. `tools/release_pack.py` builds `release-pack-X.Y.Z.md` and `comfort-trail-X.Y.Z.jsonl`, which `tools/release.sh` and `release.yml` attach to the GitHub Release. The process is in `docs/releasing.md`. `tests/test_cli.py` reads the version instead of a typed number.

- **`check.py --verify SHA256`** in the plugin compares `bashcheck.pyz` with the checksum published in a Release (exit 0 match, 3 no match, 2 bad usage). Tests added.
- **`.github/workflows/release.yml`**: on a pushed tag `v*.*.*` (or by hand for an existing tag) CI rebuilds on a clean runner, runs the tests, checks the tag against both version files, and either checks that the Release's checksum equals its own build or creates the Release. Not yet run (it needs to be pushed first).
- **The plugin hook was run live (14 November 2026)** in a nested `claude -p` run with `BASHCHECK_HOOK=1`: the `PostToolUse` hook fired on a written `.sh` file and the model received the checker's findings.
- **The 18 pg-replication scripts were converted to standard version 4** (outside this repository): the version guard and `log` replaced, the project's `lint.sh` gate (bash -n, ShellCheck, the standard) passes, and its README says Bash 5.0.
- **Evidence on the new baseline (14 November 2026).** The 33-check portability corpus passes on macOS (Bash 5.3.20), on a real Bash 5.0.18 (Docker `bash:5.0`, BusyBox), on Debian 13 (Bash 5.2.37) and on Alpine 3.24 (Bash 5.3.9). The canonical `log` line was run on Bash 5.0.18 with `TZ=Asia/Tokyo` and gave UTC to the millisecond. `bashcheck.pyz` built on macOS, on Linux with Python 3.9 and with Python 3.13 gives the published checksum `db6f66e8...`.

## 0.3.0 (13 November 2026)

Released as `v0.3.0` on GitHub on 13 November 2026 (`bashcheck.pyz` SHA-256 `db6f66e8fd0a0174bd1f3a8ed6cf4db57a5000fa852b97dd3f593b230a418010`). The version moves from 0.2.0 (released 12 November 2026 with standard version 3 and the Bash 4.4 baseline; the baseline entry below) to 0.3.0 because the Bash standard changed to version 4.

**The Bash standard is now version 4: the baseline is Bash 5.0 and every log line carries the time to the millisecond** (decision 020). No rule is added (163 rules; 1,205 clauses, +3). A script written to version 3 now fails, and can be fixed by replacing two blocks. What changed:

- **Baseline Bash 4.4 becomes 5.0.** The canonical version guard tests `< 500` and says `requires Bash 5.0 or later`, so a version 3 script fails VER-002. VER-001's table is now what came **after** 5.0: `EPOCHSECONDS`, `EPOCHREALTIME`, `BASH_ARGV0`, `wait -f` and the shopts `localvar_inherit`, `localvar_unset`, `progcomp_alias` and `assoc_expand_once` are accepted (checked against the Bash NEWS file). The rest of the table is unchanged. Four golden samples were changed, six added or renamed, and one test added.
- **The canonical `log` (full and small forms) writes `YYYY-MM-DDTHH:MM:SS.mmmZ`** from one read of `EPOCHREALTIME` (it was whole seconds from `date`). It is UTC whatever `TZ` is, and it copes with a decimal comma in the locale. The run-log file name keeps its whole-second stamp. A script written to version 3 fails CLI-009 or TIR-003 until its `log` is replaced. `tests/test_log_time.py` runs the block and reads the line back.
- **CFG-005** (text and one new clause): `EPOCHREALTIME` and `EPOCHSECONDS` are names Bash provides, so reading them in a function is allowed.
- **A small script no longer lists `date`** under `# Requires:` when its `log` was the only user (REQ-003); `hello.sh` and its copies changed.
- Every script in the repository that carries the two blocks was changed by a text replacement (five reference scripts, 24 reformatted copies, the golden samples with the blocks, the portability harness, `tools/release.sh`, `tools/plugin-installer.sh`). Every recorded finding position and every snapshot still matches. The five reference scripts conform to all 163 rules.
- The release and installer scripts, their tests, CI and the plugin skill now say Bash 5.0. Not yet done: the Debian and Alpine runs of the converted portability harness on the new baseline, a run on a real Bash 5.0, and converting the `pg-replication` scripts (they were written to version 3).

**The Bash standard is now version 3, with 163 rules** (decision 018). A script that conformed to version 2 is now judged by three more rules, and can fail them (see the first item). No existing golden result changes: every one of the 1,179 earlier clauses gives the same result, the reviewed snapshots are byte-identical, and the five reference scripts conform to all 163 rules. What changed:

- **Three new rules on function names**, with 23 clauses (a passing and a failing golden sample each), taken from the owner's request that names be self-describing and that a name which promises only to read must not delete:
  - **NAM-006**: every word of a function name has three or more letters or is one of fifteen short words (`db`, `id`, `ip`, `of`, ...); `x1`, `hr`, `do_it` and `_ts` fail. A single-letter name stays NAM-004's.
  - **NAM-007**: no vague word (`stuff`, `thing`, `foo`, `helper`, `util`, `func`, ...). `tmp` and `temp` are allowed.
  - **FUN-004**: a function whose name starts with a read verb (`check`, `count`, `find`, `get`, `has`, `is`, `list`, `print`, `read`, `report`, `show`, `validate`, `verify`) must not delete (`rm`, `find -delete`, `find -exec rm`, ...), stop a process (`kill`, `pkill`, `killall`; `kill -0` and `kill -l` are allowed) or run code the checker cannot see (`eval`, `source`, `.`, a command word that is not plain text), directly or through functions it calls in the same file.
  - The word lists are pinned in two new shared modules, `bashcheck/names.py` and `bashcheck/effects.py`, and a test keeps them equal to the words printed in the rule texts. No language model is used. A function name does not have to start with a verb.
  - Known gap: an external program is opaque (`docker rm`, a `psql` that inserts a row), and writing a file is not an effect yet.
- The verdict header, `rules` and `version` now say "Bash standard version 3", and the rule count is 163. The shared verdict sample files are unchanged: they hold hand-made numbers of their own.
- The parser is split from one 1,000-line class into small modules with one job each (cursor, lexer, words, here-documents, one parser for each kind of command, joined by `parser.py`). No behaviour changes. The parser package is covered line for line by the tests.
- A file nested more than 64 levels deep now fails under PRS-001 (`nested more than 64 levels deep`). Before, a deeply nested file made Python fail with a `RecursionError` traceback and exit code 1 (decision 016).
- Checking one file now takes at most 5 seconds. A file over the limit ends the run with exit 3 and no verdict (decision 015, PRD v1.4).
- WSP-007, STX-001 and CFG-006 no longer take time that grows with the square of the file. The finding for every sample script is unchanged (the output on 1,672 sample scripts is byte-identical); only the time changes. The lookup behind WSP-007 is shared with the LAY and WSP rules that ask whether an offset is inside a quoted string or a here-document.
- New option `check --trail FILE` writes a record of every rule execution on every file (decision 017, PRD v1.5, F11 and AC22). Without it nothing changes: the verdict on the 1,672 sample scripts is byte-identical with and without it. The trail has no time, host or absolute path, and is written only after a complete run. FLO-006 can never be reported as applied and clean, because it is applicable only when it has a finding; this is unchanged and now visible.
- The repository's own Bash script, the portability harness `tests/portability/run-corpus.sh`, is now written to the standard (it had 354 findings and now has none; it is a large script of 381 lines) and a test keeps it so. Its 33 checks, their labels and their order are unchanged, and on macOS its output is identical to the original's apart from the platform line, for a passing run and for a run where every check fails. Its environment variables are now `WORK_DIR` and `CORPUS_DIR` (they were `W` and `D`), and the platform line comes from Bash (`BASH_VERSINFO`) instead of `uname`. It has been run on macOS only since the change: the Debian and Alpine runs are still to be repeated.
- Developer tooling, not part of the checker: `make py-test-log` runs the tests with each test named and keeps the output in `logs/` (not in git). The test suite grew from 1,050 to 1,261 tests.
- **The Claude plugin** (decision 019, AC16): `plugin/` (two skills, an optional hook, the `bin/check.py` wrapper that verifies the checker's SHA-256), `tools/build_plugin.py`, `make plugin-build` and `make plugin-install`, and `tests/test_plugin.py`. No golden result changes. The checker file inside the plugin is built, not committed. `tools/release.sh --tag vX.Y.Z [--dry-run]` checks, builds, tags and publishes a release, and `tools/plugin-installer.sh` builds, adds, installs and verifies the plugin in Claude Code; both are written to the Bash standard and a test keeps them so.
- Documents: PRD v1.4 (the time limit) and v1.5 (the trail; F11, AC3 and AC22), a clarified constitution P8 (the version stays 1), decisions 015, 016 and 017, and the solution design and test strategy brought up to date.

## 0.2.0: first release, the Python checker (baseline)

- 160 rules in 28 families, one class each, against Bash standard version 2 (decision 011) and constitution version 1. Standard library only (decision 008).
- Every rule rests on the approved definitions and on a passing and a failing golden sample for every clause of its text: 1,179 clauses, reviewed with the owner (decision 010).
- Behaviour settled in that review, so that the golden samples and the rule texts agree:
  - OBS-002 also reports `read`, `printf -v`, `mapfile` and `for` writes to `RUN_LOG` outside `start_run_log`.
  - BAN-009 reports a pipe into a shell written with a path (`| /bin/bash`). BAN-010 reports `${!array[0]}`; the index list `${!array[@]}` stays allowed.
  - PLT-001 does not report `readlink -f` or `sort -V`: Appendix A, run on macOS, Debian and Alpine, showed both work everywhere. `readlink` and `sort` left the portability list, so FUN-003 no longer reports a function of either name.
  - The VER-001 table was checked against the Bash NEWS file for 5.0 to 5.3: `GLOBSORT`, `declare -I`, `ulimit -R`, `source -p`, `. -p`, `read -E` and `progcomp_alias` added, and `compat50` to `compat53` removed (they are not `shopt` names).
  - Rule texts clarified: CFG-003, CFG-004, FLO-010, OPT-002, PLT-004, PLT-005, PRS-001, HDR-005 and SEC-005.
- Five reference scripts in `testdata/comfort/` (small, medium and large) pass every rule, including `whole-script-proof.sh`, the large one. The portability corpus (33 checks) passes on macOS, Debian, Alpine and Bash 4.4.
- Single-file build, `dist/bashcheck.pyz`, with identical bytes on macOS and Linux and on Python 3.9 to 3.13 (decision 013).
