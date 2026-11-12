# Comfort corpus

Everyday scripts, each written completely to the Bash standard in `docs/bash-standard.md`, one or more for each tier. The tier is worked out by the checker, not declared. The checker must pass every file here with zero failures (PRD AC13). A rule that fails a script here is wrong until shown otherwise.

## Contents

| Script | Tier (inferred) | Own code | Total lines | What it is |
|---|---|---|---|---|
| `hello.sh` | Small | 18 | 81 | Prints a greeting. One optional positional value. The smallest realistic script. |
| `count-lines.sh` | Medium | 34 | 139 | Counts lines in text files. One required environment value. |
| `disk-check.sh` | Medium | 52 | 174 | Fails if a filesystem is too full. A numeric option, a threshold and a locale pin. |
| `rotate-logs.sh` | Medium | 94 | 236 | The reference example from the standard. Arrays, loops, a subshell, temporary files, cleanup and a configuration file. It also carries the large-only parts, to show the complete template. |
| `whole-script-proof.sh` | Large | 142 | 298 | Counts the lines in a directory tree by file extension and lists the largest files. Written to be inferred large, so it carries the large-only parts and is the only whole file the large-only rules (REQ-004, OBS-006) apply to. An associative array, temporary files, a pipeline, a configuration file and a numeric option. |

Own code is the script's lines outside the template (non-blank, non-comment). See "Script tiers" in the standard.

## How each was checked

- `bash -n` and ShellCheck: clean.
- A mechanical layout audit: no long lines, trailing whitespace, tabs, odd indents or stray blank lines. Every function is documented, defined before use and called. Every variable is read. In the large script, `Requires:` matches `require_commands`.
- Executed by the portability harness (`tests/portability/`, 27 checks covering the normal path, each error path, the failure trace, run logs, cleanup and the configuration file route): macOS 27.0.1 with Bash 5.3.20 and the system's own tools, Alpine with Bash 5.2.37, and Alpine with Bash 4.4.23, the baseline. All 27 passed each time.

Also run on Debian 13 with GNU tools and Bash 5.2.37 (27 passed, 12 November 2026). Not yet run: Git Bash. The checker passes every file here (`tests/test_golden.py`, AC13).

## What the corpus has shown

- A small script is about 80 lines in total, against about 146 before tiers. The template still outweighs the work (63 of 81 lines in `hello.sh`).
- A medium script is only about 10 lines lighter than the full set, because the main saving is the runtime command check. Medium's own-code limit is 99 lines, so its template is a smaller share of the whole.
- `whole-script-proof.sh` is large (142 lines of own code): the template is a small share of it, and every work function logs its start. It conforms to all 160 rules and has been run on macOS, Debian and Alpine with Bash 5.3, 5.2 and 4.4.

## To add

More short scripts from real everyday jobs (backup, health check, wait for a service, git housekeeping), a script that triggers each tier rule (TIR-001, TIR-002) as a failing case, and Dockerfile `RUN` fragments when that checker is designed.
