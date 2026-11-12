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

In this order: `#!/usr/bin/env bash`; a header (`# script-kind:`, `# Purpose:`, `# Usage:`, `# Requires:` sorted alphabetically, `# Exit codes:`); `set -Eeuo pipefail`; the version guard; `shopt -s inherit_errexit`; `export LC_COLLATE=C`; environment block; constants; documented functions, each defined before use; the traps; `main "$@"` as the last line. The log, die, usage and trap blocks must match the canonical text in the examples exactly, so copy them.

## Rules of thumb

- Two-space indentation. One command per line. Lines of at most 100 characters. One blank line between blocks.
- Functions: at most 40 lines, at most 4 parameters, each named from `local x="${1:?...}"`, each preceded by a comment.
- Function names are lower snake case, made of whole words (`compress_old`, not `x1`, `do_it` or `_ts`). No vague words (`stuff`, `helper`, `util`, `foo`).
- A function whose name starts with `check`, `count`, `find`, `get`, `has`, `is`, `list`, `print`, `read`, `report`, `show`, `validate` or `verify` only reads: no `rm`, `kill`, `eval`, `source`, and nothing it calls may do those.
- Quote and brace every expansion: `"${name}"`, `"$@"`. Use `[[ ]]`, never `[ ]`. No `eval`, backticks, `$?`, `|| true` or `xargs` (use `find -exec ... {} +`).
- Nesting at most 3 deep. `if` chains of at most 2 `elif`. Every `case` has a `*)` branch.
- Arrays: `local -a`, fill with `mapfile`, expand as `"${items[@]}"`.
- Configuration comes from the environment with `:-` defaults; no secrets, URLs or addresses in the code. Temporary files come from `mktemp` with a template.
- Portable to Linux, macOS, Git Bash and containers on Bash 4.4: no GNU-only flags, no absolute command paths.
- Interactive scripts (prompts, colour) are outside the standard.

## When you need more

`references/standard.md` is the full standard: every rule with its text, reason and fix, grouped by family. Read the family you are unsure of (for example "### QUO" or "### FUN") instead of the whole file. The tool itself can also explain one rule: `python3 "${CLAUDE_PLUGIN_ROOT}/bin/bashcheck.pyz" explain BSH-QUO-001`.

## When a script is not yours to change

If asked to leave an existing script as it is, say it will not conform and do not add comments to hide findings. A library meant to be sourced uses `# script-kind: library`, has no strict mode and no `main`, and runs nothing on load.
