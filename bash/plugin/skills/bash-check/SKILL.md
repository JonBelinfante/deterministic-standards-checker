---
name: bash-check
description: Run the deterministic Bash checker on one or more .sh files and fix every finding step by step until the script conforms. Use after writing or editing a Bash script, when asked to check, lint or validate a script against the house standard, or when a hook reports findings.
---

# Checking a Bash script

The checker is a single file, `bin/bashcheck.pyz`, run through a wrapper that first verifies the file's SHA-256. It never runs the script. The same files always give the same output.

## Run it

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/bin/check.py" --plan path/to/script.sh [more.sh ...]
```

- Run from the directory that holds the scripts, or pass `--root DIR`. Every file must be inside the root.
- You choose the files; the checker does not search. For a folder, pass `dir/*.sh`.
- Drop `--plan` to get the full JSON verdict (file, line, column, rule, principle, what was found, why, how to fix).
- Exit code 0: every file conforms. 1: at least one does not. 2: usage error. 3: internal error (including a rule that failed, shown as "NO VERDICT"), a damaged checker file, or a run that did not finish within 600 seconds, which means there is no verdict: stop and report it.

## Fix in this order

`--plan` groups the findings by stage, then by rule. Work down the list:

1. **Stage 1, Input.** The file must parse, be UTF-8 with LF line endings, and have a correct shebang and `script-kind`. Until it parses, later findings can be wrong or missing.
2. **Stage 2, Format.** Indentation, whitespace and line layout. These are mechanical and quick.
3. **Stage 3, Structure.** Header, tier template, error handling, options, logging, top-level order.
4. **Stage 4, Constructs.** Quoting, banned constructs, naming, functions, pipelines and the rest.

Fix one group, run the check again, and only then move on. A fix can clear or create findings further down, so do not batch edits across stages. Each finding states the fix; follow it rather than inventing another.

## Rules for fixing

- Change the code. There are no waivers, so never add a comment to silence a rule.
- Do not edit the checker, its data or the checksum file.
- Keep the script's behaviour. If a fix would change what the script does (for example removing `|| true` where the failure was expected), say so and ask.
- For a rule you do not understand, read it: `python3 "${CLAUDE_PLUGIN_ROOT}/bin/bashcheck.pyz" explain BSH-XXX-NNN`.
- If the same finding is still there after two attempts, stop and report the rule, the line and what you tried.

## Finish

Stop when the exit code is 0. Say "conforms to the Bash standard, version N" using the version in the output header. That is a statement about the standard only, not about whether the script works.
