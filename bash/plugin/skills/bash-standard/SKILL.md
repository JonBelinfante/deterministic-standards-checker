---
name: bash-standard
description: Write or change a Bash script so it conforms to the house Bash standard (177 rules checked by a deterministic checker). Use whenever you create, edit or review a .sh file or a Bash script, before writing any code.
---

# Writing Bash to the house standard

The standard is checked by a deterministic tool, so a script either conforms or it does not. There are no warnings and no waivers: a comment cannot switch a rule off. Write to the standard first; use the `bash-check` skill afterwards to confirm.

## Start from a reference script

Do not write from memory. Copy the closest one in `references/examples/` and change it:

| Script size (lines of your own code) | Tier | Start from |
| --- | --- | --- |
| up to 20 | small | `hello.sh` |
| up to 99 | medium | `count-lines.sh`, `disk-check.sh` or `rotate-logs.sh` |
| 100 or more | large | `whole-script-proof.sh` |
| waits for a person (a prompt or colour) | at least medium | `clear-cache.sh` with its library `interactive.sh` |

These scripts pass every rule. The tier is worked out from the script's content; you do not declare it. Keep the template parts the tier carries and leave the rest out.

**The standard's own functions live in `runtime.sh`.** A medium or large script does not carry `log`, `die`, `on_error`, `require_commands`, `require_integer`, `start_run_log`, `end_run_log`, `cleanup`, `on_signal` or `trap_signals`, nor the state they use (`RUN_LOG`, `CLEANUP_PATHS`, `INTEGER_PATTERN`, `RUN_LOG_DIR`): it imports them from `runtime.sh`, which sits in the same folder as the script. Copy `runtime.sh` from the examples, unchanged: the checker compares it with the standard word for word (LIB-004), so check it in the same run as your scripts. A small script (`hello.sh`) keeps its own `log` and `die` and does not import it. A script that does not import `runtime.sh` may still carry the blocks itself, copied exactly.

**A script that waits for a person** (a prompt, a menu, colour) says so with `# Interactive: yes` straight after `# script-kind:`, imports `interactive.sh` straight after `runtime.sh`, and asks and colours only through `ask`, `confirm` and `paint`. Give it a `--yes` option and call `confirm "${assume_yes}" 'Question?'`. Copy `interactive.sh` unchanged (LIB-006). A script that does not declare it must not prompt (INT-005).

## The shape of an executable

In this order (STX-001): `#!/usr/bin/env bash`; a header (`# script-kind:`, `# Purpose:`, `# Usage:`, `# Requires:` sorted alphabetically, `# Exit codes:`); `set -Eeuo pipefail`; the version guard; `shopt -s inherit_errexit`; `export LC_COLLATE=C` **only if the script runs `awk`, `comm`, `grep`, `join`, `sed`, `sort` or `uniq`** (LOC-001; leave it out otherwise); the environment block; other constants (`SCRIPT_NAME`, then `SCRIPT_DIR`); the library imports, with `source "${SCRIPT_DIR}runtime.sh"` first (LIB-005); documented functions, each defined before use; the two traps and then the call `trap_signals` on its own line (OBS-008: a signal then ends the log with the true status); `main "$@"` as the last line. The usage and trap blocks (and, in a script that carries its own, the log, die and other blocks) must match the canonical text in the examples exactly, so copy them. In `main` the order is: `start_run_log "$@"` first (OBS-001; it creates the `.log` file and records the option names, never the values), the argument loop, the check of the positional arguments, `check_environment`, then (large scripts) `require_commands` with the `# Requires:` list (REQ-004), then the work. `--help` and a usage error therefore work even when one of the script's tools is missing. Nothing else may sit at the top level (STX-002).

A script that uses `mktemp`, a `trap`, or an option that takes a value is at least medium (TIR-002), so it carries the medium template.

## Rules of thumb

Each is a rule the checker enforces; the ID says where to read more in `references/standard.md`.

