# Bash standard

<!-- toc -->

- [What every executable must do](#what-every-executable-must-do)
- [1. What good looks like](#1-what-good-looks-like)
  - [The shape at a glance](#the-shape-at-a-glance)
  - [This example is the reference format](#this-example-is-the-reference-format)
  - [Where each rule family shows up](#where-each-rule-family-shows-up)
  - [Rules satisfied by absence](#rules-satisfied-by-absence)
- [2. Every rule carries its reason and its coaching](#2-every-rule-carries-its-reason-and-its-coaching)
- [3. Rule families and IDs](#3-rule-families-and-ids)
  - [Script tiers](#script-tiers)
  - [PRS: input](#prs-input)
  - [HDR: header and declared kind](#hdr-header-and-declared-kind)
  - [TIR: script tiers](#tir-script-tiers)
  - [REQ: declared dependencies](#req-declared-dependencies)
  - [CLI: the command-line contract](#cli-the-command-line-contract)
  - [RUN: the runtime baseline (VER, OPT, LOC)](#run-the-runtime-baseline-ver-opt-loc)
  - [ERR: failure handling](#err-failure-handling)
  - [OBS: observability (P8)](#obs-observability-p8)
  - [CFG: configuration kept outside the code (P7)](#cfg-configuration-kept-outside-the-code-p7)
  - [LIB: library imports](#lib-library-imports)
  - [SEC: security shape](#sec-security-shape)
  - [PLT: platforms (Linux, macOS, Git Bash, containers)](#plt-platforms-linux-macos-git-bash-containers)
  - [Platform support](#platform-support)
  - [QUO: quoting](#quo-quoting)
  - [BAN: banned constructs](#ban-banned-constructs)
  - [PIP: pipelines, chains and xargs](#pip-pipelines-chains-and-xargs)
  - [FLO: if, case and loops](#flo-if-case-and-loops)
  - [ARR: arrays and lists](#arr-arrays-and-lists)
  - [FUN: functions](#fun-functions)
  - [HDC: here-documents](#hdc-here-documents)
  - [SUB: subshells, background jobs and signals](#sub-subshells-background-jobs-and-signals)
  - [NAM: naming](#nam-naming)
  - [LAY: layout](#lay-layout)
  - [FMT: indentation and placement](#fmt-indentation-and-placement)
  - [WSP: unnecessary whitespace](#wsp-unnecessary-whitespace)
  - [UNU: unused code](#unu-unused-code)
  - [STX: whole-script structure (executables)](#stx-whole-script-structure-executables)
  - [STX: libraries](#stx-libraries)
  - [DOC: documentation](#doc-documentation)
- [4. Tunable thresholds (the only configuration)](#4-tunable-thresholds-the-only-configuration)
- [Appendix A. Portability table](#appendix-a-portability-table)
- [5. Decisions](#5-decisions)
  - [Decided (Jon Belinfante, 6 November 2026)](#decided-jon-belinfante-6-november-2026)
  - [Decided (Jon Belinfante, 12 November 2026)](#decided-jon-belinfante-12-november-2026)
  - [Decided (Jon Belinfante, 13 and 14 November 2026)](#decided-jon-belinfante-13-and-14-november-2026)
  - [Decided (Jon Belinfante, 20 November 2026)](#decided-jon-belinfante-20-november-2026)
  - [Closed (Jon Belinfante, 7 December 2026)](#closed-jon-belinfante-7-december-2026)
- [6. Known gaps](#6-known-gaps)
- [7. Version history](#7-version-history)

<!-- tocstop -->

Status: **version 9**, amended 10 December 2026 (177 rules, 1,355 clauses, baseline Bash 5.0). Owner and approver: Jon Belinfante. What changed in each version, and why, is in [section 7](#7-version-history).

Principles are defined in [docs/deterministic-standards-constitution.md](../../docs/deterministic-standards-constitution.md): P1 Fail predictably, P2 Explicit over implicit, P3 Readable by the next person, P4 Consistent across the codebase, P5 Simple over clever, P6 Local and self-contained, P7 Separate configuration from code, P8 Observable.

Target platforms: Linux, macOS, Windows (Git Bash), and containers (Docker). Baseline: Bash 5.0.

## What every executable must do

If you read nothing else, read this. Each line is a requirement and the rules that check it. How much of the template a script carries depends on its size (see *Script tiers* below). A requirement marked *medium and up* is not asked of a small script.

| An executable must | Rules |
| --- | --- |
| Start with `#!/usr/bin/env bash`, then a header of five lines in this order: kind, `Purpose`, `Usage`, `Requires` (every external command, alphabetical), `Exit codes` | HDR-001 to HDR-004, REQ-001 |
| Turn on strict mode first (`set -Eeuo pipefail`), then check the Bash version, then `shopt -s inherit_errexit` | ERR-001, VER-002, OPT-001, OPT-003 |
| Take its settings from the environment, in one block, with defaults; check required ones in `check_environment` | CFG-002, CFG-007 |
| Define a `main`, and make `main "$@"` the last line | STX-003 |
| Answer `-h` and `--help` by printing `usage` and doing nothing else; reject an unknown option or argument with exit code 2 | CLI-001, CLI-003, TIR-004 |
| Exit 0 on success, 1 on failure, 2 for wrong usage or configuration; call `exit` only inside `die` | CLI-005, CLI-007 |
| Send results to standard output and diagnostics to standard error, always through `log` and `die`, with a time in Coordinated Universal Time (UTC) to the millisecond on every log line | CLI-006, OBS-003 |
| Install the signal traps with the call `trap_signals`, after the two traps and before `main`, so a signal ends the log with `interrupted by SIGNAME` and the true status | OBS-008 |
| Write one log file per run, including for `--help`: in a medium or large script a file ending in `.log`, named from the script, the UTC start time and the process, whose first lines say who ran it (`start_run_log "$@"`) | OBS-001 (medium and up), TIR-003 (small) |
| Record the line that failed, record the final status, and delete its temporary files on exit | OBS-004, OBS-005, ERR-004, ERR-007 (medium and up) |
| Get `log`, `die`, the failure trace, the run log, clean-up and the checks from `runtime.sh` (`source "${SCRIPT_DIR}runtime.sh"`, first among the imports); carry `usage` and the two traps exactly as written. A small script keeps its own `log` and `die`; a script may still carry all the blocks itself | LIB-004, LIB-005, CLI-009, STX-004 |
| Document each function with a comment, name each parameter with `local x="${1:?...}"`, and define each function before it is used | DOC-001, FUN-001, STX-005 |
| List every external command it runs in `Requires`, and (large only) check them in `main` straight after the argument loop, so `--help` works when a tool is missing | REQ-002, REQ-004 |
| Quote and brace every expansion | QUO-001 to QUO-003 |

A **library** (`# script-kind: library`) is the exception: it has no shebang, no strict mode and no `main`, and runs nothing when it is loaded (HDR-001, STX-101 to STX-103). A script uses a library through one fixed `source` line (LIB-001, LIB-002). A library that calls another library says so in `# Depends:` (LIB-003). The standard's own functions are in the reserved library `runtime.sh` (LIB-004, LIB-005).

The sections below explain the shape, then give every rule with its reason and its fix.

## 1. What good looks like

A compliant executable script is shaped like this. Everything the structure rules require is visible in it.

```bash
#!/usr/bin/env bash
# script-kind: executable
# Purpose: Compress old logs and report the largest remaining ones.
# Usage: rotate-logs.sh [-h | --help] [--keep-days DAYS]
# Requires: awk cat date du find gzip id mktemp mv rm sort
# Exit codes: 0 success, 1 failure, 2 usage or configuration error
set -Eeuo pipefail

if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 )); then
  printf '%s requires Bash 5.0 or later\n' "${0##*/}" >&2
  exit 1
fi

shopt -s inherit_errexit
export LC_COLLATE=C

# Environment: LOG_DIR and REPORT_FILE are required (checked in check_environment).
# RUN_LOG_DIR defaults to the temporary directory. KEEP_DAYS defaults to 14.
# CONFIG_FILE may name a file that supplies defaults for any of them.
readonly CONFIG_FILE="${CONFIG_FILE:-}"
[[ -z "${CONFIG_FILE}" ]] || source "${CONFIG_FILE}"
readonly LOG_DIR="${LOG_DIR:-}"
readonly REPORT_FILE="${REPORT_FILE:-}"
readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"
readonly KEEP_DAYS="${KEEP_DAYS:-14}"

readonly SCRIPT_NAME="${0##*/}"
readonly INTEGER_PATTERN='^[0-9]+$'
declare RUN_LOG=''
declare -a CLEANUP_PATHS=()

# Append a line to the run log and, for WARN and ERROR, to standard error.
log() {
  local level="${1:?level required}"
  local message="${2:?message required}"
  local now="${EPOCHREALTIME}"
  local fraction="${now#*[.,]}"
  local stamp
  local line

  TZ=UTC printf -v stamp '%(%Y-%m-%dT%H:%M:%S)T' "${now%%[.,]*}"
  line="${stamp}.${fraction:0:3}Z ${level} ${message}"
  if [[ -n "${RUN_LOG}" ]]; then
    printf '%s\n' "${line}" >> "${RUN_LOG}"
  fi
  if [[ "${level}" != 'INFO' ]]; then
    printf '%s: %s\n' "${SCRIPT_NAME}" "${line}" >&2
  fi
}

# Log an error, then exit with the given status.
die() {
  local status="${1:?status required}"
  local message="${2:?message required}"

  log ERROR "${message}"
  exit "${status}"
}

# Log where a command failed: its line, the function it was in, and the command itself.
on_error() {
  local status="${?}"
  local line_no="${1:?line required}"
  local command_text="${2:?command required}"
  local where="${FUNCNAME[1]:-main}"

  log ERROR "failed (status ${status}) at line ${line_no} in ${where}: ${command_text}"
}

# Print how to run this script.
usage() {
  cat <<'USAGE'
Usage: rotate-logs.sh [-h | --help] [--keep-days DAYS]

Compress logs older than DAYS and write a report of the largest remaining.

Environment:
  LOG_DIR      directory containing .log files (required)
  REPORT_FILE  path of the report to write (required)
  RUN_LOG_DIR  directory for this run's log file (default: temporary directory)
  KEEP_DAYS    default for --keep-days (default 14)
  CONFIG_FILE  file that supplies defaults for the values above (optional)

Exit codes: 0 success, 1 failure, 2 usage or configuration error
USAGE
}

# Fail early if a required command is missing.
require_commands() {
  local cmd

  for cmd in "$@"; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
}

# Fail early if a required environment value is missing.
check_environment() {
  if [[ -z "${LOG_DIR}" ]]; then
    die 2 'LOG_DIR must be set'
  fi
  if [[ -z "${REPORT_FILE}" ]]; then
    die 2 'REPORT_FILE must be set'
  fi
}

# Fail early if a value is not a whole number.
require_integer() {
  local name="${1:?name required}"
  local value="${2:?value required}"

  if [[ ! "${value}" =~ ${INTEGER_PATTERN} ]]; then
    die 2 "${name} must be a whole number, got: ${value}"
  fi
}

# Create this run's log file in RUN_LOG_DIR and say which execution it records.
start_run_log() {
  local stamp
  local cmd
  local final
  local user
  local arg
  local names=''
  local others=0

  for cmd in date id mktemp mv; do
    command -v "${cmd}" > /dev/null || die 1 "missing required command: ${cmd}"
  done
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  RUN_LOG="$(mktemp "${RUN_LOG_DIR}/${SCRIPT_NAME}-${stamp}-$$.XXXXXX")"
  final="${RUN_LOG%.*}.log"
  mv -- "${RUN_LOG}" "${final}"
  RUN_LOG="${final}"
  user="$(id -un 2> /dev/null || id -u)"
  log INFO "started ${SCRIPT_NAME} (process $$)"
  log INFO "user ${user} on host ${HOSTNAME}"
  log INFO "directory ${PWD}, script ${0}"
  for arg in "$@"; do
    if [[ "${arg}" == --* ]]; then
      names+=" ${arg%%=*}"
    elif [[ "${arg}" == -?* ]]; then
      names+=" ${arg:0:2}"
    else
      others=$(( others + 1 ))
    fi
  done
  log INFO "options${names:- none} (${others} other arguments)"
}

# Remove the temporary paths of the run, write the last log line, and say where the log is.
end_run_log() {
  local status="${1:?status required}"

  if (( ${#CLEANUP_PATHS[@]} > 0 )); then
    if ! rm -rf -- "${CLEANUP_PATHS[@]:?no paths to remove}"; then
      log WARN 'some temporary paths could not be removed'
    fi
  fi
  if [[ -n "${RUN_LOG}" ]]; then
    log INFO "finished with status ${status} after ${SECONDS} seconds"
    printf 'log: %s\n' "${RUN_LOG}" >&2
  fi
}

# Record how the run ended: the EXIT handler.
cleanup() {
  local status="${?}"

  end_run_log "${status}"
}

# Handle a signal that ends the run: say which one, then stop with the status a shell gives it.
on_signal() {
  local name="${1:?signal name required}"
  local number

  number="$(kill -l "${name}")"
  die "$(( 128 + number ))" "interrupted by SIG${name}"
}

# Install the traps for the signals that end a run (INT, TERM, HUP); call it after the two traps.
trap_signals() {
  local name

  for name in INT TERM HUP; do
    trap "on_signal ${name}" "${name}"
  done
}

# Compress each log file in a directory that is older than the given number of days.
compress_old() {
  local dir="${1:?directory required}"
  local keep_days="${2:?days required}"
  local -a old_logs=()
  local output
  local old_log

  log INFO "compressing logs older than ${keep_days} days in ${dir}"
  output="$(find "${dir}" -name '*.log' -mtime "+${keep_days}")"
  if [[ -n "${output}" ]]; then
    mapfile -t old_logs <<< "${output}"
  fi

  if (( ${#old_logs[@]} == 0 )); then
    printf 'Nothing to compress.\n'
  elif (( ${#old_logs[@]} == 1 )); then
    printf 'Compressing 1 log.\n'
  else
    printf 'Compressing %d logs.\n' "${#old_logs[@]}"
  fi

  for old_log in "${old_logs[@]}"; do
    gzip -- "${old_log}"
  done
}

# Print the three largest uncompressed logs in a directory, largest first.
# Uses awk rather than head so a closed pipe cannot trip pipefail.
largest_logs() {
  local dir="${1:?directory required}"

  (
    cd "${dir}"
    find . -name '*.log' -exec du -k {} + |
      sort -rn |
      awk 'NR <= 3 { print }'
  )
}

# Write a report of the largest logs to a file, replacing it only when complete.
write_report() {
  local dir="${1:?directory required}"
  local report="${2:?report path required}"
  local work_file
  local output
  local line

  log INFO "writing report ${report}"
  work_file="$(mktemp "${report}.XXXXXX")"
  CLEANUP_PATHS+=("${work_file}")

  output="$(largest_logs "${dir}")"
  if [[ -n "${output}" ]]; then
    while IFS= read -r line; do
      printf 'Large log: %s\n' "${line}" >> "${work_file}"
    done <<< "${output}"
  fi

  mv -- "${work_file}" "${report}"
}

# Script entry point.
main() {
  local keep_days="${KEEP_DAYS}"

  start_run_log "$@"

  while (( $# > 0 )); do
    case "${1}" in
      -h | --help)
        usage
        return 0
        ;;
      --keep-days)
        (( $# >= 2 )) || die 2 '--keep-days needs a value'
        keep_days="${2}"
        shift 2
        ;;
      --)
        shift
        break
        ;;
      -*)
        die 2 "unknown option: ${1} (try --help)"
        ;;
      *)
        die 2 "unexpected argument: ${1} (try --help)"
        ;;
    esac
  done

  (( $# == 0 )) || die 2 "unexpected argument: ${1} (try --help)"
  check_environment
  require_commands awk cat date du find gzip id mktemp mv rm sort
  require_integer '--keep-days' "${keep_days}"

  compress_old "${LOG_DIR}" "${keep_days}"
  write_report "${LOG_DIR}" "${REPORT_FILE}"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
trap cleanup EXIT

trap_signals

main "$@"
```

**Checked for real.** The example passes `bash -n` and ShellCheck (run with `-e SC1090`). The whole corpus passes a 33-check portability harness (`tests/portability/`). It passes on macOS 27.0.1 with Bash 5.3.20 and the system's own tools, on Alpine with BusyBox and Bash 5.2.37, and on Alpine with Bash 4.4.23, the baseline. The checks cover the normal path, every error path, the failure trace, run logs, cleanup and the configuration file route. Under macOS's system Bash 3.2 the scripts stop at the version guard with a clear message. They have not been run on Linux with GNU tools or in Git Bash.

### The shape at a glance

A large executable has these elements, in this order. Smaller tiers leave out the parts the tier table says they don't carry.

1. Shebang: `#!/usr/bin/env bash`
2. Header block, five lines in order:
   1. `# script-kind:` executable or library
   2. `# Purpose:` what the script is for
   3. `# Usage:` the command synopsis
   4. `# Requires:` every external command the script runs, alphabetical (REQ-001)
   5. `# Exit codes:` what each code means
3. Strict mode: `set -Eeuo pipefail`
4. Version guard
5. Shell options: `shopt -s inherit_errexit`
6. Locale pin: `export LC_COLLATE=C`
7. Environment block: required and optional inputs
8. Constants, and `SCRIPT_DIR` when libraries are imported
9. Library imports: `source "${SCRIPT_DIR}runtime.sh"` first in a medium or large script (LIB-005), then any others (LIB-001)
10. The two permitted pieces of mutable state (`RUN_LOG`, `CLEANUP_PATHS`), only in a script that carries its own blocks: otherwise `runtime.sh` declares them
11. Functions, each documented, each defined before it is used
12. The two traps, then the call `trap_signals` (OBS-008)
13. Entry point: `main "$@"`, last

The `Requires:` line and the `require_commands` call at the start of `main` are a pair: the checker compares them, and also compares the list with the commands the script actually runs (REQ-002 to REQ-004).

### This example is the reference format

The layout shown above is the house style: two-space indentation, `; then` and `; do` on the opening line, `case` patterns one per line with `;;` under the body, pipelines with the pipe at the end of the line, subshell brackets alone on their lines, and one blank line between blocks. Where a layout rule and this example disagree, the rule is wrong and gets fixed, not the example.

The example is also a permanent golden case. Every release must pass it with zero failures on every rule.

### Where each rule family shows up

| Family | Where | What it shows |
| --- | --- | --- |
| HDR, REQ | Header block | Declared kind, purpose, usage, `Requires:` list and exit codes, in order. `main` calls `require_commands` with exactly the same list (REQ-004). |
| CLI | `main`, `usage`, `die`, `log` | `-h`/`--help`, a `while`/`case` parser with `--`, unknown-option and unexpected-argument branches, option value check, exit codes 0/1/2, `exit` only in `die`, `>&2` only in `log`. |
| VER, OPT, LOC | Top of file | `set -Eeuo pipefail`, the version guard, `shopt -s inherit_errexit`, `export LC_COLLATE=C`. |
| OBS | `start_run_log`, `log`, `on_error`, `cleanup` | One log file per run, uniform log lines, the ERR trap that records where a command failed, and the final status on exit. |
| CFG | Environment block | Values imported once with `:-`, required ones checked in `check_environment` after the arguments are parsed, and the integer pattern held as a named constant. |
| HDC | `usage` | A quoted delimiter, flush-left body, named `USAGE`. |
| SUB | `largest_logs`, trap lines | `cd` only inside a subshell. Two canonical traps. |
| SEC | `start_run_log`, `write_report` | `mktemp` with a template, literal `printf` formats. |
| ARR | `compress_old`, `cleanup` | `local -a`, filled by `mapfile` from a captured variable, expanded as `"${old_logs[@]}"`. |
| FLO | `compress_old`, `main`, `write_report` | `if`/`elif`/`else`, `case` with `*)`, `IFS= read -r` loop. |
| PIP | `largest_logs`, `write_report` | A three-stage pipeline one stage per line, `find -exec ... {} +` instead of `xargs`, a loop fed by a here-string instead of a pipe. |
| FUN | Every function | Named parameters from `local x="${1:?...}"`. A name that starts with a read verb (`check_directory`, `show_report`) only reads. |
| NAM | Every function | Names built from whole words: `compress_old`, `largest_logs`, not `x1` or `do_it` (NAM-006, NAM-007). |
| WSP, UNU | Whole file | Single spaces, no padding, and every variable and function is used. |

### Rules satisfied by absence

Many rules are prohibitions, so a compliant script shows nothing for them. These are PLT (no GNU-only flags, no absolute command paths, no platform branching needed here), SEC (no `curl`, `chmod`, `sudo`, secrets in arguments), BAN, background jobs (SUB-003) and `exec` (SUB-005). Their golden cases live in the test suite, not the example.

A sourced library has the same discipline but no strict mode, no `main`, and nothing that executes on load.

## 2. Every rule carries its reason and its coaching

A rule that can't say why it exists doesn't belong in the standard. Each rule below has a **Why** in plain words: what goes wrong without it, or what it protects. A rule is not admitted until its Why is written and you accept it.

**The tool is strict and it coaches.** The verdict is pass or fail, with no leniency: no warning tier, no "good enough". But a failure that only says "no" leaves the writer guessing, so each rule also carries **How to fix**: a short, concrete instruction for putting the code right. Coaching never changes the result. It is the same text every time. It is built only from the rule and the finding's own details (names, positions, the expected line for format rules), and it never suggests switching a rule off. For threshold rules (line, function, nesting length) it tells the writer to restructure, not to raise the limit.

The Why and the How to fix are held in the checker's rule data with the rule identifier (ID) and principle (F10, AC5). Both appear in every finding (see section 11 of the Product Requirements Document (PRD)). Where no fix applies, the field is left out. The fixes themselves must pass this standard.

The wording of every Why and How to fix was agreed on 6 November 2026. Challenge any Why that doesn't convince you and any fix that wouldn't help a writer who is stuck.

## 3. Rule families and IDs

Identifiers (IDs) are `BSH-<family>-<number>`, where the family is a three-letter code. The table below lists every code. RUN is not a code of its own: it is the heading that groups VER, OPT and LOC.

**The rule tables are generated.** Each table between the `rules:begin` and `rules:end` markers is written from `bashcheck/data/rules.json`, the same data the checker is built from. To change a rule, edit that file and run `make py-docs` (from `bash/`). A test fails if the tables are edited by hand.

**Profile** column: **F** = file profile only, **A** = file and fragment profile. The A profile is reserved for shell embedded in another format. The Dockerfile checker does not use it, because it judges simple shell in a `RUN` with its own rules. It expects anything more to be a script that this standard checks (Dockerfile decision 002).

**Every rule runs on every file.** A failure in one rule never stops another from being checked. The file's result is pass only if no rule has a violation.

**Applicability.** A rule applies only where the file has something for it to check. A script with no `case` gives FLO-004 nothing to look at, so that rule is *not applicable*. It produces no finding and cannot fail the file. This is not a waiver. Nothing a script says can switch a rule off (F5); the rule simply has no lines to apply to. Two consequences:

- Rules that require something to be present (a `main`, a `Requires:` line, the version guard) apply to every file of the kind they cover, so a missing element is a failure.
- If a file doesn't parse, PRS-001 fails and the rules that need a syntax tree have nothing to apply to. Rules that work on raw text (line endings, trailing whitespace, line length) still run.

**Rule family codes.**

| Code | Family | What it covers |
| --- | --- | --- |
| PRS | Input | Whether the file can be read at all: it parses, is 8-bit Unicode Transformation Format (UTF-8) with line feed (LF) line endings, and ends with a newline. |
| HDR | Header | The shebang and the header comment block: script kind, purpose, usage and the other declared fields. |
| TIR | Script tiers | Small, medium or large, worked out from the script's own size and features, and the boilerplate each tier must carry. |
| REQ | Requirements | The `# Requires:` list of external commands: sorted, complete, every name used, and checked at the start of `main`. |
| CLI | Command-line contract | How `main` handles `-h`, `--help`, `--`, unknown options and arguments. |
| VER | Version | The Bash version floor and the canonical version guard. |
| OPT | Options | Which `set` and `shopt` options are allowed, and where. |
| LOC | Locale | Fixing the sort order so commands give the same output on every machine. |
| ERR | Failure handling | Strict mode, no silenced errors, and the `on_error` trap and `die` helper. |
| OBS | Observability | The run log and `log LEVEL MESSAGE`: what is logged, how and where. |
| CFG | Configuration | Keeping secrets, URLs, addresses and environment values out of the code. |
| SEC | Security | Temporary files, network calls, file modes and other security-sensitive shapes. |
| PLT | Platforms | Staying portable across Linux, macOS, Git Bash and containers. |
| QUO | Quoting | Quoting and bracing of expansions, and `"$@"` instead of `$*`. |
| BAN | Banned constructs | Constructs the standard does not allow, such as `eval`, backticks and `[ ]`. |
| PIP | Pipelines and chains | Pipeline layout, `&&`/`\|\|` chains and `xargs`. |
| FLO | Control flow | `if`, `case` and loops: branch limits, mandatory `else` and default branches. |
| ARR | Arrays | Declaring, filling and expanding arrays safely. |
| FUN | Functions | Parameters, naming and shape of functions, and that a name starting with a read verb does not delete, stop a process or run unseen code. |
| HDC | Here-documents | Delimiter quoting and naming, closing position and no `<<-`. |
| SUB | Subshells and signals | `cd` in subshells, nesting, background jobs and `trap`. |
| NAM | Naming | Case and form of function, constant and variable names, `local` declarations, and that a function name is made of whole, meaningful words. |
| LAY | Layout | Indentation, blank lines and where keywords sit on the line. |
| FMT | Indentation and placement | Bodies, closers and braces lined up with their openers. |
| WSP | Whitespace | Trailing whitespace, stray blank lines and repeated spaces. |
| UNU | Unused code | Variables never read, functions never called and unreachable commands. |
| STX | Structure | Top-level order of a whole script, its only top-level commands, and `main` as the last call. |
| LIB | Library imports | The one permitted form of `source` for sharing functions between files, and the `SCRIPT_DIR` constant it uses. |
| INT | Interactive scripts | The header line `# Interactive: yes`, and asking and colouring only through the reserved library `interactive.sh`. |
| DOC | Documentation | A comment before every function. |

**Report order.** Findings are reported in four fixed stages, then by file and position, so the output order is always the same. The stages decide order only, never whether a rule runs.

| Stage | Rules |
| --- | --- |
| 1. Input | PRS-001, PRS-002, HDR-001, HDR-002 |
| 2. Format | FMT, WSP, LAY-001 to LAY-004, LAY-011 |
| 3. Structure | TIR, ERR, the rest of HDR, REQ, CLI, RUN, OBS, LIB, INT, STX |
| 4. Constructs | Everything else |

Format comes second because it is the cheapest to fix. An agent or person can clear it first, then look at the deeper findings.

In the text form, the findings of each file are then grouped under a heading for the first principle each names, P1 first, and keep the order above inside each group. The JSON form keeps the order above and has no groups (decision 031).

**Canonical blocks.** Some pieces of boilerplate must match the standard's own text exactly, ignoring comments. That keeps every script handling the same things the same way. The canonical blocks are the version guard, `log`, `die`, `on_error`, `require_commands`, `start_run_log`, `end_run_log`, `cleanup`, `on_signal`, `trap_signals`, and the two `trap` lines. The example above is the reference text.

### Script tiers

Boilerplate is in proportion to a script's size and need. Every executable has a tier: small, medium or large. The checker works it out from the script's content (TIR-001); the author declares nothing. The tiers differ only in how much of the template they carry. Every other rule applies to all three.

**Size** is the number of lines of the script's own code: non-blank, non-comment lines, not counting the template. The template is the shebang, the version guard, the `set`, `shopt` and `export` lines, the template constants (`SCRIPT_NAME`, `RUN_LOG`, `RUN_LOG_DIR`, `INTEGER_PATTERN`), the state declarations, the canonical functions (`log`, `die`, `on_error`, `start_run_log`, `end_run_log`, `cleanup`, `require_commands`, `require_integer`, `usage`), the two traps and `main "$@"`. File length is not used, because a 20-line file couldn't hold even the mandatory header and version guard.

| Tier | Own code | What it carries |
| --- | --- | --- |
| Small | up to `max_small_lines` (20) | One log file per script, appended on every run. Failures reported by `die` only. Arguments: `-h` and one positional value. No temporary files, traps or options that take a value. |
| Medium | up to `max_medium_lines` (99) | A new log file for each run, ending with the final status. A failure trace (the ERR trap). A cleanup trap for temporary files. The full option parser. |
| Large | 100 or more | Everything in medium, plus `require_commands` at the start of `main` and a log line at the start of each work function. |

Rules that apply to some tiers only are marked in their rows: **Medium and large** (OBS-001, OBS-002, OBS-004, OBS-005, OBS-008, ERR-004, ERR-007, SUB-004, CLI-002 to CLI-004) and **Large only** (OBS-006, REQ-004). A script may carry more of the template than its tier requires, but using a medium part (a trap, `mktemp` or an import of `runtime.sh`) makes the script medium. The reference example below works out as medium (94 lines of own code, and it uses `mktemp`). It also carries the large-only parts so that it shows the complete template.

### PRS: input

<!-- rules:begin PRS -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| PRS-001 | The file must parse under the checker's own parser, read to the end with every opener closed. This is not a claim that Bash accepts it. An empty body (`then`, `else`, `do`, `{ }`, `( )`, `[[ ]]`, `(( ))`) does not parse. Unparseable input fails under this rule. | No other rule can judge a file that can't be read. Failing it keeps the answer a plain yes or no instead of "unknown". | Correct the syntax error at the reported position. `bash -n file` finds it. | P2 | A |
| PRS-002 | UTF-8, no byte-order mark, LF line endings, and the file ends with a newline. | A carriage return on the shebang line makes the interpreter name `bash\r`, which fails on Linux and in Git Bash. Mixed endings and missing final newlines also create noisy diffs. One form gives the same bytes everywhere. | Save the file as UTF-8 with LF line endings and no byte-order mark, ending with a newline. | P4 | F |
<!-- rules:end PRS -->

### HDR: header and declared kind

<!-- rules:begin HDR -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| HDR-001 | An executable's first line is exactly `#!/usr/bin/env bash`. A library (a file whose header declares `script-kind: library`) has no shebang. | `env bash` finds Bash wherever it is installed, instead of assuming `/bin/bash`. A library is never run directly, and a shebang wrongly suggests it can be. | Make line 1 exactly `#!/usr/bin/env bash` for an executable, or remove the shebang from a library. | P4 | F |
| HDR-002 | The header comment block declares `# script-kind: executable` or `# script-kind: library`. The header is the first block of comment lines before any statement, after the shebang. The checker never infers the kind (F7); a file is a library only if it says so. | Whether a file is run or sourced decides which rules apply. Guessing from content is unreliable, so the file says. | Add `# script-kind: executable` or `# script-kind: library` to the header block. | P2 | F |
| HDR-003 | The header has a `# Purpose:` line. | A reader should learn what a script is for without reading the body. | Add a `# Purpose:` line with one sentence saying what the script is for. | P3 | F |
| HDR-004 | Executables also have `# Usage:` and `# Exit codes:` lines. Header lines appear in this order: `script-kind`, `Interactive` (INT-001), `Purpose`, `Usage`, `Requires`, `Depends` (libraries only, LIB-003), `Exit codes`. | The facts a caller needs sit in one predictable place, readable without running anything. | Add the `# Usage:` and `# Exit codes:` lines and put the header lines in the required order. | P3, P4 | F |
| HDR-005 | No suppression comments for any tool: `shellcheck disable`, `nolint`, `noqa`, `nosec`, `nosemgrep`, `pylint: disable`, `type: ignore`, `fmt: off`, `fmt: skip`, `checkov:skip`, `trivy:ignore`, `lint: disable` and `eslint-disable`, in any letter case. | The PRD allows no inline waivers (F5). A standard that can be switched off line by line stops being one standard. | Delete the suppression comment and fix the code it was hiding. | P4 | A |
<!-- rules:end HDR -->

### TIR: script tiers

<!-- rules:begin TIR -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| TIR-001 | A script's tier is worked out from its content: **large** if its own code is more than `max_medium_lines`; otherwise **medium** if its own code is more than `max_small_lines` or TIR-002 applies; otherwise **small**. Own code is the non-blank, non-comment lines outside the template (the version guard, the `set`, `shopt` and `export` lines, `SCRIPT_NAME`, `RUN_LOG`, `RUN_LOG_DIR`, `INTEGER_PATTERN`, the canonical functions found by name, the two traps and `main "$@"`). A library has no tier. A script carries the template functions of its tier (STX-004); this rule reports them missing when the size gives the tier. | Structure should follow a script's size and risk. Because the checker decides the tier from the content, two reviewers can't disagree about which template applies, and no one can pick a lighter tier by declaring it. | If a requirement of the tier is missing, add that part from the reference text. If the tier is higher than you want, shorten the script or remove what triggers it. | P4, P2 | F |
| TIR-002 | A script that uses `mktemp`, a `trap`, or an option that takes a value, or that declares `# Interactive: yes` (INT-001), is at least medium. An option takes a value when its branch of the argument `case` in `main` reads `${2}` or runs `shift 2`. When such a script lacks the medium template functions, the finding is at the construct that makes it medium. | Temporary files need cleanup, options with values need the full parser and its checks, and a script that waits for a person needs the signal traps that end it cleanly. The small template has neither. | Use the medium template. | P1 | F |
| TIR-003 | A small script uses the small log: `readonly RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"` and the small form of `log`, which appends to that file. | Even the smallest script leaves a record of what it did, without the machinery for a new file per run. | Replace the logging block with the small form from the reference text. | P8 | F |
| TIR-004 | A small script's `main` is exactly one `case "${1:-}" in` with three branches in this order: `-h \| --help)` with body `usage`; `-*)` with body `die 2 "unknown option: ${1} (try --help)"`; and `*)` with one or more commands. There is no argument loop and no other statement, including `local`. | A small script takes at most one positional value, so a loop adds lines and no safety. Unknown options are still rejected. | Replace the loop with the three-branch `case`, or move to medium if you need options that take values. | P3, P5 | F |
<!-- rules:end TIR -->

### REQ: declared dependencies

An "external command" is anything that isn't a Bash builtin or keyword, or a function defined in the file. That includes the command a wrapper runs (`find -exec`, `env`, `nohup`, `nice`, `command`). The builtin list and the wrapper list are pinned in the checker.

<!-- rules:begin REQ -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| REQ-001 | The header has a `# Requires:` line listing every external command, space-separated, in alphabetical (byte) order without repeats, or `none`. | A reader, an installer or a container build can see what the script needs at a glance, instead of finding out when it fails on a machine without the tool. | Add `# Requires:` listing every external command, alphabetically, or `none`. | P2, P3 | F |
| REQ-002 | Every external command the script runs is listed. An external command is the command word of a simple command, anywhere in the file, that is not a shell keyword, a Bash 5.0 builtin, a function defined in the file or a call into an imported library (`stem::function`, where stem is the library's file name without `.sh`, hyphens written as underscores; LIB-001). In a library, a call to another library's `stem::function`, and a call to `log`, `die` or another function of the runtime library, is not an external command (LIB-003 asks the library to declare the first kind; the importing script supplies the second). Wrappers (`sudo`, `doas`, `env`, `command`, `exec`, `nohup`, `nice`, `time`, `builtin`) are looked through. Names that appear only as arguments (`find -exec rm`, `xargs rm`, `command -v tool`) and text inside `trap` strings are not counted. | An unlisted command is a hidden dependency that fails on the one machine that lacks it. | Add the missing command to `# Requires:`, in alphabetical position. | P2, P6 | F |
| REQ-003 | Every listed command is used: run as described in REQ-002, or named after `-exec`, `-execdir`, `-ok` or `-okdir` of `find`, or after `xargs`. Listing a command that is used only that way is allowed. | Stale entries mislead the reader and send installers after tools nobody needs. | Remove the unused command from `# Requires:` and from the `require_commands` call. | P3 | F |
| REQ-004 | **Large only.** `main` calls `require_commands` with exactly the `Requires:` list, in the same order, straight after the argument loop: the only statements between the loop and the call are the check of the positional arguments that follow it and the call to `check_environment`. | A missing tool is found before any change has been made, instead of half-way through, and `--help` and a usage error still work on a machine that lacks one of the script's tools. The checker compares the two lists, so they can't drift apart. | Call `require_commands` straight after the argument loop (and after `check_environment`), with the same list as `# Requires:`. | P1 | F |
<!-- rules:end REQ -->

### CLI: the command-line contract

<!-- rules:begin CLI -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| CLI-001 | `main` handles `-h` and `--help` with a branch `-h \| --help)` whose body is `usage` followed by `return 0` in the loop form (CLI-002). In the small form (TIR-004), which ends after the `case`, the body is `usage` alone. | Every script answers "how do I use you?" the same way, with no side effects. | Add a `-h \| --help)` branch to the argument `case` that calls `usage` and returns 0 (in the small form, calls `usage` alone). | P4 | F |
| CLI-002 | **Medium and large.** Arguments are parsed in `main` with `while (( $# > 0 )); do case "${1}" in ... esac; done`, the `case` being the only statement of the loop. No `getopts`. | `getopts` can't handle long options. One parser shape means readers recognise it in every script. | Move argument parsing into `main` as a `while (( $# > 0 ))` loop around a `case "${1}" in`, laid out as in the reference text, and remove `getopts`. | P4, P3 | F |
| CLI-003 | **Medium and large.** The `case` has branches for `-h \| --help`, `--` (shift, then break), `-*` (unknown option) and `*` (unexpected argument). The last two call `die 2`. | Input the script doesn't understand is rejected loudly, never ignored. | Add the missing branches: `-h \| --help)`, `--)`, `-*)` and `*)`, with the last two calling `die 2`. | P1 | F |
| CLI-004 | **Medium and large.** An option that takes a value (its branch expands `${2}`) checks one is present before reading it: the first command of the branch is `(( $# >= 2 )) \|\| die 2 '<literal message>'`. | With `set -u`, a missing value produces a confusing "unbound variable" error. A clear message says what was wrong. | Before reading the value, add `(( $# >= 2 )) \|\| die 2 '<option> needs a value'`. | P1 | F |
| CLI-005 | Exit codes mean: 0 success, 1 runtime failure, 2 usage or configuration error. Further codes are `readonly EXIT_<NAME>` constants with whole values from 3 to 125, and are listed in the header's `Exit codes:` line. `exit` and `return` take nothing, 0, 1, 2 or such a constant (and `"${status}"` inside `die`). | Callers can rely on the same code meaning the same thing in every script. Codes above 125 are reserved by the shell. | Use only 0, 1 or 2, or define `readonly EXIT_<NAME>=<3 to 125>` and list it in `# Exit codes:`. | P4 | F |
| CLI-006 | Results go to standard output. Diagnostics go to standard error. `>&2`, `1>&2` and `> /dev/stderr` appear only inside `log` and `end_run_log` (and the version guard). `end_run_log` uses it once, to say where the log is. | Callers can pipe the results without error messages mixed in. | Send diagnostics through `log` and keep results on standard output. Remove `>&2` from everywhere else. | P1, P4 | F |
| CLI-007 | `exit` appears only inside `die` (and the version guard), wherever it is, including in a subshell. Everything else uses `return`. | There is one place where a script stops on error, so every stop is logged the same way, and functions stay reusable. | Replace `exit` with `return`, or call `die` if the script must stop. | P1, P3 | F |
| CLI-008 | Every option has a long form: `--` followed by lower-case words joined by hyphens (`--keep-days`). At most one short form (`-` and one letter) may be added. `-h` is reserved for help. | Long options explain themselves in the scripts and pipelines that call them. | Give the option a long form such as `--keep-days`, lower case with hyphens. | P3 | F |
| CLI-009 | `SCRIPT_NAME`, `log`, `die` and `usage` are present in the canonical form: `readonly SCRIPT_NAME="${0##*/}"`; `log` and `die` as in the reference text (a small script's `log` is TIR-003's); and `usage` as one `cat` of a here-document with the quoted delimiter `USAGE`. A function that is missing is STX-004's. | Every script prefixes and reports its messages the same way. | Copy `SCRIPT_NAME`, `log`, `die` and `usage` from the reference text exactly. | P4 | F |
<!-- rules:end CLI -->

### RUN: the runtime baseline (VER, OPT, LOC)

Baseline Bash 5.0 (decision 020). macOS ships 3.2, so Mac users install a newer Bash (Homebrew gives 5.x). Git Bash and Windows Subsystem for Linux (WSL) ship 5.x. Debian 10 and Ubuntu 20.04 and later ship 5.0 or later. Red Hat Enterprise Linux (RHEL) 8 (Bash 4.4) is below the baseline.

<!-- rules:begin RUN -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| VER-001 | No syntax, builtin option, special variable or `shopt` introduced after Bash 5.0, from a pinned table: the variables `SRANDOM`, `BASH_MONOSECONDS`, `BASH_TRAPSIG` and `GLOBSORT`; the transforms `${var@U}`, `@u`, `@L`, `@K` and `@k`; `wait -p`, `local -I`, `declare -I`, `trap -P`, `ulimit -R`, `source -p` (or `. -p`) and `read -E`; and the `shopt` names added in Bash 5.1 to 5.3 (`array_expand_once`, `patsub_replacement`, `varredir_close`, `globskipdots`, `noexpand_translation` and `bash_source_fullpath`). The Bash 5.0 additions (`EPOCHSECONDS`, `EPOCHREALTIME`, `BASH_ARGV0`, `wait -f`, and the shopts `localvar_inherit`, `localvar_unset`, `progcomp_alias` and `assoc_expand_once`) are allowed. | A script that claims 5.0 but uses 5.1 or later features fails on the older machines it says it supports. | Replace the construct with one available in Bash 5.0. The finding names the alternative where one exists. | P1, P6 | A |
| VER-002 | The first command after `set -Eeuo pipefail` is the canonical version guard (comments between them are ignored). | `#!/usr/bin/env bash` on a Mac finds Bash 3.2, which would fail half-way with confusing errors. The guard stops at once and says why. | Paste the canonical version guard straight after `set -Eeuo pipefail`. | P1 | F |
| OPT-001 | `set` appears once, as `set -Eeuo pipefail`. Any other `set` (`-x`, `-f`, `-v`, `-n`, `-a`, `-C`, `+o ...`, `set --`) fails. | `-x` prints every command, including secrets. The others change how every later line behaves, invisibly. | Remove the extra `set` option. Use `printf` to debug instead of `set -x`, and arrays instead of `set --`. | P1, P5 | A |
| OPT-002 | `shopt` is used only as `shopt -s inherit_errexit` (required) and `shopt -s nullglob` (which FLO-010 requires before a `for` loop over a glob). Anything else is banned: other options (`globstar`, `extglob`, `dotglob`, `nocasematch`, `lastpipe`, `expand_aliases`, `failglob`) and other forms (`shopt -u`, `shopt -q`). | Each option changes what ordinary syntax means. A reader would have to remember which are on. | Remove the `shopt` line. Only `inherit_errexit` and `nullglob` are allowed. | P2, P5 | A |
| OPT-003 | Executables run `shopt -s inherit_errexit` straight after the version guard. A script with no version guard needs the line somewhere. | Without it, a failure inside `$(...)` is ignored even under `set -e`. | Add `shopt -s inherit_errexit` straight after the version guard. | P1 | F |
| OPT-004 | No `alias`. | An alias silently changes what a command word means. | Replace the alias with a function. | P5 | A |
| LOC-001 | An executable that runs a command whose output depends on sort order or character ranges (`awk`, `comm`, `grep`, `join`, `sed`, `sort`, `uniq`) runs `export LC_COLLATE=C` straight after the last `shopt` line. | Sort order and character ranges follow the user's locale, so the same script gives different output on different machines. Only `LC_COLLATE` is pinned. Setting `LC_ALL=C` also changes character encoding, which is reported to garble non-ASCII file names under Git Bash. | Add `export LC_COLLATE=C` straight after the `shopt` line. | P1 | F |
<!-- rules:end RUN -->

### ERR: failure handling

<!-- rules:begin ERR -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| ERR-001 | An executable's first statement is exactly `set -Eeuo pipefail`. | `-e`: a failed command stops the script. `-u`: a mistyped variable is an error, not an empty string. `pipefail`: a failure inside a pipeline is not hidden. `-E`: the ERR trap works inside functions, so failures are traced wherever they happen. One exact form, placed first, means nothing runs unprotected. | Make `set -Eeuo pipefail` the first command after the header. | P1 | F |
| ERR-002 | No `set +e`, `set +u` (alone or in a bundle such as `set +eu`) or `set +o pipefail` (also `+o errexit` and `+o nounset`) anywhere. | Switching strict mode off part-way quietly removes the protection for everything after it. | Delete the `set +...` line. If a command may fail, test it with `if`. | P1 | A |
| ERR-003 | Declare and assign separately when assigning from a command substitution (`local x; x="$(cmd)"`). `local`, `declare`, `typeset`, `readonly` and `export` with a command substitution in the value fail. | `local x="$(cmd)"` reports the exit status of `local`, not of `cmd`, so a failing command is hidden even under `set -e`. | Split it into `local x` and then `x="$(cmd)"`. | P1 | A |
| ERR-004 | **Medium and large.** Every result of `mktemp` is stored in a variable and appended to `CLEANUP_PATHS` on the very next statement (`CLEANUP_PATHS+=("${tmp}")`); this holds for a directory made with `mktemp -d` too. A `\|\| ...` list that starts with the `mktemp` counts as that one statement. Nothing but the result of a `mktemp` is added to `CLEANUP_PATHS`, because the clean-up removes every path in it with `rm -rf`. The addition is made in the main shell: not inside a subshell, a command substitution, a pipeline or a background job, and a function that makes the addition is called as a plain statement, never in one of those. `CLEANUP_PATHS` is only added to with `+=`: no `unset` of it, and no assignment to it other than `declare -a CLEANUP_PATHS=()`. The run log (`RUN_LOG`) is exempt. | The EXIT trap removes everything in that array, files and directories alike, so temporary paths are cleaned up on every way out. Because it removes recursively, only paths this script just made may be in it. An addition made in a subshell is lost when the subshell ends, and a path that is unset or overwritten is never removed, so the file stays behind. | Add `CLEANUP_PATHS+=("${tmp}")` straight after the `mktemp` call, in the main shell. Call a function that makes a temporary file as a plain statement and let it set a variable, instead of capturing its output. | P1 | F |
| ERR-005 | `rm -r`, `rm -R` and `rm --recursive` targets that contain a variable write each expansion as `${var:?}`; an array is written `${list[@]:?}`. | If the variable is empty, `rm -rf "${dir}/"` becomes `rm -rf /`. The `:?` form stops the script instead of widening the delete. | Write the target as `"${dir:?}"`, for example `rm -rf -- "${dir:?}/sub"`. | P1 | A |
| ERR-006 | No `\|\| true` or `\|\| :`, alone or at the end of a longer `\|\|` chain. Tolerated failures use an explicit `if`. | `\|\| true` hides a failure without saying why it is acceptable. An explicit `if` shows the intent. Risk: may be too crude, so test against the corpus. | Replace `cmd \|\| true` with an `if ! cmd` block that calls `log WARN`, laid out over several lines. | P1 | A |
| ERR-007 | **Medium and large.** `CLEANUP_PATHS` is declared at the top level as `declare -a CLEANUP_PATHS=()`. It is the only mutable top-level array (other top-level arrays are ARR-004's). | A trap function takes no arguments, so it needs one known place to find what to clean up. One named array keeps that mutable state in a single declared spot. | Declare `declare -a CLEANUP_PATHS=()` in the state block at the top. | P1 | F |
<!-- rules:end ERR -->

### OBS: observability (P8)

**How a run starts (decision 024).** In a medium or large script `main` begins with `start_run_log "$@"`. `mktemp` creates `SCRIPT-UTCSTAMP-PID.XXXXXX` in `RUN_LOG_DIR` (private, mode 600). `mv` renames it to `SCRIPT-UTCSTAMP-PID.log`, for example `rotate-logs.sh-20261115T094358Z-4321.log`. The name ends in `.log` and says which process made it. The first lines say which execution it is: `started SCRIPT (process PID)`, `user USER on host HOST`, `directory DIR, script PATH-AS-STARTED` and `options NAME NAME (N other arguments)`. Only the **names** of options are written (a word starting `--` up to any `=`, or the first two characters of a short option). The word after an option, and every positional argument, are counted and never written. So `--token SECRET` is recorded as `--token`, and a secret cannot reach the log (OBS-007). A `$$` in the template given to `mktemp` is allowed (SEC-001): `mktemp` adds the random part.

**How a signal ends a run (decision 024).** A medium or large script calls `trap_signals` after its two traps. It installs traps for INT, TERM and HUP. A signal then logs `interrupted by SIGTERM` (or `SIGINT`, `SIGHUP`) as an ERROR. It ends the run with 128 plus the signal number (143, 130, 129), so the EXIT path runs. The temporary files are removed, and the log ends with `finished with status 143 after S seconds`, not with a wrong status 0. Two limits. SIGKILL cannot be caught by any script. A log with no `finished` line means the script was killed that way, or the machine stopped. Bash runs a trap when it is not waiting for a command. If only the script is sent the signal while it waits for an external command such as `sleep 30`, the trap runs when that command ends. Ctrl-C reaches the command and the script together and is prompt.

**How a run ends (decision 024).** In a medium or large script the EXIT trap, `cleanup`, hands the exit status to `end_run_log`. That function first removes every temporary path of the run. A failure is logged as a WARN and does not stop it. Then it writes the last line of the log, `finished with status N after S seconds`. It then prints `log: PATH` on standard error, so the whole record can be shown with `cat`. The log is kept; only the temporary files are removed. If no log was started, only the temporary files are removed. A log with no `finished` line means the script was killed in a way no script can handle (SIGKILL) or the machine stopped.

<!-- rules:begin OBS -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| OBS-001 | **Medium and large.** `main` calls `start_run_log` first. It creates a new file in `RUN_LOG_DIR` (an optional environment value that defaults to the temporary directory): `mktemp` makes `SCRIPT-UTCSTAMP-PID.XXXXXX` (private, mode 600) and `mv` renames it to `SCRIPT-UTCSTAMP-PID.log`, so the name ends in `.log` and says which process made it. The first lines say which execution this is: the process, the user and host, the directory and the script path, and the names of the options (only the names: the word after an option and every positional argument are counted, never written). Every run produces one, including `--help` and usage errors. The call is `start_run_log "$@"`, the first statement after the `local` lines, before the arguments are read, and `start_run_log` is the canonical function. It checks that `date`, `id`, `mktemp` and `mv` exist before it uses them. | When something fails later, there is a record of exactly that run, and it can be traced back to the process, the user, the host and the command that made it. A file per run keeps runs apart. Writing only option names keeps secrets out of the log (OBS-007). | Copy `start_run_log` from the reference text, call it as `start_run_log "$@"` as the first statement in `main` after the `local` lines, and add `RUN_LOG_DIR` to the environment block. | P8 | F |
| OBS-002 | **Medium and large.** `RUN_LOG` is declared at the top as `declare RUN_LOG=''` and assigned only inside `start_run_log`. It is the only mutable top-level scalar (other top-level variables are NAM-002's). | Every `log` call needs the path. One named place avoids passing it through every function. | Declare `declare RUN_LOG=''` at the top and assign it only in `start_run_log`. | P8, P1 | F |
| OBS-003 | All logging goes through `log LEVEL MESSAGE`. `LEVEL` is a literal `INFO`, `WARN` or `ERROR`, and there is one message word. Each call writes one line: UTC timestamp, level, message. WARN and ERROR also go to standard error. In a small script, `log` takes the small form (TIR-003). A `logger` command, or a redirect to `RUN_LOG` outside `log`, also fails. | Uniform lines can be searched, sorted and read by tools. Ad-hoc `printf` logging drifts into many formats. | Replace the ad-hoc output with `log INFO "..."`, `log WARN "..."` or `log ERROR "..."`. | P8, P4 | A |
| OBS-004 | **Medium and large.** The first trap in the file is `trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR`, and `on_error` is the canonical function: it logs the status, line, function and command that failed. | The log says where a failure happened and what ran, so nobody has to re-run to find out. | Add `trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR` before `main "$@"`, and the `on_error` function. | P8, P1 | F |
| OBS-005 | **Medium and large.** `cleanup`, the EXIT handler, ends the run through `end_run_log`: its first statement after the `local` lines is `end_run_log "${status}"`. `end_run_log` is the canonical function: it removes everything in `CLEANUP_PATHS` (a failure is logged as a WARN and does not stop it), then writes the last line of the log, `finished with status N after S seconds`, and then prints `log: PATH` on standard error. With no log started it only removes the temporary paths. | Every log ends with how the run ended, and it is written last, after the temporary paths are removed, so a failure while removing them cannot leave the log without its ending. A log that stops with no final line shows the script was killed. | Make the first lines of `cleanup` `local status="${?}"` and `end_run_log "${status}"`, and copy `end_run_log` from the reference text. | P8 | F |
| OBS-006 | **Large only.** Each work function that `main` calls logs an `INFO` line when it starts. A work function is a function defined in the file and called from `main`'s own body (including inside its loops and conditions), other than `usage`, names starting `require_` or `check_`, and the canonical functions. Its first command after its `local` declarations is `log INFO <literal message>`. | The log shows which step the run reached, so a failure can be placed in the sequence. | Add `log INFO "..."` as the first line of the function. | P8 | F |
| OBS-007 | Log messages never expand a secret-like variable: the arguments of `log` and `die` do not expand a name containing `password`, `passwd`, `secret`, `token`, `apikey`, `api_key`, `credential` or `private_key` (any case). A name ending in `_file`, `_path` or `_dir` (any case) is a location, not a secret, and is not covered. | Logs are kept, copied and shared far more widely than the environment a script runs in. | Remove the secret from the message. Log its name, or whether it was set, instead. | P8, P7 | A |
| OBS-008 | **Medium and large.** A script calls `trap_signals` as a top-level statement with no arguments, after its two traps (OBS-004, SUB-004) and before `main "$@"`. `trap_signals` (from `runtime.sh`, or copied from the reference text with `on_signal`) installs traps for INT, TERM and HUP. A signal then logs `interrupted by SIGNAME` and ends the run with 128 plus the signal number (130, 143, 129), so the log ends with the true status and the temporary files are removed. SIGKILL cannot be caught by any script: a log with no `finished` line shows it. A trap runs when Bash is not waiting for a command, so if only the script is sent a signal while it waits for an external command, the trap runs when that command ends; Ctrl-C reaches both and is prompt. | Without it a script killed by a signal is logged as `finished with status 0` while the shell exits 143, because the EXIT trap alone cannot see the signal. The signal trap records which signal ended the run and the true status (P8), and the normal exit path still removes the temporary files (P1). | Add `trap_signals` on its own line after `trap cleanup EXIT` and before `main "$@"`, and import `runtime.sh` (or copy `on_signal` and `trap_signals` from the reference text). | P8, P1 | F |
<!-- rules:end OBS -->

### CFG: configuration kept outside the code (P7)

The checker can't know which values are "really" environment-specific. These rules check what the syntax shows: the form of the inputs, and the obvious cases that should never be literal.

<!-- rules:begin CFG -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| CFG-001 | No literal value assigned to a secret-like name (a name containing `password`, `passwd`, `secret`, `token`, `apikey`, `api_key`, `credential` or `private_key`, case-insensitive). A non-empty literal, or a non-empty literal default (`${API_KEY:-abc}`), fails; an empty value does not. A name ending in `_file`, `_path` or `_dir` (any case) is a location, not a secret, and is not covered. | A secret written into a script ends up in version control, logs and every copy of the file. It should arrive from the environment. | Remove the literal and import the value with `readonly NAME="${NAME:?NAME must be set}"`. | P7 | A |
| CFG-002 | Environment values are imported in one block near the top, as `readonly NAME="${NAME:-default}"`. The default is a literal or another environment value (`${TMPDIR:-/tmp}`). A required value has an empty default (`${NAME:-}`) and is checked by `check_environment` (CFG-007). No other top-level read of an environment variable, apart from the configuration file line (CFG-008). | One block shows everything the script needs from outside. Checking required values after the arguments are parsed means `--help` and usage errors work on a machine with nothing configured. | Move the read into the environment block as `readonly NAME="${NAME:-default}"`, and check required values in `check_environment`. | P7, P2 | F |
| CFG-003 | No literal URL (`scheme://`), IPv4 address or hostname in a constant or argument. Allowed: `localhost`, `127.0.0.1` and `::1`. An IPv6 address is checked only inside a URL. A hostname is a whole argument of the form `name.tld`, optionally with `user@`, `:port` or a path, where `tld` is on a pinned list. Comments and here-document bodies are not checked. | Addresses differ between test and production. A literal means editing code to change environment, and risks pointing at the wrong one. | Import the address from the environment instead of writing it in the script. | P7 | A |
| CFG-004 | No absolute path literal assigned to a constant, including the plain-text default of an import (`${DIR:-/var/log}`), other than `/dev/null`, `/dev/stdin`, `/dev/stdout`, `/dev/stderr` and `/tmp` itself. A constant is made by `readonly`, by `declare -r` or `typeset -r`, or by a plain assignment followed later by `readonly name`. | Paths that vary by machine belong with the deployment, not in the code. Otherwise the script only works where the author's layout exists. | Import the path from the environment, or build it from a value that is. | P7 | A |
| CFG-005 | Inside functions, environment variables are not read directly. An expansion of a name is allowed if the name is a local, loop variable or `read` target of that function; is set at the top level of the file; or is one Bash provides (positional and special parameters, `BASH_*`, `FUNCNAME`, `LINENO`, `RANDOM`, `SECONDS`, `EPOCHREALTIME`, `EPOCHSECONDS`, `PIPESTATUS`, `REPLY`, `IFS` and similar). Any other name is a read of the environment and fails. | A function that quietly reads the environment has a hidden dependency. Readers can't see what a script needs, and the function behaves differently on different machines. | Read the value once in the environment block and pass it to the function as an argument. | P7, P3 | F |
| CFG-006 | A value whose name ends in `_DAYS`, `_COUNT`, `_SECONDS`, `_PORT`, `_SIZE`, `_LIMIT`, `_MAX`, `_MIN` or `_PERCENT` (any case) and comes from the environment block or an option value is checked before first use: `require_integer NAME "${NAME}"` or `[[ "${NAME}" =~ ${INTEGER_PATTERN} ]]`, in the function that receives it (`check_environment` for environment values, `main` for options). A use is passing it to a command or using it in arithmetic; copying it to another name is not a use. A check in only one branch counts. | Values used in arithmetic can run code if they contain more than digits. A check turns a bad value into a clear error. | Call `require_integer "<name>" "${value}"` before first use. | P1, P7 | F |
| CFG-007 | Every required environment value (an import with an empty default, apart from `CONFIG_FILE`) is checked in a function `check_environment`, which `main` calls after the argument loop. It tests each value with `[[ -z "${NAME}" ]]` and calls `die 2 'NAME must be set'`. | A missing value is reported clearly with exit code 2 and recorded in the run log. Checking after the arguments are parsed keeps `--help` working anywhere. | Add the check to `check_environment` and call it from `main` after the argument loop. | P7, P1, P8 | F |
| CFG-008 | A script may read a configuration file. If it does, the environment block starts with `readonly CONFIG_FILE="${CONFIG_FILE:-}"` and then the line `[[ -z "${CONFIG_FILE}" ]] \|\| source "${CONFIG_FILE}"`, before the other imports. The environment comes first: the file only supplies defaults, with entries written `NAME="${NAME:-value}"`. Any other `source` or `.` fails, apart from a library import (LIB-001), as does a `CONFIG_FILE` that is declared and never read. The checker does not read the file. | Values can come from the environment or from one named file, and the script says so in one place. Because the file sets a value only where the environment has none, the environment always wins. Sourcing runs the file as code, so it must come from a trusted location. | Put the `source` in the environment block as the canonical line, and write the file's entries as `NAME="${NAME:-value}"`. | P7, P2 | A |
<!-- rules:end CFG -->

Configuration route (decided): environment variables first, with one optional sourced file second (CFG-008). The checker never follows the file (PRD F9). ShellCheck can't follow a non-constant path, so run it with `-e SC1090` on the command line. That is configuration of the tool, not an inline suppression.

### LIB: library imports

Shared code lives in libraries, and an executable imports one by a single line instead of carrying a copy. A library is a file that declares `# script-kind: library`. It is named like any script (`name.sh`, NAM-005), and its functions are named `name::function` (STX-101 to STX-103). What makes it a library is its header, not its name.

An import is `source "PATH"` at the top level, after the other constants (STX-001), in one of three forms:

| Relative to | Written | Notes |
| --- | --- | --- |
| The current directory | `source './common/text-tools.sh'` | Starts `./` or `../`. Single quotes, because there is no expansion (QUO-004). A bare name is searched in `PATH`, so it is not allowed. Works only if the script is started from the right folder. |
| The script | `source "${SCRIPT_DIR}../common/text-tools.sh"` | `SCRIPT_DIR` is declared once (LIB-002). It ends in `/`. It is empty when the script was started by its bare name, so no `/` follows it. Works from any working directory. |
| A directory the environment names | `source "${LIB_DIR}/text-tools.sh"` | The variable's name ends in `_DIR` and is imported as `readonly LIB_DIR="${LIB_DIR:-default}"` (CFG-002). A `/` follows it. |

The checker never follows an import (F9). It judges how the line is written, and it treats `name::function` (the library's file name without `.sh`, hyphens as underscores) as a call into the imported library, not as an external command (REQ-002). It cannot tell whether the imported file really is a library, or what its functions do; that is outside what it can see, as with any external program (section 6). Leave a blank line before the imports, as with any group of statements (LAY-002).

**A library may call another library (LIB-003).** A library cannot import, so it lists the stems of the libraries whose functions it calls. It does so in a header line `# Depends: other_lib another_lib`, after `# Requires:`, in alphabetical order. The calls need no `# Requires:` entry. The checker checks the line against the calls; it cannot check that the file exists. The importing script imports both libraries.

**The runtime library, `runtime.sh` (LIB-004, LIB-005).** The standard's own functions (`log`, `die`, `on_error`, `require_commands`, `require_integer`, `start_run_log`, `end_run_log`, `cleanup`, `on_signal` and `trap_signals`) and the state they use (`RUN_LOG`, `CLEANUP_PATHS`, `INTEGER_PATTERN`, `RUN_LOG_DIR`) are held once, in a library named `runtime.sh`. The reference copy is `standard/bash/canonical/runtime.sh` (without its first comment line). Copy it unchanged into the folder of the scripts that import it. A medium or large script imports it and does not define or declare any of those; importing it makes a script at least medium. A small script keeps its own `log` and `die`, and does not import it. The constitution gives the smallest scripts a one-file log, and the larger ones a new file for each run. A script that does not import it may still carry the blocks itself, copied exactly.

- It is imported only as `source "${SCRIPT_DIR}runtime.sh"`, once, as the first import. Soft links are not resolved: the file must be beside the path the script is started by. A missing file stops the script at the import line with Bash's own message and status 1, before any log exists.
- The checker compares the file named `runtime.sh` with the standard's text, word for word, comments and blank lines aside. It checks each script's import line as written. It does not open the imported file from a script (F9), so a passing script means "the import is correct", not "`log` produces the correct output". The project makes sure `runtime.sh` is in the repository. It also passes the file to the checker in the same run as the scripts that import it.
- The library reads `SCRIPT_NAME`, which the importing script declares before the import. It is the one contract a script and `runtime.sh` share.
- `ShellCheck` cannot follow `source "${SCRIPT_DIR}..."`. Put `# shellcheck source=./runtime.sh` above the import. Set `source-path=SCRIPTDIR` in the project's ShellCheck configuration. HDR-005 forbids only `shellcheck disable`.
- `SCRIPT_DIR` has one form. Command substitution is not allowed in top-level constants (ERR-003), so `dirname` and `cd ... && pwd` are rejected.
- A library may call `log`, `die` and the other runtime functions without listing them in `# Requires:`. The importing script supplies them, and the checker cannot verify that.
- A script that imports it does not define those functions again, and it does not declare `RUN_LOG_DIR`, `INTEGER_PATTERN`, `RUN_LOG` or `CLEANUP_PATHS`. The library makes the first two read-only, and a second `readonly` would stop the script (LIB-005, OBS-002, ERR-007).

<!-- rules:begin LIB -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| LIB-001 | A library is imported only by a top-level line `source "PATH"`: the word `source` (not `.`), one argument and no redirect. PATH is in double quotes and is one of three forms: relative to the current directory, `"./dir/name.sh"` (or starting `../`; a bare name is searched in `PATH`, so it is not allowed); relative to the script, `"${SCRIPT_DIR}dir/name.sh"`; or relative to a directory the environment names, `"${LIB_DIR}/dir/name.sh"`, where the variable's name ends in `_DIR` and is imported in the environment block as `readonly LIB_DIR="${LIB_DIR:-default}"` (CFG-002). The rest of PATH is literal text of parts joined by `/`: every part before the last is `.`, `..` or a lower-case folder name (letters, digits, `-` and `_`), and the last is a file name `name.sh` (NAM-005). Nothing else is expanded in the path. The checker does not follow the import (F9), so it cannot tell whether the file is a library; its own header says so (HDR-002). | Sharing code by `source` runs another file as code, so it is written in a few fixed ways where a reader and the checker can see what is imported. A path built from anything else could reach any file. A path relative to the current directory depends on where the script is started from; the other two forms do not. | Write `source "./common.sh"` for a library next to where the script runs, `source "${SCRIPT_DIR}../common/name.sh"` for one beside the script, or `source "${LIB_DIR}/name.sh"` with `LIB_DIR` imported in the environment block, as a top-level line after the other constants. | P2, P4 | F |
| LIB-002 | A script that imports a library from `SCRIPT_DIR` declares `readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"` once, among the other constants and after `SCRIPT_NAME`. `SCRIPT_DIR` has no other form: it is the folder the script was started from, with its trailing `/`, and empty when the script was started by its bare name. A script that does not use it need not declare it. | Every import is relative to the script's own folder, so it works from any working directory. One fixed way to find that folder avoids `cd`, `dirname` and `pwd` in the middle of the constants. | Add `readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"` straight after `readonly SCRIPT_NAME="${0##*/}"`, and remove any other definition of `SCRIPT_DIR`. | P2, P4 | F |
| LIB-003 | A library that calls a function of another library, `stem::function` with a stem that is not its own, lists that stem in a header line `# Depends:` (after `# Requires:`), and the call is not an external command. The line holds stems (lower-case letters, digits and `_`) in alphabetical order, each once, never the library's own; every foreign stem the library calls is listed and every stem listed is called. A library that calls no other library has no `# Depends:` line, and an executable never has one (it imports with `source`, LIB-001). The checker does not follow the dependency: it cannot tell whether the library exists (PRD F9). | A library cannot import, so its dependence on another library would otherwise be hidden in the calls. Naming it in the header puts what the library needs from outside in one place, as `# Requires:` does for commands, and tells the reader which libraries a script must import. | Add `# Depends: stem` after `# Requires:` for each other library the functions call, or remove the stem you do not call. | P6, P2 | F |
| LIB-004 | A file named `runtime.sh` declares `# script-kind: library` and holds exactly the standard's runtime library, word for word: `RUN_LOG_DIR` and `INTEGER_PATTERN`, the state `RUN_LOG` and `CLEANUP_PATHS`, and the functions `log`, `die`, `on_error`, `require_commands`, `require_integer`, `start_run_log`, `end_run_log`, `cleanup`, `on_signal` and `trap_signals` in that order. Comments and blank lines are not compared. It is the only library whose top level holds state. Like `interactive.sh` (LIB-006) it has functions with plain names and imports a value from the environment, so STX-103 does not apply to it, nor STX-101, and it may read `SCRIPT_NAME`, which the importing script declares. The first line of code that differs is reported. | Medium and large scripts get their logging, error trace, run log and clean-up from this one file, so every run of every script leaves the same trail (P8). If it could differ, a script that passes would not behave like the standard. The checker compares the file; it cannot tell which copy a deployed script loads, so the project passes this file to the checker with its scripts. | Replace the file with the reference `runtime.sh` from the standard, and change the script that needs something different, not this file. | P4, P8 | F |
| LIB-005 | A script that imports the runtime library does it with exactly `source "${SCRIPT_DIR}runtime.sh"`, once, as the first library it imports. No other form is allowed for it (not the current-directory form, not an environment directory, not a folder name), because those can point outside the project. A script that imports it defines none of its functions (`log`, `die`, `on_error`, `require_commands`, `require_integer`, `start_run_log`, `cleanup`) and declares none of its state: not `RUN_LOG_DIR` or `INTEGER_PATTERN` here, and not `RUN_LOG` or `CLEANUP_PATHS` (OBS-002, ERR-007), because the library makes them read-only or owns them. It counts as at least a medium script (TIR-002). | The file must be one that was seen and checked with the project (P6). Relative to the script it is the file beside it; the other forms can reach a copy that was never checked. One form, in one place, lets the reader and the checker find it. | Write the import as `source "${SCRIPT_DIR}runtime.sh"` straight after `readonly SCRIPT_DIR=...`, before any other import, and put `runtime.sh` in the same folder as the script. | P6, P4 | F |
| LIB-006 | A file named `interactive.sh` declares `# script-kind: library` and holds exactly the standard's interactive library, word for word: the constant `TERM` and the functions `require_terminal`, `ask`, `confirm` and `paint` in that order. Comments and blank lines are not compared. Like `runtime.sh` (LIB-004) it has functions with plain names and imports a value from the environment, so STX-101 and STX-103 do not apply to it. The first line of code that differs is reported. | Every interactive script then asks, answers and colours the same way, and stops the same way when nobody is there. If the file could differ, a script that passes would not behave like the standard. The checker compares the file; it cannot tell which copy a deployed script loads, so the project passes this file to the checker with its scripts. | Replace the file with the reference `interactive.sh` from the standard, and change the script that needs something different, not this file. | P4 | F |
| LIB-007 | A script that imports the interactive library does it with exactly `source "${SCRIPT_DIR}interactive.sh"`, once, straight after the import of `runtime.sh`, which it needs (`ask` and `confirm` call `die`). No other form is allowed for it. A script that imports it defines none of its functions (`require_terminal`, `ask`, `confirm`, `paint`) and does not declare `TERM`, which the library makes read-only. | The file must be one that was seen and checked with the project (P6). One form, in one place, lets the reader and the checker find it, and a second definition of a function would replace the checked one. | Write the import as `source "${SCRIPT_DIR}interactive.sh"` on the line after `source "${SCRIPT_DIR}runtime.sh"`, and put `interactive.sh` in the same folder as the script. | P6, P4 | F |
<!-- rules:end LIB -->

### INT: interactive scripts

A script that waits for a person (a prompt, a menu, a colour) says so in its header with `# Interactive: yes`, straight after `# script-kind:`. The checker never guesses it (F7). It checks that the header and the code agree in both directions: a script that prompts must declare it (INT-005), and a script that declares it must use the library for it (INT-001). Nothing else in the standard is relaxed for an interactive script: there is no interactive dialect.

**The interactive library, `interactive.sh` (LIB-006, LIB-007).** It is a second reserved library, imported like `runtime.sh` and straight after it: `source "${SCRIPT_DIR}interactive.sh"`. It has four functions and one constant. `runtime.sh` is not changed, so a script that never prompts is not affected.

| Function | What it does |
| --- | --- |
| `ask MESSAGE DEFAULT` | Asks on the terminal, and prints the answer on standard output, or `DEFAULT` when the answer is blank or the input ends. |
| `confirm ASSUME MESSAGE` | Asks a yes or no question and returns 0 for yes and 1 for no (blank is no). When `ASSUME` is `1` it returns 0 without asking. Pass `"${assume_yes}"`, which the `--yes` option sets (INT-003). |
| `paint COLOUR TEXT` | Prints a line of text in `red`, `green`, `yellow` or `bold`, only when standard output is a terminal, `NO_COLOR` is not set and `TERM` is not `dumb`. Otherwise it prints the plain text. |
| `require_terminal MESSAGE` | Used by the other two. It stops the script with status 2 when there is no terminal to ask on. |

- Prompts read from `/dev/tty`, never from standard input, so a pipe is data and never an answer. The prompt is written to the terminal, not to standard output, so results can still be piped (CLI-006).
- With no terminal and no `--yes`, the script stops with status 2 and says what it could not ask. It never hangs and never answers for the person.
- An interactive script is at least a medium script (TIR-002), so it has the signal traps and the run log that end a run cleanly when the person presses Ctrl-C.
- The standard does not require a question before a destructive step. Whether a command is destructive depends on its arguments, which the checker cannot judge.

<!-- rules:begin INT -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| INT-001 | A script that waits for a person says so in its header with the line `# Interactive: yes`, straight after `# script-kind:` (HDR-004). The value is `yes` and no other, and only an executable has the line. A script that declares it imports `interactive.sh` (LIB-007) and calls at least one of its functions `ask`, `confirm` and `paint`. | Whether a script waits for a person decides how it must behave when nobody is there. The header is the one place a caller can read that without running the script, and the checker never guesses it (PRD F7). | Add `# Interactive: yes` after `# script-kind: executable`, import `interactive.sh`, and ask and paint through it; or remove the line from a script that does not wait for a person. | P2 | F |
| INT-002 | An interactive script asks only through `ask` and `confirm`: it has no `read -p`, no `select` and no word `/dev/tty`. A `read` that takes a file or a here-string for data is not a prompt and is not affected. | One way to ask means one rule for the answer (a default, no terminal, a blank line), and one place that handles a script run with nobody there. | Replace the prompt with `ask` or `confirm`. | P1, P4 | F |
| INT-003 | A script that calls `confirm` has a `--yes` option: a `case` branch whose pattern is `--yes`. Every call of `confirm` has two arguments, and the first is the expansion of a variable that holds the answer to give without asking (`confirm "${assume_yes}" 'Delete these?'`), not a fixed word. | An unattended run must be able to say yes in advance, and a script must never hang or stop without saying why. A fixed first argument would either always ask or never ask. | Add a `--yes` branch that sets the variable, and call `confirm "${assume_yes}" 'Question?'`. | P1 | F |
| INT-004 | Colour and style are written only through `paint`. A word has no escape sequence (`\033[`, `\e[`, `\x1b[`, or the escape character before `[`), and `tput` is not run with `setaf`, `setab`, `bold`, `sgr0`, `smso`, `rmso`, `rev` or `dim`. `paint` itself is in `interactive.sh`. | Colour then follows the terminal and `NO_COLOR` the same way in every script, and never reaches a log or a pipe. | Write `paint red 'text'` in place of the escape sequence. | P4 | F |
| INT-005 | A script without the line `# Interactive: yes` does not wait for a person: it does not import `interactive.sh`, and has no `read -p`, no `select` and no word `/dev/tty`. | It is the other direction of INT-001, so a prompt cannot hide in a script that claims to run unattended, and a hook or a scheduler can trust the header. | Add `# Interactive: yes` and use `ask` and `confirm`, or remove the prompt. | P2 | F |
<!-- rules:end INT -->

### SEC: security shape

<!-- rules:begin SEC -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| SEC-001 | Temporary files and directories come from `mktemp` with a template ending in `XXXXXX`, and never with `-u` or `--dry-run`, which only make up a name. No literal `/tmp/...` path, and no names built from `$$`, `$RANDOM` or `date` (a word that expands one of them and also has fixed text containing `/` or `.`). The template given to `mktemp` is not judged for that: `mktemp` adds the random part, so `$$` before it is allowed. | Predictable names let another user create or swap the file first (a symlink attack), and parallel runs collide. `mktemp -u` makes no file at all, so there is nothing to clean up and the name can be taken first. | Use `mktemp "<base>.XXXXXX"` and append the result to `CLEANUP_PATHS`. | P1 | A |
| SEC-002 | `curl` carries `--fail` (or `-f`, `--fail-with-body`) and `--max-time` (or `-m`). `-k` and `--insecure` are banned. `wget` carries `--timeout` (or `-T`), and `--no-check-certificate` is banned. | Without `--fail`, an error page is saved as if it were the file. Without a timeout, the script can hang. Switching off certificate checks removes the point of HTTPS. | Add `--fail --max-time <seconds>` to `curl` (or `--timeout` to `wget`), and remove the option that skips certificate checks. | P1, P6 | A |
| SEC-003 | No world-writable modes in `chmod`: an octal mode whose last digit has the write bit (2, 3, 6 or 7), or a symbolic clause with `o` or `a` that adds or sets `w`. `chmod +w` with no "who" depends on the umask and is not flagged. | Any local user could then change the file. | Use a restrictive mode such as `chmod 640`. | P1 | A |
| SEC-004 | No `sudo`, `su` or `doas`, including behind wrappers such as `env`. | Privilege escalation is the caller's decision. A hidden `sudo` can hang on a password prompt, and doesn't exist in Git Bash or most containers. | Remove `sudo`, and document that the script must be run with the privileges it needs. | P1, P6 | A |
| SEC-005 | A secret-like variable (the CFG-001 names, case-insensitive) is not expanded as an argument of an external command, alone or inside a larger string (`"Bearer ${token}"`). Pass it on standard input, in a file or in the environment (`TOKEN="${token}" cmd`). The length `${#name}` is not the secret and is not reported. Builtins, functions, assignments and copies to another variable are not covered; the rule does not follow copies, nor a secret placed inside a command substitution. A name ending in `_file`, `_path` or `_dir` (any case) is a location, not a secret, and is not covered. | Command-line arguments are visible to other users in process listings. | Pass the secret on standard input, or in a file with restricted permissions, instead of as an argument. | P7, P1 | A |
| SEC-006 | The format (first argument, after `-v name` and `--`) of `printf` is a string literal with no expansion. | `printf "${var}"` treats `%` and `\` in the variable as formatting, so data can crash or alter the output. | Use a literal format and pass the value as an argument: `printf '%s\n' "${value}"`. | P1, P2 | A |
| SEC-007 | `ssh` and `scp` do not turn off host-key checking: no argument contains `StrictHostKeyChecking=no` or `UserKnownHostsFile=/dev/null` (any case, quoted or joined to `-o`). | It removes the check that you are talking to the machine you meant to. | Remove the option, and add the host to the known hosts properly. | P1 | A |
| SEC-008 | A command that redirects its standard output to a file (`>`, `>>`, `>\|`) does not expand a secret-like variable (the CFG-001 names, case-insensitive, location names excepted) unless an earlier `umask` in the script sets the group and other bits to 7 (for example `077`; both digits must be 7). The length `${#name}` is not reported. The rule does not follow copies, here-document bodies or `tee`. | A file created with the default umask is readable by other users, and a secret written into it is exposed before anyone restricts it. | Run `umask 077` before the file is created, or create it with `install -m 600` and write to it afterwards. | P7, P1 | A |
<!-- rules:end SEC -->

### PLT: platforms (Linux, macOS, Git Bash, containers)

<!-- rules:begin PLT -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| PLT-001 | No command or flag in the portability table (Appendix A): `sed -i`, `date -d` and `-v`, `grep -P`, `find -printf` and `-regextype`, any `stat`, `base64 -w` and `-D`, and `timeout`, `tac`, `shuf`, `nproc` and `numfmt`. (`xargs` is PIP-004's and `mktemp` without a template is SEC-001's.) | The command behaves differently, or is missing, on one supported platform, so the script fails on that machine only. | Replace the command with the alternative in appendix A. The finding names it. | P1, P6 | A |
| PLT-002 | Platform detection (`uname`, `$OSTYPE`, `$MSYSTEM`) appears only inside one function, `detect_platform`, which prints `linux`, `macos`, `windows` or `unknown`. Everything else branches on its result with `case`; testing the function directly in `[[ ]]` fails. | Platform differences stay in one place instead of spreading through the script. | Move the platform test into `detect_platform` and use `case` on its output. | P4, P5 | A |
| PLT-003 | No absolute path to a command (`/usr/bin/awk`), and no `/proc`, `/sys` or `/etc/os-release` path. `/dev/null`, `/dev/stdin`, `/dev/stdout` and `/dev/stderr` are allowed. | Locations differ: Git Bash maps `/usr/bin` differently, and macOS has no `/proc`. | Call the command by name and let `PATH` find it. For `/proc` and `/sys`, use a portable command or drop the check. | P1, P6 | A |
| PLT-004 | A literal argument starting with `/` passed to a native Windows tool (`docker`, `kubectl`, `az`, `aws`, `gcloud`, `terraform`) needs `MSYS_NO_PATHCONV=1`, exactly, as a prefix on that command. An earlier `export`, `env MSYS_NO_PATHCONV=1` or a quoted `"1"` does not count, and `//bin/sh` is still reported. A path after `=` or `:` inside an argument (`--opt=/path`, `host:/path`) is not checked. | Git Bash silently rewrites such arguments (`/data` becomes `C:/Program Files/Git/data`). | Prefix the command with `MSYS_NO_PATHCONV=1`. | P1 | A |
| PLT-005 | No `ln -s` (`-s` alone or in a bundle of options, or `--symbolic`). Words after `--` are file names. Only the command `ln` is checked: not `cp -s`, and not a command written with a path such as `/bin/ln`. | On Windows, creating symlinks needs special privileges, and Git Bash may copy the file instead without saying. | Copy the file, or have the caller create the link. | P1 | A |
<!-- rules:end PLT -->

### Platform support

The checker never runs scripts, so "clean on Linux, macOS, Git Bash and Alpine" depends on which constructs the standard allows. This table says how each platform is covered and how well that is established.

| Platform | Bash | Userland | Established by |
| --- | --- | --- | --- |
| Linux (glibc) | 5.0 or later on current distributions. Older releases such as RHEL 8 (Bash 4.4) are below the baseline. | GNU coreutils and findutils | Reasoning only. The example uses options GNU supports. |
| macOS 27 or later | The system Bash is 3.2, so install 5.0 or later (for example with Homebrew). The version guard stops older shells with a clear message (tested on the system Bash 3.2.57). | Berkeley Software Distribution (BSD) | The corpus ran natively on macOS 27.0.1 with Bash 5.3.20 and the system's own tools only: 27 of 27 checks passed. That includes `find -exec ... {} +` with and without matches, `mktemp` with a template, `date -u`, `df -P`, `sort`, `awk`, `wc`, `gzip`, `mv` and `rm` with `--`. |
| Windows, Git Bash | 5.x from MSYS2 | GNU, via MSYS2 | Reasoning only. Known quirks: path conversion of arguments starting with `/` (PLT-004), symlinks (PLT-005), slow process creation, and a possible locale and encoding problem (LOC-001). |
| Alpine (containers) | Install `bash`. Tested with 5.2.37 (and earlier with 4.4.23, before the baseline moved to 5.0). | BusyBox and musl | The corpus ran on Alpine with BusyBox under both versions: 27 of 27 checks passed each time. |

Each rule that touches a platform difference is recorded with its reason, so a wrong claim can be found and corrected in one place (PLT-001 and Appendix A).

### QUO: quoting

<!-- rules:begin QUO -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| QUO-001 | Every parameter expansion and command substitution in a command word, `for` list item, array element or redirect target is double-quoted. Exceptions: inside `[[ ]]` and arithmetic, assignment right-hand sides (including `local y=$x`), `case` subjects, array subscripts, and `${#name}`, `$#`, `$?`, `$$` and `$!`. | Unquoted values are split on spaces and expanded as file patterns. A filename with a space becomes two arguments, and an empty value disappears. With untrusted input it is also an injection route. | Wrap the expansion in double quotes: `"${name}"`. | P2 | A |
| QUO-002 | Use `"$@"`. Never `$*`, and never unquoted `$@`. | Only `"$@"` passes each argument through intact. The other forms merge or split them. | Replace `$*` or bare `$@` with `"$@"`. | P2 | A |
| QUO-003 | Variables use braces (`"${name}"`), except positional and special parameters (`$1`, `$@`, `$?`, `$#`). | Braces mark exactly where a name ends: `$name_suffix` is a different variable from `${name}_suffix`. One form means readers never have to check. | Write `"${name}"` instead of `"$name"`. | P4 | A |
| QUO-004 | Single quotes for strings with no expansion; double quotes only when expanding. | Single quotes tell the reader that nothing inside will change. Double quotes then signal that something will. | Use single quotes for text with no expansion. | P4 | A |
| QUO-005 | The right-hand side of `=~` is an unquoted expansion of a `readonly` pattern constant (`[[ "${v}" =~ ${INTEGER_PATTERN} ]]`), never an inline literal. | Quoting inside regexes has changed between Bash versions and is easy to get wrong. A named constant reads clearly and behaves the same everywhere. | Put the pattern in a `readonly` constant and write `=~ ${PATTERN}`. | P2, P3 | A |
<!-- rules:end QUO -->

### BAN: banned constructs

<!-- rules:begin BAN -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| BAN-001 | No `eval`. | `eval` runs a string as code, so any data that reaches it becomes code. It is hard to read and a classic injection route. | Remove `eval`. Use arrays for commands (`"${cmd[@]}"`) and `case` for choices. | P5, P6 | A |
| BAN-002 | No backtick command substitution. Use `$(...)`. | Backticks are easily mistaken for quotes and don't nest cleanly. `$(...)` nests and reads clearly. | Replace the backticks with `$(...)`. | P4 | A |
| BAN-003 | No `[ ]` or `test`. Use `[[ ]]`. | `[ ]` is an ordinary command, so unquoted operands and `<`/`>` misbehave. `[[ ]]` is shell syntax with safer parsing. | Replace `[ ... ]` with `[[ ... ]]`. | P4 | A |
| BAN-004 | No `function` keyword. Use `name() {`. | There are two ways to define a function and they behave slightly differently. Using one avoids mixed styles. | Write `name() {` and drop the `function` keyword. | P4 | A |
| BAN-005 | Use `source`, not `.`. The path must be one quoted string: double quotes when it has an expansion, single quotes when it has none (QUO-004). Sourced files are never followed. | A single dot is easy to miss on a page. A quoted path survives spaces. | Write `source "path"` with a double-quoted path. | P4, P6 | A |
| BAN-006 | No `expr`, `let` or `$[ ]`. Use `$(( ))` or `(( ))`. | These are older forms, some start a separate process, and one is deprecated. One arithmetic form is enough. | Use `(( ... ))` or `$(( ... ))`. | P4 | A |
| BAN-007 | No loops over command output split by the shell (`for f in $(ls)`). Use `while read -r` or `mapfile`. | The output is split on whitespace, so a name with a space breaks into pieces. Reading line by line keeps each item whole. | Capture the output, then `mapfile -t` it into an array or loop with `while IFS= read -r`. | P1 | A |
| BAN-008 | `read` always has `-r`. | Without `-r`, backslashes in the input are treated as escapes and silently changed. | Add `-r` to `read`. | P1 | A |
| BAN-009 | No piping into a shell interpreter (`curl ... \| bash`, also when it is written with a path such as `/bin/bash`). | It runs code nobody has reviewed, and a dropped connection can run a half-downloaded script. | Download to a file, check it, then run it as a separate step. | P6 | A |
| BAN-010 | No indirect expansion (`${!name}`, `${!array[0]}`; the index list `${!array[@]}` is not indirect) and no namerefs (`declare -n`, `local -n`). | The meaning of a name then depends on another variable's value, so a reader can't tell what is read by looking at the line. | Pass values as arguments, or return them on standard output, instead of by variable name. | P5 | A |
| BAN-011 | Use `command -v`, not `which`. | `which` differs between systems and is missing on some. `command -v` is built in and consistent. | Replace `which cmd` with `command -v cmd`. | P4 | A |
| BAN-012 | `echo` takes no options and only literal text. Anything else uses `printf`. | `echo` handles options and escape characters differently across shells and versions. `printf` is precisely defined. | Replace `echo` with `printf '%s\n' "..."`. | P5 | A |
| BAN-013 | No `sh -c` or `bash -c` with a command string. `-c` is reported only when it is an option of the shell itself, that is, before the first word that is not an option (the script, or a script held in a variable); a `-c` after the script belongs to the script. `--` ends the shell's options, and `-o`, `+o`, `-O`, `--rcfile` and `--init-file` take a value, which is not the script. | It runs a string as code, with the same hazards as `eval`: quoting gets harder at each layer, and data that reaches the string becomes code. | Put the commands in a function and call it. | P5, P6 | A |
<!-- rules:end BAN -->

### PIP: pipelines, chains and xargs

`\|` is the pipe. Related rules elsewhere: ERR-001 (`pipefail`), LAY-008 (maximum `&&`/`\|\|` chain length), LAY-009 (maximum pipeline stages). PIP-003 was withdrawn when `xargs` was banned, and its ID is not reused.

<!-- rules:begin PIP -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| PIP-001 | A pipeline of more than two stages puts one stage per line, with `\|` last on each line (a comment may follow) and every later stage indented two spaces from the first stage's line. | On one line the stages blur together. One per line lets each stage be read, and commented, on its own. | Break after each `\|` and indent the next stage two spaces. | P3 | A |
| PIP-002 | `A && B \|\| C` is not allowed. | It looks like if/then/else, but `C` also runs when `B` fails. That is a quiet logic bug. Use an `if`. | Rewrite it as an `if` with an `else`, laid out over several lines. | P1 | A |
| PIP-004 | No `xargs`. Use `find ... -exec cmd {} +` or a `while IFS= read -r` loop. | On empty input GNU `xargs` runs the command once unless given `-r`, while BSD `xargs` never does, and older macOS releases may not accept `-r`. The same line can behave differently on Linux, macOS, Git Bash and Alpine. `find -exec ... {} +` behaves the same on all four. | Replace `xargs` with `find ... -exec cmd {} +` or a `while IFS= read -r` loop. | P1, P5 | A |
| PIP-005 | No `cat file \| cmd`: `cat` with exactly one operand and no options, first in a pipeline. Use `cmd < file`. | The extra process and stage add nothing. A redirect says the same thing more simply. | Replace `cat file \| cmd` with `cmd < file`. | P5 | A |
| PIP-006 | A loop is never a pipeline stage. Feed it from a file (`done < file`) or a here-string of a captured variable (`done <<< "${output}"`). No process substitution (`<(...)`, `>(...)`) anywhere. | A loop at the end of a pipe runs in a subshell, so any variable it sets is lost when it ends. Process substitution hides its command's exit status, so a failing source goes unnoticed. | Capture the output in a variable first, then loop with `done <<< "${output}"`. | P1 | A |
<!-- rules:end PIP -->

### FLO: if, case and loops

<!-- rules:begin FLO -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| FLO-001 | An `if` has at most `max_elif_branches` `elif` branches (threshold). | A long ladder of conditions is hard to follow and hides which one applies. Use `case` or split the logic into functions. | Replace the ladder with a `case`, or move the branches into functions. | P3, P5 | A |
| FLO-002 | An `if`/`elif` chain with at least one `elif` in which every condition is a single test of the same variable against a literal is written as `case`. The forms are `[[ "${v}" == literal ]]` (or `=`) and `(( v == number ))`; conditions joined by `\|\|` on the same variable count; a pattern (`a*`) or `=~` is not a literal. A final `else` does not stop the rule applying. | `case` shows at a glance that one value is being matched, and each option sits on its own line. | Rewrite the chain as a `case` on the variable. | P3 | A |
| FLO-003 | An `if` with any `elif` ends with an explicit `else`. | If nothing matches, the script should do something visible. Otherwise an unexpected value silently falls through. | Add an `else` branch that handles the remaining case. | P1 | A |
| FLO-004 | Every `case` has a `*)` branch. | The same reason: a value nobody planned for must be handled on purpose, even if that is to stop with an error. | Add a `*)` branch that handles or rejects any other value. | P1 | A |
| FLO-005 | No empty branch, and no branch containing only `:`. A branch is `then`, `elif`, `else`, `do`, a `case` branch, a function body or a `{ }` group. A branch with no command at all does not parse (PRS-001); a `case` branch whose body is only `;;` fails. Invert the condition instead. | An empty branch makes the reader wonder whether something was forgotten. | Invert the condition so the branch holds the real work. | P3 | A |
| FLO-006 | `$?` is not tested. Write `if cmd; then` or `cmd \|\| handler`. The exception is `$?` in the first statement of a function that a `trap` calls (`local status="${?}"`). | Under `set -e`, a failing command stops the script before the `$?` check is reached, so the check is dead code. Testing the command directly always works. | Test the command directly: `if cmd; then ...` or `cmd \|\| handler`. | P1 | A |
| FLO-007 | A loop that reads lines is `while IFS= read -r line`: empty `IFS`, the option `-r` only, and one variable. | Without `IFS=`, leading and trailing whitespace is silently stripped from each line. | Write `while IFS= read -r line; do`. | P1 | A |
| FLO-008 | `while true`, `while :` and `until false` must contain a `break` of that loop, a `return` or an `exit`. | A loop with no visible way out is either a bug or hides its exit somewhere else. | Add a `break`, `return` or `exit` under the condition that should end the loop. | P1 | A |
| FLO-009 | `break` and `continue` take no numeric argument. | Jumping out of several loops at once is hard to follow. Move the inner loop into a function and `return`. | Remove the number. Move the inner loop into a function and `return` from it. | P5 | A |
| FLO-010 | A `for` loop over a glob (an unquoted `*`, `?` or `[...]`) requires `shopt -s nullglob` set earlier in the file, judged by position in the text (inside an earlier function or branch counts). `shopt -u nullglob` does not count, and cancels an earlier `shopt -s nullglob`; `set -o nullglob` does not count. That line is permitted at the top level (STX-002). | If nothing matches, Bash passes the literal pattern `*.log` to the loop, which then runs once on a file that doesn't exist. | Add `shopt -s nullglob` after `inherit_errexit`. | P1 | A |
<!-- rules:end FLO -->

### ARR: arrays and lists

For lists of items, use arrays. Never a string with spaces in it. Because namerefs are banned (BAN-010), a list passes to a function as separate arguments: `process "${items[@]}"`.

<!-- rules:begin ARR -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| ARR-001 | Every element in an array assignment is a literal or a double-quoted expansion; an unquoted expansion, command substitution or pattern fails (`[index]=` elements are read by their value). Command output goes into an array in two steps: capture it (`output="$(cmd)"`), then `mapfile -t name <<< "${output}"` only when `output` is not empty, tested with `-n` in an enclosing `if`. Never `name=( $(cmd) )`. `mapfile` always has `-t`. | `name=( $(cmd) )` splits the output on whitespace and expands patterns, so items with spaces break and `*` is replaced by filenames. Capturing first keeps the command's exit status. An empty here-string would otherwise give one empty element. Without `-t`, each element keeps its trailing newline. | Capture with `output="$(cmd)"`, then `mapfile -t name <<< "${output}"` inside `if [[ -n "${output}" ]]`. | P1, P2 | A |
| ARR-002 | Arrays are expanded only as `"${name[@]}"`. Never `${name[*]}`, never `$name` or `${name}` (which give only the first element), never an unquoted `${name[@]}`. Counts (`${#name[@]}`), keys (`${!name[@]}`) and single elements (`${name[0]}`) are allowed. | Only the quoted form keeps every element intact. The others merge items, drop them or split them again. | Expand it as `"${name[@]}"`. | P2 | A |
| ARR-003 | Arrays are declared explicitly before use, in the same function or at the top level: `local -a name=()`, `declare -a`, `readonly -a`, or `-A` for associative arrays. | Assigning `name=(...)` without a declaration leaves the reader to spot that it is an array, and in a function it creates a global. | Declare it with `local -a name=()`. | P2, P1 | A |
| ARR-004 | A temporary array lives inside a function and is `local -a`. A top-level array is a constant: `readonly -a NAME=(...)`. The one exception is `CLEANUP_PATHS` (ERR-007). | A temporary list at script level can be changed by any function, so its contents at any given moment can't be known from the text. Local scope ends the question. | Make the array `local` inside a function, or `readonly -a` at the top. | P1, P4 | A |
| ARR-005 | A command held in a variable is held as an array and run as `"${cmd[@]}"`. In command position, after any wrapper, a word with a parameter expansion other than exactly that fails. `command -v name` is a lookup, not a command. | `cmd="ls -l ${dir}"; $cmd` splits on spaces and breaks on any argument containing one. An array keeps each argument whole. | Build the command as an array and run it as `"${cmd[@]}"`. | P1, P5 | A |
| ARR-006 | `IFS` is assigned only as a prefix to a single `read` (for example `IFS=, read -r -a parts <<< "${value}"`). Never assigned on its own, never with `local`, and never as a prefix to another command. | A changed `IFS` silently alters how every later expansion is split. Limiting it to one command keeps the change contained. | Use `IFS=<separator> read -r -a parts <<< "${value}"` and remove the standalone assignment. | P1 | A |
<!-- rules:end ARR -->

### FUN: functions

<!-- rules:begin FUN -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| FUN-001 | Inside a function, positional parameters appear only on the right of a `local name=` assignment, using `:?` when required (`local dir="${1:?directory required}"`). `"$@"` may be passed on or iterated. `main` is exempt (its argument loop may use `$1`, `$#` and `shift`). | Names document what each parameter is. `:?` fails with a clear message instead of a vague unbound-variable error. | Start the function with `local name="${1:?name required}"` and use the name. | P3, P1 | A |
| FUN-002 | A function has at most `max_function_params` positional parameters (threshold): the highest number used, so `${5}` means five. | Many positional parameters are hard to remember in order. Beyond a few, the call is easy to get wrong. | Group related values, or split the function. | P3 | A |
| FUN-003 | A function is not named after a Bash builtin, or after a command in the portability table or the `Requires:` list. | A function called `cd`, `rm` or `date` silently replaces the real command for every later call. | Rename the function so it doesn't match a builtin or command. | P2, P5 | A |
| FUN-004 | A function whose name starts with a read verb (`check`, `count`, `find`, `get`, `has`, `is`, `list`, `print`, `read`, `report`, `show`, `validate`, `verify`) does not delete, stop a process, or run code it cannot see. Deleting is `rm`, `rmdir`, `unlink`, `shred`, `truncate`, `find` with `-delete`, or `find` with `-exec`, `-execdir`, `-ok` or `-okdir` followed by one of those. Stopping is `kill`, `pkill` or `killall`, except `kill -0` and `kill -l`, which only test and list. Code it cannot see is `eval`, `source`, `.` and a command word that is not plain text (`"${cmd[@]}"`). `command -v` is a lookup, not a run. The same holds for each function it calls in the same file, at any depth, and the call is reported; a called function that itself starts with a read verb is judged on its own. | A name is a promise. A function called `check_cache` or `get_status` that deletes files or runs a command built at run time surprises everyone who calls it, and callers rely on a read-only name being safe. | Give the function an honest name (`remove_`, `clear_` or `stop_`), or move the deleting or stopping into its own function with such a name and call that from a function that does not claim to only read. | P2, P1 | A |
<!-- rules:end FUN -->

### HDC: here-documents

Whitespace inside here-document bodies is data and is never flagged by the whitespace rules.

<!-- rules:begin HDC -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| HDC-001 | The delimiter is quoted (`<<'NAME'`) unless the body contains an expansion. An unquoted delimiter requires at least one expansion in the body. | The opener tells the reader whether the text is literal or substituted. An unquoted delimiter around plain text is a trap for the next edit. | Quote the delimiter (`<<'NAME'`) for plain text, or add the expansion the unquoted form is meant for. | P2 | A |
| HDC-002 | No `<<-`. The closing delimiter starts at column 1. Indented text inside the body is data and is allowed. | `<<-` strips leading tabs, which LAY-001 bans anyway. A flush-left body makes the boundary obvious. | Change `<<-` to `<<` and move the body and delimiter to column 1. | P4 | A |
| HDC-003 | The delimiter is `UPPER_SNAKE_CASE` and names the content (`USAGE`), not a generic word (`EOF`, `END`, `EOT`, `EOL`, `TEXT`, `DATA`, `HEREDOC`, `HERE`, `DOC`, `STOP`, `MSG`). | A named delimiter says what the block is, which helps when several appear in one file. | Rename the delimiter to say what the text is, such as `USAGE`. | P3 | A |
| HDC-004 | A here-document has at most `max_heredoc_lines` lines (threshold), counted between the `<<` line and the closing delimiter. | A long block buries the logic around it. Longer text belongs in its own file. | Move the text to its own file, or shorten it. | P3 | A |
| HDC-005 | A here-document is never the input of a shell or remote shell (`bash`, `sh`, `dash`, `zsh`, `ksh`, `ash`, `ssh`, `eval`), directly or piped. | It is code written as a string, with the same quoting layers and injection risks as `eval`. | Put the commands in a function and call it. | P5, P6 | A |
<!-- rules:end HDC -->

### SUB: subshells, background jobs and signals

<!-- rules:begin SUB -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| SUB-001 | `cd` appears only inside a subshell `( ... )` or a command substitution; a `{ }` group is not enough. No `pushd` or `popd`. | A bare `cd` changes the working directory for every later line and every function called afterwards. That is invisible state. | Wrap the `cd` and the commands that need it in a subshell `( ... )`. | P1, P5 | A |
| SUB-002 | Subshells do not nest: a `( ... )` group is not inside another `( ... )` group. Command substitution `$( )` is not a subshell for this rule and starts a new context; `(( ))` is arithmetic, not a group. | Each level changes what environment applies, and nesting makes that hard to follow. | Flatten the subshells, or move the inner one into a function. | P5 | A |
| SUB-003 | A background job (`&`) is followed straight away by `pid=$!` into a `local` variable declared earlier in the same function, and that function runs `wait "${pid}"` where its status is used: as the condition of an `if` or `while`, or on the left of `\|\|` or `&&`. A bare `wait` and a plain `wait "${pid}"` statement fail. `disown`, `nohup` and `coproc` are banned. | A bare `wait` returns 0 whatever the jobs did, hiding failures. A job nobody waits for can outlive the function that started it. | Add `pid=$!` after the `&`, then `wait "${pid}"` in the same function and use the result. | P1, P5 | A |
| SUB-004 | **Medium and large.** The only `trap` commands are the two canonical lines: the ERR trap (OBS-004) and `trap cleanup EXIT`. The signal traps are installed by the call `trap_signals` (OBS-008), which follows them. They appear at the top level after the last function and before `main "$@"`. A missing `trap cleanup EXIT` fails. | The function a trap calls must exist, and the trap must be active before any work starts. Two fixed traps mean cleanup and failure tracing are handled the same way in every script. | Use only `trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR` and `trap cleanup EXIT`, placed before `main "$@"`. | P1, P4 | F |
| SUB-005 | `exec` appears only as the last command of `main` (for example `exec "$@"` in a container entrypoint). Any other `exec`, including `exec 3> file`, fails. | `exec` replaces the shell, so nothing after it runs and no trap fires. That is right for handing over to the real process (so it receives signals as PID 1), and surprising anywhere else. | Move `exec` to the last line of `main`. | P1 | F |
<!-- rules:end SUB -->

### NAM: naming

<!-- rules:begin NAM -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| NAM-001 | Functions are `lower_snake_case`. A library's are `lib_name::func`, both parts in lower snake case. | One convention makes function calls recognisable and distinct from constants. | Rename the function in `lower_snake_case`. | P4 | A |
| NAM-002 | Top-level constants are `UPPER_SNAKE_CASE` and declared `readonly`. The only mutable top-level variables are `RUN_LOG` (OBS-002) and `CLEANUP_PATHS` (ERR-007), and the pin `export LC_COLLATE=C`. | Upper case plus `readonly` signals "this never changes", and Bash enforces it. A mutable global lets any function change state somewhere else. | Rename it in `UPPER_SNAKE_CASE` and declare it `readonly`, or make it a `local` variable in a function. | P1, P4 | F |
| NAM-003 | Variables assigned inside a function are declared `local` earlier in that function and are `lower_snake_case`. The only exceptions are `RUN_LOG` in `start_run_log` and `CLEANUP_PATHS` appends. `declare` does not count as `local`; loop variables and the targets of `read`, `mapfile`, `getopts` and `printf -v` are assignments; a `VAR=x cmd` prefix is not. | Without `local`, a variable leaks into the whole script and can overwrite another function's value. | Add `local` and name it in `lower_snake_case`. | P1, P4 | A |
| NAM-004 | No single-letter names except `i`, `j`, `k` (allowed wherever they appear, since use as a loop counter cannot be seen). `_` marks a deliberately discarded value (UNU-001). A single-letter function name fails. | A single letter says nothing about what the value is. Loop counters are the conventional exception. | Give the variable a name that says what it holds. | P3 | A |
| NAM-005 | A file name, of an executable and of a library alike, matches `^[a-z][a-z0-9-]*\.sh$`. Which kind a file is comes only from its header (HDR-002), never from its name. | The name says what a file is before it is opened, and can't contradict the header. | Rename the file, for example `rotate-logs.sh` or `text-utils.lib.sh`. | P4, P2 | F |
| NAM-006 | Every word of a function name is at least three letters long, or one of `at`, `as`, `by`, `db`, `id`, `in`, `ip`, `is`, `no`, `of`, `ok`, `on`, `or`, `to`, `up`. A word is a part between `_` (and each side of `::` in a library name). One letter followed by digits (`x1`) or only digits is not a word. A name does not start or end with `_`. A single-letter name is NAM-004's. | A name like `x1`, `hr` or `do_it` says nothing about what the function does, so every reader has to open it to find out. Whole words name the job. | Rename the function with whole words that say what it does, for example `read_config` instead of `rc` or `x1`. | P3, P2 | A |
| NAM-007 | A function name has none of these vague words: `stuff`, `thing`, `things`, `foo`, `bar`, `baz`, `qux`, `misc`, `util`, `utils`, `helper`, `helpers`, `func`, `fn`, `stub`, `hack`. | A word like `stuff` or `helper` fills the name without saying what the function does. | Replace the vague word with what the function works on, for example `format_report` instead of `format_stuff`. | P3, P2 | A |
<!-- rules:end NAM -->

**How function names are judged (NAM-006, NAM-007, FUN-004).** A name is split at its underscores into words. Each word is looked up in a short list fixed in the checker. There is no dictionary and no language model, so the same file gives the same verdict on every machine. The lists are the ones printed in the rule texts above.

- A word has at least three letters, or is one of the fifteen short words (`at`, `as`, `by`, `db`, `id`, `in`, `ip`, `is`, `no`, `of`, `ok`, `on`, `or`, `to` and `up`). So `x1`, `hr`, `do_it`, `get_xq` and `_ts` fail, and `get_db_id`, `read_config` and `hash_sha256` pass.
- A name has no vague word. `stuff`, `thing`, `foo`, `helper`, `util` and the others fill a name without saying anything. `tmp` and `temp` are fine: they name something real.
- A name that starts with a read verb (`check`, `count`, `find`, `get`, `has`, `is`, `list`, `print`, `read`, `report`, `show`, `validate`, `verify`) is a promise that the function only looks. FUN-004 holds it to that for what the shell shows. It forbids deleting, stopping a process and running code the checker cannot see, in the function or in any function of the file that it calls.
- A noun-first helper such as `largest_files`, `extension_of` or `sql_in_recovery` is allowed. The standard does not require a verb first.

What the checker cannot judge is whether a well-formed name is the *right* one (`get_total` for something that returns a count of files), or what an external program does (see section 6).

### LAY: layout

<!-- rules:begin LAY -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| LAY-001 | Indent with two spaces. No tabs outside quoted strings and here-document bodies. | Tabs render at different widths in different editors. One indent gives every reader the same shape. | Replace tabs with two-space indents. | P4 | A |
| LAY-002 | Top-level groups are separated by exactly one blank line, and statements in a group by none. The groups, decided by the shape of the statement, are: the header with the strict-mode line; the version guard; the `shopt` and locale lines; the environment block (the `readonly NAME="${NAME:-...}` lines and the configuration-file line); the other constants (any other `readonly`) and state declarations; each function with the comment directly above it; the traps; the entry point. | Predictable gaps make the file's sections easy to see. | Leave exactly one blank line between top-level groups, and none inside a group. | P4 | F |
| LAY-003 | `then` and `do` share the line with `if`, `while`, `for` (`; then`). | One placement means block openers are always found at the end of the line. | Move `then` or `do` to the end of the opening line, after `;`. | P4 | A |
| LAY-004 | One command per line. `;` is used only before `then` and `do`. | Several commands on a line hide steps, and an error then points to a line holding many things. | Put each command on its own line. | P3 | A |
| LAY-005 | Maximum line length: threshold `max_line_length`. Lines inside here-document bodies are exempt. | Long lines wrap badly in terminals and review tools, and the end of the line gets missed. | Wrap the line with one argument per line (FMT-006). | P3 | A |
| LAY-006 | Maximum function length: threshold `max_function_lines`. | A long function usually does several jobs. A short one can be understood in a single read. | Split the function into smaller ones. | P3, P5 | A |
| LAY-007 | Maximum block nesting depth: threshold `max_nesting_depth`. Depth counts the enclosing `if` (with its `elif` and `else` as one level), `for`, `while`, `until`, `case`, `{ }` and `( )` within the current function. The function body, `$( )`, `(( ))` and `[[ ]]` do not count. | Each level adds a condition the reader must hold in their head. | Return early, or move the inner block into a function. | P3, P5 | A |
| LAY-008 | Maximum `&&`/`\|\|` list length: threshold `max_list_chain`. | Long chains hide which step failed and what ran before it. In a Dockerfile this is what pushes long `RUN` chains into a checked script (UC3). | Replace the chain with an `if`, or move the steps into a function. | P5 | A |
| LAY-009 | Maximum pipeline stages: threshold `max_pipeline_stages`. | Long pipelines are hard to debug, and a failure in the middle is hard to trace. | Capture the result of the first stages in a variable, then continue from there. | P5 | A |
| LAY-010 | Maximum file length: threshold `max_file_lines`. | A very long file is hard to navigate. It is a sign the script should be split. | Split the script, or move shared functions into a library. | P3 | F |
| LAY-011 | Each `case` pattern is on its own line, its body is indented two spaces, and `;;` is on its own line. | One layout means every `case` reads the same, and each option can be found by scanning the left edge. | Put each pattern on its own line, indent the body two spaces, and put `;;` on its own line. | P4 | A |
<!-- rules:end LAY -->

### FMT: indentation and placement

These complete the layout rules. Together with LAY-001, LAY-003, LAY-011 and the WSP rules they define one canonical format. Text inside quoted strings and here-document bodies is data and is never flagged.

<!-- rules:begin FMT -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| FMT-001 | The body of every compound command (`if`, `elif`, `else`, `for`, `while`, `until`, a `case` branch, a function, a `{ }` group, a `( )` subshell) is indented exactly two spaces deeper than the line holding its opener. | Indentation depth then always equals nesting depth, so structure can be read at a glance. A wrong level misleads the reader about what belongs to what. | Indent the body two spaces deeper than the opener. The finding shows the expected line. | P3, P4 | A |
| FMT-002 | Closers line up with their opener: `fi`, `done`, `esac`, `}` and `)` sit at the indent of the line that opened the block. `elif` and `else` line up with their `if`. `;;` lines up with the body of its branch. | The reader can find where a block ends by looking straight down from where it began. | Move the closer to the opener's indent. | P3, P4 | A |
| FMT-003 | A function is written `name() {` on one line. In a multi-line `{ }` group or `( )` subshell, the first command is not on the line of the opener. A function body, or a group of one command written wholly on one line, may sit on the line of its brace; a closer attached to the last command is LAY-004's. | Each form has one placement, so no one has to decide where the brace goes. | Write `name() {` on one line. In a group or multi-line subshell, put the first command on the line after the opener. | P4 | A |
| FMT-004 | A command continued with `\`, or after `\|`, `&&` or `\|\|`, indents every continuation line exactly two spaces from the first line, never more. | Continuations read as part of the first line, and the indent can't drift as the command grows. | Indent continuation lines exactly two spaces. | P3, P4 | A |
| FMT-005 | A comment on its own line has the same indent as the code line that follows it. | A comment indented differently seems to belong to another block. | Indent the comment to match the code under it. | P3 | A |
| FMT-006 | A command written over several lines puts one argument on each continuation line (FMT-004 indent), each line ending in `\` except the last. An option (a word starting with `-`) and the value after it (a word that does not start with `-`) may share a line, so `--output "${file}"` may. A line that is not such a pair and holds two arguments fails. A command wraps when it is too long for `max_line_length` (LAY-005); this rule does not measure length itself. | Wrapping is predictable, and a diff then shows one argument per changed line. | Wrap with one argument per line (an option and its value may share a line), each ending in `\` except the last. | P3, P4 | A |
| FMT-007 | An array literal on one line is `name=(a b c)`: no space after `(` or before `)`, one space between elements. A longer array has `(` at the end of the assignment line, one element per line indented two spaces, and `)` alone aligned with the assignment. | Arrays are written one way, so adding an element never changes the surrounding layout. | Write `name=(a b c)`, or one element per line for long arrays. | P4 | A |
| FMT-008 | One space between a command and its first argument, and between arguments. None before `;`. No space before `)` in a `case` pattern, and one space either side of `\|` in a pattern list (`-h \| --help)`). In a C-style `for` header: one space after `;` and `,`, none before `;`, and one space either side of `=`, `+=`, `+`, `-`, `*`, `/`, `%` and `^`. | Consistent spacing means no gap carries meaning, and arguments are easy to count. | Use one space between arguments and none before `;`. | P4 | A |
<!-- rules:end FMT -->

A script called from a Dockerfile `RUN` is an ordinary file, and this standard checks it as a whole. The Dockerfile standard judges shell written inside a `RUN`, not these rules (Dockerfile decision 002).

### WSP: unnecessary whitespace

Whitespace inside quoted strings and here-document bodies is data and is never flagged.

<!-- rules:begin WSP -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| WSP-001 | No trailing whitespace. Blank lines are empty, with no spaces or tabs. | It is invisible, shows up as noise in diffs, and editors strip it inconsistently. | Delete the trailing spaces. | P4 | A |
| WSP-002 | No blank line directly after an opener (`{`, `then`, `do`, `else`, `(`) or directly before a closer (`}`, `fi`, `done`, `esac`, `)`). No consecutive blank lines. No blank lines at the start or end of the file. | Padding that carries no meaning pushes code off the screen. | Delete the extra blank lines. | P3, P4 | A |
| WSP-003 | No run of two or more spaces between tokens, apart from indentation. No column alignment. No space just inside the grouping parentheses of `[[ ]]` or `(( ))` (`[[ ($a == b) ]]`), nor before a comma or after an operator by padding, in a C-style `for` header. | Alignment breaks the next time a name changes, and turns a one-line edit into a many-line diff. | Reduce to a single space and remove the alignment padding. | P4 | A |
| WSP-004 | An inline comment has exactly one space before `#`, and `#` is followed by exactly one space (except `#!`). | One form keeps comments uniform and easy to scan. | Use one space before `#` and one after it. | P4 | A |
| WSP-005 | One space inside `[[ ]]`, `(( ))`, `$(( ))` and `{ ...; }`. None inside `$( )`, `${ }` or a one-line `( )`. Function definitions are `name() {`. A C-style `for ((init; cond; step))` header has no space just inside `((` and `))`, except that an empty first or last part is written `(( ; ; ))`. | Consistent bracket spacing means no one has to wonder whether a gap is meaningful. | Use one space inside `[[ ]]` and `(( ))`, and none inside `$( )`. | P4 | A |
| WSP-006 | One space either side of `\|`, `\|\|`, `&&`, `>`, `>>`, `<` and `<<<`, and of `<`, `>`, `<=`, `>=`, `<<`, `>>`, `&&`, `\|\|`, `&` and `\|` inside `(( ))`, `$(( ))` and a C-style `for` header. None inside file-descriptor forms (`2>&1`, `>&2`) or before a here-document delimiter (`<<'EOF'`). None around `=` or `+=` in assignments. | Spaces around `=` turn an assignment into a command and an argument. The other forms need one consistent layout. | Put one space either side of the operator, and none around `=` in assignments. | P4 | A |
| WSP-007 | A line-continuation backslash has one space before it and nothing after it. | A space after `\` quietly turns the continuation into an escaped space and breaks the command. | Put one space before the `\` and nothing after it. | P1 | A |
<!-- rules:end WSP -->

### UNU: unused code

<!-- rules:begin UNU -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| UNU-001 | Every variable that is assigned or declared is also read somewhere in the file, matched by name. This covers `local`, `readonly`, `declare`, plain assignments, and `for`, `read` and `mapfile` targets. Reads in arithmetic, subscripts, here-document bodies and `[[ -v name ]]` count. A value deliberately discarded is named `_`. `IFS`, and variables passed to children with `export`, are exempt. | A variable nobody reads is either leftover from an earlier version or a sign of a typo in the name that is read. Both mislead the next reader. | Delete the variable, or use it. If a value is deliberately ignored, name it `_`. | P3, P5 | A |
| UNU-002 | Every function is called at least once, or is named by a `trap`. A call from the function itself does not count. Libraries are exempt, because their functions are the interface. | Dead functions cost reading time and go stale without anyone noticing. | Delete the function, or call it. | P3, P5 | F |
| UNU-003 | No command directly after an unconditional `return`, `exit`, `break` or `continue` (one not joined by `&&` or `\|\|`) in the same block. | Code that can never run is misleading and usually the result of an edit gone wrong. | Delete the code after the `return`, `exit`, `break` or `continue`. | P3 | A |
<!-- rules:end UNU -->

### STX: whole-script structure (executables)

<!-- rules:begin STX-EXEC -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| STX-001 | Top-level order is: header (kind, purpose, usage, requires, exit codes), strict mode, version guard, `shopt`, locale pin (when LOC-001 applies), environment block (starting with the configuration file line, if any), other constants, library imports (LIB-001), state declarations (`RUN_LOG`, `CLEANUP_PATHS`), functions, the two traps, entry point. Elements that don't apply are left out: a script with no locale-sensitive command has no locale pin, and one with no environment values has no environment block. | Readers know where to look in every script. Protection is in force before anything runs, and everything is defined before it is used. | Reorder the top level to match the required order. | P4 | F |
| STX-002 | The only top-level commands are `set -Eeuo pipefail`, the version guard, `shopt` (`-s inherit_errexit`, and `nullglob` where FLO-010 needs it; OPT-002 judges the form), `export LC_COLLATE=C`, the configuration file line (CFG-008), `readonly` constants, library imports (LIB-001), the two state declarations (`declare RUN_LOG=''` and `declare -a CLEANUP_PATHS=()`), function definitions, the two traps, and the entry point. | Commands scattered between functions run in an order that is hard to see. With only declarations at the top, nothing happens until the entry point is called. | Move the command into a function and call it from `main`. | P5 | F |
| STX-003 | A `main` function is defined, and the file's last command is exactly `main "$@"`. Nothing follows it but comments. | One entry point, last, means the whole file is loaded before anything runs, and the flow of the script is easy to find. | Define `main` and make `main "$@"` the last line. | P1, P3 | F |
| STX-004 | Small scripts define `log`, `die`, `usage` and `main`. Medium scripts also define `on_error`, `start_run_log`, `end_run_log`, `cleanup`, `on_signal` and `trap_signals`. Large scripts also define `require_commands`. Each missing function is reported once, at line 1. | Every script of a tier reports, fails, traces and cleans up the same way, so what one does is what all do. | Add the missing function from the reference text. | P4, P8 | F |
| STX-005 | Functions are defined before every function that calls them. `main` is last. | The reader meets each helper before the code that uses it, so the file reads from the bottom up without jumping. | Move the helper above the function that calls it. | P3 | F |
<!-- rules:end STX-EXEC -->

### STX: libraries

<!-- rules:begin STX-LIB -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| STX-101 | A library's top level contains only function definitions and `readonly` constants. | Sourcing runs the file. If it only declares things, sourcing has no side effects. | Move the command into a function. | P1, P6 | F |
| STX-102 | A library never calls `set`, `exit`, or `trap` at the top level. | Those commands act on the shell that sourced the file. A `set -e` would change the caller's behaviour, and an `exit` would end the caller's script. | Remove the `set`, `exit` or `trap`. The calling script decides. | P1 | F |
| STX-103 | Library functions carry a namespace prefix (`lib_name::func`), the prefix being the file name without `.sh` (hyphens may be written as underscores). | A library's functions share a namespace with the caller's. A prefix avoids silent name clashes. | Rename the functions as `lib_name::func`. | P4 | F |
<!-- rules:end STX-LIB -->

### DOC: documentation

<!-- rules:begin DOC -->
| ID | Rule | Why | How to fix | Principle | Profile |
| --- | --- | --- | --- | --- | --- |
| DOC-001 | Every function is immediately preceded by at least one comment line, on a line of its own directly above it. The checker confirms a comment is present. Whether it says something useful is for the reviewer. | A name says what a function is called. A comment says what it is for, so the next reader doesn't have to read the body to find out. | Add a one-line comment directly above the function saying what it does. | P3 | F |
<!-- rules:end DOC -->

## 4. Tunable thresholds (the only configuration)

Proposed defaults. These are the full list of knobs. Nothing else is configurable (F, AC8).

| Parameter | Proposed default |
| --- | --- |
| `max_line_length` | 100 |
| `max_function_lines` | 40 |
| `max_nesting_depth` | 3 |
| `max_list_chain` | 3 |
| `max_pipeline_stages` | 4 |
| `max_file_lines` | 400 |
| `max_elif_branches` | 2 |
| `max_heredoc_lines` | 20 |
| `max_function_params` | 4 |
| `max_small_lines` | 20 |
| `max_medium_lines` | 99 |

## Appendix A. Portability table

The supported macOS is 27 or later (the version tested). On that baseline `sha256sum`, `md5sum` and `realpath` are allowed. All three are native on macOS 27.0.1 and in BusyBox on Alpine, and they gave identical output on both. Git Bash has them through MSYS2, which is reasoning, not a test. They are not in the table below.

Banned under PLT-001. The full list is pinned in the checker and grows by release, with a changelog entry each time. **Checked on 12 November 2026** by running each command: on macOS 27.0.1 using only the system's own tools (`/usr/bin`, `/bin`), on Debian 13 (Bash 5.2.37, GNU coreutils, sed, grep and findutils, glibc 2.41) and on Alpine (BusyBox 1.37). Git Bash (MSYS2) has not been run. "fails" means the command exited with an error or was not found. The results are below the table.

| Avoid | Problem | Use instead |
| --- | --- | --- |
| `sed -i` | GNU takes an optional suffix, BSD requires one (the GNU form `sed -i 's/a/b/' file` confirmed failing on macOS 27.0.1) | Write to a temporary file, then `mv` |
| `date -d`, `date -v` | Different flags on GNU and BSD (`date -d` confirmed failing on macOS 27.0.1) | `find -mtime`; `date -u +FORMAT` is fine for formatting |
| `grep -P` | Not in BSD or BusyBox grep (confirmed failing on macOS 27.0.1) | `grep -E`, or `[[ =~ ]]` |
| `find -printf`, `-regextype` | GNU only (both confirmed failing on macOS 27.0.1) | `find -exec` |
| `stat` | Flags differ completely (`stat -c` confirmed failing on macOS 27.0.1) | Avoid; `[[ -s file ]]`, `find -size` |
| `xargs` | See PIP-004 | `find -exec ... {} +` |
| `timeout`, `tac`, `shuf`, `nproc`, `numfmt` | Absent from macOS (`timeout`, `tac`, `shuf` and `nproc` confirmed absent on macOS 27.0.1; `numfmt` not checked) | Decide per tool, or wrap in one function |
| `base64 -w`, `base64 -D` | Flags differ | Plain `base64`, decoding with `-d` only where baseline tools support it |
| `mktemp` with no template | Behaviour differs | SEC-001 |

**Results of the check (12 November 2026).** Each line is one command run on each platform.

| Command | macOS 27.0.1 | Debian 13 (GNU) | Alpine (BusyBox) |
| --- | --- | --- | --- |
| `sed -i 's/a/b/' f` | fails | works | works |
| `sed -i '' ...` | works | fails | fails |
| `sed -i.bak ...` | works | works | works |
| `readlink -f f` | works | works | works |
| `readlink -f missing` | fails | fails | fails |
| `realpath f` | works | works | works |
| `date -d yesterday` | fails | works | fails |
| `date -v+1d` | works | fails | fails |
| `grep -P b f` | fails | works | fails |
| `find . -printf x` | fails | works | fails |
| `find . -regextype` | fails | works | fails |
| `stat -c %s f` | fails | works | works |
| `stat -f %z f` | works | fails | fails |
| `sort -V f` | works | works | works |
| `timeout 1 true` | fails | works | works |
| `tac f` | fails | works | works |
| `shuf f` | fails | works | works |
| `nproc` | fails | works | works |
| `numfmt --to=si 1000` | fails | works | fails |
| `base64 -w 0 f` | fails | works | works |
| `base64 -D` | works | fails | fails |
| `base64 -d` | works | works | works |
| `mktemp (no template)` | works | works | works |
| `mktemp -d (no template)` | works | works | works |
| `mktemp /tmp/x.XXXXXX` | works | works | works |
| `xargs -r true` | works | works | works |
| `sha256sum f` | works | works | works |
| `md5sum f` | works | works | works |

What the results show:

- Confirmed as differing: `sed -i` (BSD needs a suffix argument, GNU and BusyBox do not accept `-i ''`), `date -d` and `date -v`, `grep -P`, `find -printf` and `-regextype`, `stat` (the flags are different on BSD), and `base64 -w` and `base64 -D`.
- Also confirmed as differing: `timeout`, `tac`, `shuf`, `nproc` and `numfmt`. They are absent from macOS, and `numfmt` is also absent from Alpine.
- Removed from the table on 12 November 2026, on the standard owner's decision: `sort -V` and `readlink -f` work on all three platforms tested, so PLT-001 no longer reports them. (`readlink -f` was thought to be missing before macOS 12.3; the supported baseline is macOS 27 or later.)
- `mktemp` with no template and `xargs -r` work on all three. `mktemp` is SEC-001's, `xargs` is PIP-004's.

## 5. Decisions

### Decided (Jon Belinfante, 6 November 2026)

- **Baseline Bash 5.0**, enforced by VER-001 and VER-002 (decision 020).
- **Portable subset**, not a GNU userland target (PLT-001). The supported macOS is 27 or later, the version tested. `sha256sum`, `md5sum` and `realpath` are therefore allowed.
- **`xargs` is banned** (PIP-004). PIP-003 is withdrawn.
- **All 21 earlier candidate rules are approved.** Some risk failing legitimate code, so the comfort corpus must prove them: ERR-006, CFG-003, CFG-004, CFG-006, FLO-010, PLT-004, PLT-005 and SEC-005.
- **This standard runs alongside ShellCheck.** The two verdicts are independent. HDR-005 means neither tool's suppression comments may be used. ShellCheck is run with `-e SC1090` because of CFG-008.
- **No process substitution** (PIP-006). File names containing newlines are not supported by the capture-then-`mapfile` pattern.
- **Configuration: environment variables first, a sourced file second** (CFG-008).
- **Two mutable top-level variables**: `RUN_LOG` (OBS-002) and `CLEANUP_PATHS` (ERR-007).
- **Why and How to fix wording** is agreed for every rule. Wording changed since then is flagged in the status line.
- **Boilerplate in proportion to size and need**: small (up to 20 lines of own code), medium (up to 99) and large (100 or more). Size is the script's own code, outside the template. The small tier keeps a single appended log file. The checker infers the tier from the script's content (TIR-001, TIR-002). Nothing is declared.

### Decided (Jon Belinfante, 12 November 2026)

- **Function names must say something** (NAM-006, NAM-007), judged by pinned word lists, not by language processing. A name need not start with a verb.
- **A read-verb name must not delete, stop a process or run unseen code** (FUN-004). Only the unambiguous effects are covered. `kill -0` and `kill -l` only test and list, so they are allowed. `tmp` and `temp` are not vague words.
- **The standard became version 3**, with 163 rules (decision 018).

### Decided (Jon Belinfante, 13 and 14 November 2026)

- **Version 4:** The baseline is Bash 5.0, and every log line carries a UTC time to the millisecond. No rule is added (decision 020).
- **Version 5:** An executable may import a library by one fixed `source` line. A library is named `name.sh`. The version has 165 rules (decision 021).
- **Version 7:** The run log of a medium or large script is traceable, and it always ends neatly, also when a signal ends the run (decision 024). The version has 169 rules. See section 7.
- **Version 6:** The standard's own functions are held once in the reserved library `runtime.sh`. Medium and large scripts import it only as `source "${SCRIPT_DIR}runtime.sh"`, and small scripts keep their own copies. A library may call another library if it lists that library in `# Depends:`. In a large script, `require_commands` comes after the argument loop, so `--help` works when a tool is missing. Clean-up also removes temporary directories (`rm -rf`), and BAN-013 reports `-c` only as an option of the shell. The version has 168 rules (decision 023). LIB-003 to LIB-005 are new. These rules changed: OBS-001, REQ-002, REQ-004, ERR-004, ERR-005, HDR-004, BAN-013, TIR-002, STX-004, OBS-002, ERR-007, ARR-003, UNU-001, CFG-005, STX-101, STX-103 and FLO-006.

### Decided (Jon Belinfante, 20 November 2026)

- **Version 8:** Secrets are handled as files, not as visible text. A name ending in `_file`, `_path` or `_dir` is a location, not a secret. A secret is redirected to a file only after a `umask` that restricts it (SEC-008, new). The version has 170 rules (decision 025).

### Decided (Jon Belinfante, 10 December 2026)

- **Version 9:** Interactive scripts have a rule set. A script that waits for a person declares `# Interactive: yes` and asks and colours only through the second reserved library `interactive.sh` (new family INT, LIB-006, LIB-007). ERR-004 and SEC-001 gain clauses about where and how `CLEANUP_PATHS` is changed and about `mktemp -u` (decision 029). The version has 177 rules (decision 030). These rules changed: HDR-004, TIR-002, LIB-004, ERR-004 and SEC-001.

### Closed (Jon Belinfante, 7 December 2026)

- **The kind declaration `# script-kind: executable` and the principles P1 to P8 stand.** The standard is no longer a draft. The checks listed under the known gaps remain.

## 6. Known gaps

- FUN-004 and NAM-006/007 judge only what the shell shows and the words they are given. An external program is opaque: a function named `check_round_trip` that inserts a row through `psql`, or one that runs `docker rm`, is not reported. Writing a file (`>`, `mv`, `cp`, `touch`, `mkdir`) is not an effect yet, because it is ambiguous for a verb such as `scan` that writes its own temporary file. Whether a well-formed name is the right name is a judgement the checker does not make.

- The Profile column marks which rules could apply to shell embedded in another format. No checker uses it today. The Dockerfile checker judges simple shell with its own rules, and it sends anything more to a script that this standard checks (Dockerfile decision 002).
- The post-5.0 table (VER-001) was checked against the Bash NEWS file for 5.0 to 5.3 on 12 and 13 November 2026. The builtin list (REQ-002) matches `compgen -b` exactly in Bash 4.4 (earlier check) and in Bash 5.3.20 (13 November), so it also matches in 5.0. The wrapper list (`sudo`, `doas`, `env`, `command`, `exec`, `builtin`, `nohup`, `nice`, `time`) is a short, deliberate list, not a checked one. A command run behind any other wrapper (for example `setsid`, `stdbuf`, `ionice` or `flock`) is not seen by the rules that look through wrappers.
- FLO-008 accepts a `break` inside a subshell (`while true; do (break); done`) as a way out of the loop, but a `break` in a subshell does not leave the loop. Rare in real scripts; not fixed.
- Output from native Windows programs under Git Bash can carry a trailing carriage return when captured with `$(...)`. No rule yet.
- Signals: SIGINT, SIGTERM and SIGHUP end a medium or large script's log neatly (OBS-008, tested with real signals). SIGKILL cannot be handled, and a trap waits for a foreground command (see the OBS section). A small script has no signal trap.
- An error while sourcing the configuration file (for example a missing file) happens before logging exists. It prints Bash's own message and exits 1, not 2. The same holds for a missing `runtime.sh`: the script stops at the import line with status 1 and no log.
- The content of a configuration file is not checked by this checker. Treating config files as a third file kind is possible later.
- Linux with GNU tools (glibc) was run on 12 November 2026 (Debian 13, Bash 5.2.37: the 27 portability checks pass). Git Bash is covered by reasoning, not execution; it cannot be run from the macOS and Linux machines used so far. The portability harness (`tests/portability/`) is ready to run on it.
- Paths from the environment may be Windows-style under Git Bash (`C:\\...`). Callers should supply paths in Portable Operating System Interface (POSIX) style. No rule can enforce that.
- Whether these rules hold up on everyday scripts is only as well known as the comfort corpus is large. It has five entries in `testdata/comfort/` (one small, three medium, one large), and the checker passes all five.

## 7. Version history

Version 9 (10 December 2026) was an amendment approved by Jon Belinfante ([decision 030](decisions/030-interactive-scripts.md), with [decision 029](decisions/029-cleanup-paths-in-the-main-shell.md); the constitution and the PRD did not change): interactive scripts have a rule set. A script that waits for a person declares `# Interactive: yes` and asks and colours only through the second reserved library `interactive.sh` (new family INT, with LIB-006 and LIB-007). HDR-004, TIR-002 and LIB-004 changed. ERR-004 and SEC-001 gained clauses about how `CLEANUP_PATHS` is changed and about `mktemp -u`. The version has 177 rules and 1,355 clauses.

Version 8 (20 November 2026) was an amendment approved by Jon Belinfante ([decision 025](decisions/025-secrets-as-files.md); the constitution and the PRD did not change): secrets are handled as files, not as visible text. In CFG-001, OBS-007 and SEC-005, a name ending in `_file`, `_path` or `_dir` (any case) is a location, not a secret. SEC-008 is new: a command that redirects standard output to a file does not expand a secret-like variable unless an earlier `umask` leaves the group and other bits at 7. The version had 170 rules and 1,304 clauses.

Version 7 (15 November 2026) was an amendment on Jon Belinfante's instruction ([decision 024](decisions/024-run-log.md); the constitution and the PRD did not change): the run log of a medium or large script is a traceable `.log` file that always ends neatly. `start_run_log "$@"` creates `SCRIPT-UTCSTAMP-PID.log` and records who and what ran, by option names only (OBS-001); `end_run_log`, called by `cleanup`, removes the temporary paths, writes the last line and says where the log is (OBS-005, CLI-006); `trap_signals` and `on_signal` end the log with the true status when a signal ends the run (OBS-008). SEC-001 lets a `mktemp` template contain `$$`. STX-004 and LIB-004 name the new functions. 169 rules, 1,293 clauses. Breaking for medium and large scripts: the README ("Upgrading from 0.5.0") says how to move them with `tools/use_runtime.py --refresh`.

Version 6 (14 November 2026) was an amendment on Jon Belinfante's instruction. It was a change request, reviewed against the constitution and the PRD, neither of which changed. The standard's own functions were held once in a reserved library `runtime.sh` ([decision 023](decisions/023-runtime-library.md)). The version had 168 rules and 1,278 clauses.

Version 5, amended 14 November 2026, on Jon Belinfante's instruction: an executable may import shared code from a library by one fixed `source` line, so common functions are kept once and not copied into every script ([decision 021](decisions/021-library-imports.md)). LIB-001 and LIB-002 are new. CFG-008, STX-001, STX-002, REQ-002, NAM-005, STX-103 and BAN-005 each changed. A library is named `name.sh` like any script. The version has 165 rules and 1,236 clauses. Version 4 (13 November 2026) was an earlier amendment, on the same instruction: the baseline is Bash 5.0, and every log line carries a UTC time to the millisecond ([decision 020](decisions/020-bash-5-baseline-and-millisecond-log-time.md)). The rules affected were VER-001, the canonical version guard and `log`, and CFG-005. The version had 163 rules and 1,205 clauses. Version 3 (12 November 2026) was an earlier amendment, on the same instruction: function names must say something, and a name that promises only to read must not delete ([decision 018](decisions/018-function-names-and-their-promises.md)). The rules affected were NAM-006, NAM-007 and FUN-004. The version had 163 rules in all. Version 2 (11 November 2026) made every rule text state what the checker does ([decision 011](decisions/011-standard-version-2.md)). Version 1 was approved on 6 November 2026 and verified against the constitution (version 1) that day. Approval taken from Jon Belinfante's instruction on 6 November 2026 to start the technical solution design. The Why and How to fix wording of every rule was agreed on 6 November 2026. `xargs` is banned (PIP-004). The 21 earlier candidate rules were approved on the same day.
