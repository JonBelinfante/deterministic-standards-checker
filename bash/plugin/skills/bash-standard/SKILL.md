---
name: bash-standard
description: Write or change a Bash script so it conforms to the house Bash standard (163 rules checked by a deterministic checker). Use whenever you create, edit or review a .sh file or a Bash script, before writing any code.
---

# Writing Bash to the house standard

The standard is checked by a deterministic tool, so a script either conforms or it does not. There are no warnings and no waivers: a comment cannot switch a rule off. Write to the standard first; use the `bash-check` skill afterwards to confirm.

## Start from a reference script

Do not write from memory. Copy the closest one in `references/examples/` and change it:

| Script size (lines of your own code) | Tier | Start from |
|---|---|---|
| up to 20 | small | `hello.sh` |
| up to 99 | medium | `count-lines.sh`, `disk-check.sh` or `rotate-logs.sh` |
| 100 or more | large | `whole-script-proof.sh` |

These scripts pass every rule. The tier is worked out from the script's content; you do not declare it. Keep the template parts the tier carries and leave the rest out.

## The shape of an executable

In this order (STX-001): `#!/usr/bin/env bash`; a header (`# script-kind:`, `# Purpose:`, `# Usage:`, `# Requires:` sorted alphabetically, `# Exit codes:`); `set -Eeuo pipefail`; the version guard; `shopt -s inherit_errexit`; `export LC_COLLATE=C` **only if the script runs `awk`, `comm`, `grep`, `join`, `sed`, `sort` or `uniq`** (LOC-001; leave it out otherwise); the environment block; other constants; the state declarations; documented functions, each defined before use; the two traps; `main "$@"` as the last line. The log, die, usage and trap blocks must match the canonical text in the examples exactly, so copy them. Nothing else may sit at the top level (STX-002).

A script that uses `mktemp`, a `trap`, or an option that takes a value is at least medium (TIR-002), so it carries the medium template.

## Rules of thumb

Each is a rule the checker enforces; the ID says where to read more in `references/standard.md`.

- Layout: two-space indentation, one command per line, lines of at most 100 characters (LAY-005), a pipeline of more than two stages with one stage per line and `|` last (PIP-001).
- Functions: at most 40 lines (LAY-006), at most 4 parameters (FUN-002), each preceded by a comment. Positional parameters are read only as `local name="${1:?message}"` (FUN-001).
- Names are lower snake case, made of whole words of three or more letters (`compress_old`, not `x1`, `do_it` or `_ts`), with no vague words (`stuff`, `helper`, `util`, `foo`) (NAM-006, NAM-007).
- A function whose name starts with `check`, `count`, `find`, `get`, `has`, `is`, `list`, `print`, `read`, `report`, `show`, `validate` or `verify` only reads: no `rm`, `kill`, `eval`, `source`, and nothing it calls may do those. A command word that is a variable (`"${cmd}"`) counts as unseen code (FUN-004).
- Quote and brace every expansion: `"${name}"`, `"$@"`, never `$*` (QUO-001 to QUO-003).
- Declare and assign separately when the value is a command: `local x` then `x="$(cmd)"` (ERR-003).
- Banned: `eval`, backticks, `[ ]` and `test`, the `function` keyword, `expr` and `let`, `which` (use `command -v`), `echo` with options or variables (use `printf`), `xargs` (use `find ... -exec cmd {} +` or a `while IFS= read -r` loop), `A && B || C`, `|| true` and `|| :`, `set +e`, testing `$?`, `sudo` (BAN-*, PIP-002, PIP-004, ERR-002, ERR-006, FLO-006, SEC-004).
- Control flow: at most 2 `elif`, every `case` has a `*)` branch, and a chain that tests one variable against literals is a `case` (FLO-001, FLO-002, FLO-004). Nesting at most 3 deep (LAY-007).
- Arrays: `local -a`; fill with `mapfile -t name <<< "${output}"` from a captured variable; expand as `"${items[@]}"` (ARR-001).
- Configuration is imported in one block as `readonly NAME="${NAME:-default}"`. The default is a literal or another environment value (`${TMPDIR:-/tmp}`), not a built-up path such as `${HOME}/x`; build such a path in a constant afterwards (CFG-002). A required value has an empty default and is checked in `check_environment`.
- Temporary files come from `mktemp` with a template ending in `XXXXXX`, and each is added to `CLEANUP_PATHS` on the next statement (SEC-001, ERR-004). No literal `/tmp/...` paths.
- Portable to Linux, macOS, Git Bash and containers on Bash 4.4: nothing from the portability table (`sed -i`, `date -d`, `grep -P`, `stat`, `timeout` and so on; PLT-001), no absolute command paths, and platform detection only inside `detect_platform` (PLT-002).
- Interactive scripts (prompts, colour) are outside the standard.

## When you need more

`references/standard.md` is the full standard: every rule with its text, reason and fix, grouped by family. Read the family you are unsure of (for example "### QUO" or "### FUN") instead of the whole file. The tool itself can also explain one rule: `python3 "${CLAUDE_PLUGIN_ROOT}/bin/bashcheck.pyz" explain BSH-QUO-001`.

## When a script is not yours to change

If asked to leave an existing script as it is, say it will not conform and do not add comments to hide findings. A library meant to be sourced uses `# script-kind: library`, has no strict mode and no `main`, and runs nothing on load.
