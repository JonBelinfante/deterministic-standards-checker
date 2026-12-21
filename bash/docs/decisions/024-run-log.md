# 024: The run log of a medium or large script is a traceable `.log` file that always ends neatly

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [What was deliberately not done](#what-was-deliberately-not-done)
- [Trade-offs the owner accepted](#trade-offs-the-owner-accepted)
- [Consequences](#consequences)
- [Build status](#build-status)
- [Released](#released)
- [Order of work](#order-of-work)

<!-- tocstop -->

Date: 15 November 2026. **Status: accepted by Jon Belinfante on 15 November 2026.** It was built on the branch `run-log-0.7.0` in small commits, each tested in a clean checkout, and released as `v0.7.0` on 15 November 2026. This is a standards decision under decision 010. It makes the Bash standard **version 7** and is to be released as **0.7.0** (there is no 0.6.0). It refines decision 023 (the runtime library): the work is in `runtime.sh`. **Neither the constitution nor the Product Requirements Document (PRD) changes.** P8 already says that larger scripts "write a new file for each run, so runs can be told apart and compared"; this decision makes that file traceable and its ending reliable.

## Context

Checked on 15 November 2026 against the current `runtime.sh` (version 6):

- The run log is created by `mktemp` with a random suffix: `rotate-logs.sh-20261115T094358Z.zUx0uk`. It does not end in `.log`, and nothing in the name or the file says which process made it. macOS `mktemp` cannot put a suffix after the `XXXXXX`. It made a file literally called `probe.XXXXXX.log`. The suffix therefore has to be added by renaming.
- Only WARN and ERROR reach the terminal. INFO is in the file only. The owner chose to keep that.
- The ERR trap and the EXIT trap end the log neatly for a failed command, for `die` and for `set -e`. For a signal, the log is wrong. A script killed by SIGTERM exits 143, but the log says `finished with status 0`. The two traps do not see the signal, and `$?` is 0 when the EXIT trap runs.
- `cleanup` removes temporary files (decision 023). The log's last line is written first, so a failure while removing them could leave the log without its ending.

## Decision

Scope: **medium and large scripts**, through `runtime.sh` (and the same text in a script that carries its own blocks). Small scripts keep their one-file log and are not changed.

**1. The file.** `start_run_log "$@"` creates `RUN_LOG_DIR/SCRIPT-UTCSTAMP-PID.log`, for example `rotate-logs.sh-20261115T094358Z-4321.log` (`PID` is `$$`, the process of the script). `mktemp` first creates `SCRIPT-UTCSTAMP-PID.XXXXXX` (private, mode 600, never a guessable name: SEC-001), and `mv` renames it to end in `.log`. The directory is still `RUN_LOG_DIR`, an optional environment value that defaults to the temporary directory.

**2. The trace record.** The first lines of the file say which execution this is. All are INFO:

```text
started SCRIPT (process PID)
user USER on host HOST
directory PWD, script PATH-AS-STARTED
options NAME NAME ... (N other arguments)
```

The user comes from `id -un`, the host from Bash's own `HOSTNAME`. Arguments: only the **names of options** (a word starting `-`, cut at any `=`) are written. The words that follow them, and every positional argument, are never written; they are only counted. This keeps secrets out of the log (OBS-007, P7): `--token SECRET` is recorded as `--token (1 other argument)`.

**3. Appending.** `log` is the only writer. It appends one line at a time with `>>`. Before `start_run_log` has run it writes to the terminal only. The terminal is unchanged. WARN and ERROR appear as they happen, on standard error.

**4. The end.** `cleanup` (the EXIT trap, unchanged name) calls the new `end_run_log "${status}"`. That function first removes everything in `CLEANUP_PATHS`. A failure is logged as WARN, and it does not stop the ending. It then writes the last line, `finished with status N after S seconds`. Finally, it prints `log: PATH` on standard error, so that the whole record can be shown with `cat`. If no log was started (a failure before `start_run_log`), only the temporary files are removed. The log itself is kept. Only the temporary files of the run are removed.

**5. Signals.** A new function `trap_signals`, called by the script after its two traps, installs traps for INT, TERM and HUP. They run `on_signal NAME`, which calls `die` with 128 plus the signal number and the message `interrupted by SIGNAME`. The normal exit path then runs. The log therefore ends with the true status (130, 143, 129), and the temporary files are removed.

**6. Early ends, summarised.**

| How the script ends | The last lines of the log |
| --- | --- |
| Normal end | `finished with status 0 after S seconds` |
| `die` | `ERROR message`, then `finished with status N ...` |
| A failing command (`set -e`) | `ERROR failed (status N) at line L in function: command`, then `finished with status N ...` |
| SIGINT, SIGTERM, SIGHUP | `ERROR interrupted by SIGTERM`, then `finished with status 143 ...` |
| SIGKILL, power loss | Nothing can be written. The log has **no** `finished` line, and the standard says that this means exactly that. |

**7. Rules (standard version 7).** OBS-001: the call is `start_run_log "$@"`, and the file is as described. OBS-005 and the canonical `cleanup`. OBS-004 and SUB-004: the traps become `ERR`, `EXIT`, then the call `trap_signals`. CLI-006: `>&2` is also allowed inside `end_run_log` (the path line). STX-004: the new canonical functions per tier, for scripts that carry their own copies. LIB-004 pins the new `runtime.sh`. **New OBS-008:** a medium or large script calls `trap_signals` after the two traps and before `main` (this makes 169 rules). The runtime's `# Requires:` becomes `date id mktemp mv rm`.

## What was deliberately not done

- **No `tee` command, no file descriptor kept open.** `log` writes the line twice with `printf`, as it does now. `exec` is banned (SUB-005), and the `tee` tool would add a dependency and a subshell.
- **No INFO on the terminal.** The owner chose to keep WARN and ERROR only, plus the path line at the end.
- **No setting for any of this.** The name, the trace lines and the traps are fixed text (PRD section 12).
- **No new header kind and no change for small scripts.**

## Trade-offs the owner accepted

- **A breaking change.** Every medium and large script changes: `start_run_log "$@"` and a `trap_signals` line, and an old `runtime.sh` fails LIB-004 until it is replaced. `tools/use_runtime.py` does the migration, including for scripts that import version 6 of the library.
- **A trap waits for a foreground command.** Suppose that only the script is sent SIGTERM (not its process group) while it waits for an external command, such as `sleep 30`. Bash then runs the trap when that command ends. Ctrl-C reaches the command and the script together, so the trap runs promptly there. The standard says so.
- **SIGKILL cannot be handled** (see the table).
- **`$$` is the process identifier (PID) of the main shell**, also inside a subshell. A reused PID within the same second would collide; the file would then be replaced. That is judged negligible.

## Consequences

- The design is section 3.13 of the [solution design](../design/bash-checker-solution-design.md). The tests are section 8.5 of the [test strategy](../design/bash-checker-test-strategy.md).
- Golden results change for OBS-001, OBS-005, OBS-004 and SUB-004. CLI-006 and STX-004 gain clauses. OBS-008 is new. Each is recorded in the CHANGELOG (AC18).
- The repository's own scripts: `tools/release.sh` and `tools/plugin-installer.sh` import one `tools/runtime.sh` (they were 362 and 311 lines, and are 241 and 190). The portability probe `tests/portability/run-corpus.sh` imports its own copy, `tests/portability/runtime.sh`, kept beside it. Its own copy of the blocks took it over the 400-line limit (LAY-010). A test finds every copy of `runtime.sh` in the repository and holds each to the standard's text.
- A guard test (`tests/test_docs_current.py`) checks that the counts and versions in the documents match the data. A commit that forgets its documents therefore fails.

## Build status

The following were built, one commit each.

- the decision and the design
- the documentation guard test
- the migration tool's `--refresh`
- `end_run_log` and the new `cleanup`
- `start_run_log "$@"` with the `.log` name and the trace lines
- signals (`on_signal`, `trap_signals`, OBS-008)
- the repository's own scripts importing `tools/runtime.sh`
- the read-through of every document, with the CHANGELOG written as one release
- the portability record on four platforms
- the version bump to 0.7.0

The portability probe imports its own copy of `runtime.sh` beside it. Its own copy of the blocks took it over the 400-line limit (LAY-010).

The upgrade path was tried on the real files of the `v0.5.0` tag. `use_runtime.py --refresh` brought the reference scripts, `tools/release.sh`, `tools/plugin-installer.sh` and the runtime library to conformity. The portability probe, which carries its own blocks, was then 442 lines. `use_runtime.py` (convert) plus a copy of `runtime.sh` made it conform. A test builds a version-6 project and upgrades it.

## Released

`v0.7.0`, 15 November 2026. The dry run passed on the commit that was released. `release.yml` rebuilt it on a clean runner, and the checksum matched. `41a66aa140f9de6af7bda7b8a5a3c664ebcf4d6de365e807c1ec2002751c26de` is the published one, the rebuilt one and the one pinned in the installed plugin's `check.py`. The installed plugin folder is byte-identical to the released tarball.

## Order of work

The work followed this order on the branch `run-log-0.7.0`, with one purpose per commit and the full suite green before each.

- this decision and the design
- the documentation guard test
- the migration tool
- `end_run_log`
- `start_run_log "$@"` and the name
- signals and OBS-008
- the repository's scripts
- read-through
- portability on four platforms
- the version bump to 0.7.0

The branch is pushed once, and its continuous integration (CI) is checked. It is then merged to `main`, keeping the commits. The release is cut from `main`.
