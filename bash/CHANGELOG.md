# Changelog

Every change to a golden result is recorded here with what changed and why (PRD AC18). Versions follow the checker version in `bashcheck/version.py`. Changes after the baseline below are listed above it, newest first.

## Unreleased

No golden result changes.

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