- **Headers (HDR-005):** The header must appear exactly as shown: `# script-kind:`, `# Purpose:`, `# Usage:`, `# Requires:` (one command per line, alphabetical), `# Exit codes:`. Keep them in this order; each one matters.
- **Temporary files and directories:** Use `mktemp` (or `mktemp -d` for directories) with a template ending in `XXXXXX`; add the result to `CLEANUP_PATHS` on the immediately next statement, and nothing else (ERR-004). Example: `local tmp; tmp="$(mktemp)"; CLEANUP_PATHS+=("${tmp}")`. `cleanup` removes them all with `rm -rf`. No literal `/tmp/...` paths (SEC-001).
- **Command line:** `main` answers `-h | --help` by calling `usage` and nothing else (CLI-001). A small script's `main` is the fixed three-branch `case` of TIR-004; a larger one uses the `while`/`case` parser of CLI-002 and CLI-003, with `--`, `-*` and `*` branches that call `die 2`. Exit 0 on success, 1 on failure, 2 for wrong usage or configuration (CLI-005); `exit` appears only inside `die` (CLI-007). Results go to standard output; diagnostics go through `log` and `die` to standard error (CLI-006).
- **Quoting:** Quote and brace every expansion: `"${name}"`, `"$@"`, never `$*` (QUO-001 to QUO-003). When using array subscripts, use `"${array[index]}"` with braces; never bare `$array[index]` (QUO-004).
- **Requirements checking:** If the script calls a command, list it in `# Requires:`. A large script calls `require_commands` after the argument loop with each required command as one argument (REQ-002, REQ-004). The check must succeed before any work begins.
- **Unused variables and functions:** Do not declare variables or define functions that are never used (UNU-001, UNU-002). Test your script with all branches exercised.
- **Layout:** Two-space indentation, one command per line, lines of at most 100 characters (LAY-005). A pipeline of more than two stages: one stage per line with `|` at the end of continuation lines (PIP-001). Blank lines separate logical blocks; no blank lines within a function body except to separate stages.
- **Functions:** At most 40 lines (LAY-006), at most 4 parameters (FUN-002), each preceded by a comment. Positional parameters read only as `local name="${1:?message}"` (FUN-001). Declare `local` on the same line as its assignment when possible.
- **Names:** Lower snake case, made of whole words of three or more letters (`compress_old`, not `x1`, `do_it` or `_ts`), with no vague words (`stuff`, `helper`, `util`, `foo`) (NAM-006, NAM-007).
- **Read-only functions:** A function whose name starts with `check`, `count`, `find`, `get`, `has`, `is`, `list`, `print`, `read`, `report`, `show`, `validate` or `verify` only reads: no `rm`, `kill`, `eval`, `source`, and nothing it calls may do those. A command word that is a variable (`"${cmd}"`) counts as unseen code (FUN-004).
- **Declare before assign on commands:** Declare and assign separately when the value is a command: `local x` then `x="$(cmd)"` (ERR-003, ERR-005).
- **Banned constructs:** `eval`, backticks, `[ ]` and `test`, the `function` keyword, `expr` and `let`, `which` (use `command -v`), `echo` with options or variables (use `printf`), `xargs` (use `find ... -exec cmd {} +` or a `while IFS= read -r` loop), `A && B || C`, `|| true` and `|| :`, `set +e`, testing `$?`, `sudo` (BAN-*, PIP-002, PIP-004, ERR-002, ERR-006, FLO-006, SEC-004).
- **Control flow:** At most 2 `elif`, every `case` has a `*)` branch, and a chain that tests one variable against literals is a `case` not a chain of `if` (FLO-001, FLO-002, FLO-004). Nesting at most 3 deep (LAY-007).
- **Arrays:** `local -a`; fill with `mapfile -t name <<< "${output}"` from a captured variable; expand as `"${items[@]}"` (ARR-001). Use `"${#array[@]}"` for length.
- **Configuration:** Import in one block as `readonly NAME="${NAME:-default}"`. The default is a literal or another environment value (`${TMPDIR:-/tmp}`), not a built-up path such as `${HOME}/x`; build such a path in a constant afterwards (CFG-002, CFG-005). A required value has an empty default and is checked in `check_environment`.
- **Logging and observation:** Use `log INFO`, `log WARN` or `log ERROR` to record what the script does (OBS-003, OBS-006). INFO goes to the log file; WARN and ERROR also to standard error. Do not `echo` for status messages. In a medium or large script, `start_run_log "$@"` is first in `main`, creating a `.log` file; an error should end the log with `end_run_log` called by `cleanup` (OBS-001, OBS-005). `trap 'on_error ...' ERR` and `trap cleanup EXIT` then `trap_signals` capture all exits neatly (OBS-008).
- **Secrets:** Keep a secret in a file and read it from there (`password="$(< "${DB_PASSWORD_FILE}")"`); a name ending `_file`, `_path` or `_dir` is a location and may be logged and passed. Never pass a secret-like variable as a command argument (SEC-005) or log it (OBS-007). Run `umask 077` before writing a secret to a file (SEC-008).
- **Portable to Bash 5.0:** Nothing from the portability table (`sed -i`, `date -d`, `grep -P`, `stat`, `timeout` and so on; PLT-001), no absolute command paths, and platform detection only inside `detect_platform` (PLT-002). Git Bash and Alpine are supported.
- **Share code as libraries:** A function used by more than one script goes in a library: an ordinary `name.sh` file with `# script-kind: library` in its header, no shebang, no `set`, `main`, `exit` or `trap`, only functions named `name::function` and `readonly` constants (HDR-002, STX-101 to STX-103). A script imports it with one top-level line after its other constants, with a blank line before the imports, in one of three forms (LIB-001): `source './common/name.sh'` (relative to the directory the script is started from; starts `./` or `../`; single quotes), `source "${SCRIPT_DIR}../common/name.sh"` (relative to the script; declare `readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"` straight after `SCRIPT_NAME`, LIB-002; no `/` after `SCRIPT_DIR`), or `source "${LIB_DIR}/name.sh"` (relative to a directory the environment names; import it as `readonly LIB_DIR="${LIB_DIR:-default}"`; the name ends `_DIR`). Prefer the `SCRIPT_DIR` form: the first form only works when the script is started from the right folder. Call its functions as `name::function`. No other `source` is allowed except the configuration file line (CFG-008). A library that calls another library's function lists its stem in a `# Depends:` header line after `# Requires:`, alphabetical, and the call needs no `# Requires:` entry (LIB-003). A library assumes `log`, `die` and `SCRIPT_NAME` exist (the importing script supplies them); the checker cannot verify that. ShellCheck cannot follow `source "${SCRIPT_DIR}..."`: put `# shellcheck source=./name.sh` above the import, with `source-path=SCRIPTDIR` in the project's ShellCheck configuration. `SCRIPT_DIR` has one form only: command substitution is not allowed in top-level constants, so `dirname` and `cd ... && pwd` are rejected.
- **Interactive scripts** (prompts, colour) are outside the standard.

## When you need more

`references/standard.md` is the full standard: every rule with its text, reason and fix, grouped by family. Read the family you are unsure of (for example "### QUO" or "### FUN") instead of the whole file. The tool itself can also explain one rule: `python3 "${CLAUDE_PLUGIN_ROOT}/bin/bashcheck.pyz" explain BSH-QUO-001`.

## When a script is not yours to change

If asked to leave an existing script as it is, say it will not conform and do not add comments to hide findings. A library meant to be sourced uses `# script-kind: library`, has no strict mode and no `main`, and runs nothing on load.
