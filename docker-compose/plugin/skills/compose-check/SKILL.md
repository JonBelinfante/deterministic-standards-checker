---
name: compose-check
description: Run the deterministic Docker Compose checker on one or more Compose files and fix every finding step by step until the file conforms. Use after writing or editing a Compose file, when asked to check, lint or validate a Compose file against the house standard, or when a hook reports findings.
---

# Checking a Compose file

The checker is a single file, `bin/composecheck.pyz`, run through a wrapper that first verifies the file's SHA-256. It never runs containers and never judges whether the application works. The same files always give the same output.

## Run it

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/bin/check.py" --plan compose.yaml [more.yaml ...]
```

- Each file uses the `.env` beside it, else `default.env` beside it. Pass `--env-file FILE` (relative to `--root`) to use one file for every file instead. The values are read only for the port rule.
- Run from the directory that holds the files, or pass `--root DIR`. Every file must be inside the root.
- You choose the files. For a project, pass each Compose file; each is judged on its own, and the checker never combines them.
- Drop `--plan` to get the full JSON verdict: file, line, column, rule, principle, what was found, why, how to fix.
- Exit code 0: every file conforms. 1: at least one does not. 2: usage or input error (a missing file, or an env file outside the root). 3: there is no verdict, because the checker did not run, the checker file is damaged, or the run did not finish within 600 seconds. Stop and report that.

## Fix in this order

`--plan` groups the findings by stage, then by rule. Work down the list:

1. **Stage 1, Input.** The file must parse (STRUCT-001), be UTF-8 with LF line endings, no byte-order mark and a final newline (STRUCT-004), declare its kind on line 1 (STRUCT-005), use no anchors, aliases, merge keys or second document (STRUCT-007), and match the Compose schema (STRUCT-002). Until it parses, later findings can be wrong or missing.
2. **Stage 2, Format.** The order of the top-level sections (LAYOUT-001) and of a service's keys (LAYOUT-002).
3. **Stage 3, Structure.** `services:` present and not empty, no `include:` or `extends:`, a service's image or build, the `container_name` and replica rule, one Dockerfile source, the long form of `depends_on`, a secret or config with one source, and the names a service uses being defined.
4. **Stage 4, Constructs.** Names and labels, interpolation and environment values, ports, and the sensitive and user variables.

Fix one group, run the check again, and only then move on. A fix can clear or create findings further down, so do not batch edits across stages. Each finding states the fix; follow it rather than inventing another.

## Common fixes

| Finding | Fix |
| --- | --- |
| SECRET-005 on `POSTGRES_PASSWORD: ${PG_PASSWORD}` | Rename to `POSTGRES_PASSWORD_FILE: /run/secrets/pg-password`, add `secrets: [pg-password]` to the service and a top-level `secrets:` entry with `file: ./secrets/pg-password.txt`. Move the value out of `.env` into that file. Ask first: it changes how the password is supplied. |
| SECRET-008 | The service uses `/run/secrets/NAME` but does not list `NAME` (or its `target`) under its own `secrets:`. Add it. |
| SECRET-007 | Remove the secret from `build.args`, the command line or the label; give the program a file path under `/run/secrets/` instead. |
| ENV-005 `has no value` | The port's variable is missing from the `.env` beside the file; add it there. |
| STRUCT-007 | Write the anchored or merged values out in full in each service. |
| LAYOUT-002 | Reorder the service's keys as the standard lists them. |

## Rules for fixing

- Change the file. There are no waivers, so never add a comment to silence a rule.
- Do not edit the checker, its data or the checksum file.
- Keep the service's behaviour. If a fix would change what the service does (for example turning a literal password into a secret), say so and ask before changing it.
- To read a rule, look in `skills/compose-standard/references/standard.md`, or run `python3 "${CLAUDE_PLUGIN_ROOT}/bin/check.py" --env-file .env --plan` on a file that breaks it and read the reason and fix.
- If the same finding is still there after two attempts, stop and report the rule, the line and what you tried.

## Finish

Stop when the exit code is 0. Say "conforms to the Compose standard, version 1" using the version in the output header. That is a statement about the standard only, not about whether the application works.
