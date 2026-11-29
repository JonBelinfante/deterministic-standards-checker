# 020: The baseline moves to Bash 5.0, and every log line carries the time to the millisecond

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [What was deliberately not decided or built](#what-was-deliberately-not-decided-or-built)
- [Consequences](#consequences)

<!-- tocstop -->

Date: 13 November 2026. Accepted by Jon Belinfante, who asked for finer log times ("most operations take sub second duration") and, when given the choice, chose to raise the baseline to Bash 5. This is a standards decision (what "compliant" means) made under decision 010. It moves the Bash standard to **version 4**. The rule count stays 163; the clause count goes from 1,202 to 1,205.

## Context

Every log line had a time in Coordinated Universal Time (UTC) to the whole second (`date -u +%Y-%m-%dT%H:%M:%SZ`). The Product Requirements Document (PRD) and constitution P8 say only that every run is logged. The canonical `log` block fixed the resolution. Most operations in a script take less than a second, so lines in the same second could not be told apart by time.

A time to the millisecond needs a clock source, and none was portable under the Bash 4.4 baseline. `date +%N` is GNU and BusyBox only. On macOS, the Berkeley Software Distribution (BSD) `date` prints a literal `N`. `EPOCHREALTIME` is new in Bash 5.0, so VER-001 banned it.

## Decision

1. **The baseline is Bash 5.0**, not 4.4. A script may use anything in Bash 5.0 and nothing introduced after it.
   - The canonical version guard tests `< 500` and says `requires Bash 5.0 or later`.
   - VER-001's pinned table is now the list of things introduced **after** 5.0. Checked against the Bash NEWS file on 13 November: `EPOCHSECONDS`, `EPOCHREALTIME`, `BASH_ARGV0`, `wait -f` and the shopts `localvar_inherit`, `localvar_unset`, `progcomp_alias` and `assoc_expand_once` are 5.0, so they are no longer reported. Everything else in the table is 5.1 or later and stays (`SRANDOM`, the `@U @u @L @K @k` transforms, `wait -p`, `local -I`, `declare -I`, `trap -P`, `ulimit -R`, `source -p`, `read -E`, and the shopts of 5.1 to 5.3).
   - The builtin list (REQ-002) is unchanged: it equals `compgen -b` in Bash 4.4 and in Bash 5.3.20, so also in 5.0.
2. **The canonical `log` block** (and its small form) writes `YYYY-MM-DDTHH:MM:SS.mmmZ`, in UTC, from one read of `EPOCHREALTIME`:
   - `local now="${EPOCHREALTIME}"` and `local fraction="${now#*[.,]}"`: the separator is `[.,]` because `EPOCHREALTIME` follows the locale. Under `de_DE` it is a comma, as seen on the development machine;
   - `TZ=UTC printf -v stamp '%(%Y-%m-%dT%H:%M:%S)T' "${now%%[.,]*}"`: one clock read gives both parts, so the seconds and the milliseconds can never disagree at a second boundary. The time is UTC whatever `TZ` is (tried with `TZ=Asia/Tokyo`);
   - `line="${stamp}.${fraction:0:3}Z ${level} ${message}"`.
   The run-log file name keeps its whole-second stamp (`%Y%m%dT%H%M%SZ`): `mktemp` makes it unique, and the time inside each line is what matters.
3. **CFG-005** now lists `EPOCHREALTIME` and `EPOCHSECONDS` among the names Bash provides, so reading them inside a function is not a read of the environment. One new clause with a passing and a failing sample.
4. A small script's `log` no longer runs `date`, so such a script no longer lists `date` under `# Requires:` (REQ-003 reports a listed command that is never run). The reference script `hello.sh` is changed to match.

## What was deliberately not decided or built

- **No fallback for older Bash.** The version guard stops anything below 5.0 with a clear message, so the log block needs no `date +%N` fallback.
- **No microseconds.** Three digits, as asked for "milliseconds". `EPOCHREALTIME` has six; the rest is cut, not rounded, so the time never runs ahead of the clock.
- **No change to the checker.** `bashcheck` itself is Python and unaffected; the checker's version moves from 0.2.0 to 0.3.0 with the release of this change (`v0.2.0`, to standard version 3, was released the day before).
- **Other people's scripts are not converted.** Any script written to version 3 now fails VER-002 and the `log` comparison (CLI-009, TIR-003) until its two blocks are replaced. That includes the converted `pg-replication` scripts outside this repository.

## Consequences

- `bashcheck/data/rules.json` carries standard version 4 and the new VER-001 and CFG-005 texts. `docs/bash-standard.md` is regenerated and its prose updated. The canonical blocks in `bashcheck/canonical.py` and `standard/bash/canonical/` are replaced.
- Every script in the repository that carries those blocks was changed by a mechanical text replacement: the five reference scripts, the 24 reformatted copies, the golden samples that carry the blocks, `tests/portability/run-corpus.sh`, `tools/release.sh` and `tools/plugin-installer.sh`. The line numbers recorded in the golden `.expected` files and the reviewed snapshots still match, so no recorded result changed except as listed in the CHANGELOG.
- The release and installer scripts, their tests, the continuous integration (CI) macOS step and the plugin skill now require or say Bash 5.0. Homebrew's Bash is 5.x, as are Debian 10 and later, Ubuntu 20.04 and later, Alpine, and Git Bash.
- Older Bash is out of scope: Red Hat Enterprise Linux (RHEL) 8 and Debian 9 ship 4.4 or earlier. The earlier 4.4 runs of the portability corpus (decision 013) stay as history and are not repeated.
- Known gaps: the 5.0 baseline has been run on macOS with Bash 5.3 only. The Debian and Alpine runs of the converted portability harness, and a run on a real Bash 5.0, are still to be done.
