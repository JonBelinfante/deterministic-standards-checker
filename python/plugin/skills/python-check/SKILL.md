---
name: python-check
description: Run the deterministic Python checker on one or more .py files and fix every finding step by step until the file conforms. Use after writing or editing a Python file, when asked to check, lint or validate Python against the house standard, or when a hook reports findings.
---

# Checking Python

The checker is a single file, `bin/pythoncheck.pyz`, run through a wrapper that first verifies the file's SHA-256. It never runs, imports or evaluates the file, and never judges whether the code works. The same files always give the same output.

## Run it

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/bin/check.py" --plan file.py [other.py ...]
```

- Run from the directory that holds the files, or pass `--root DIR`. Every file must be inside the root, and the names are relative to it.
- You choose the files. For a project, pass each `.py` file; each is judged on its own. The checker never guesses which files to judge and never opens a file that a file names.
- Drop `--plan` to get the full JSON verdict: file, profile, line, column, rule, principle, what was found, why, how to fix.
- Exit code 0: every file conforms. 1: at least one does not. 2: usage or input error (a missing file, or one outside the root). 3: there is no verdict, because the checker did not run (it needs Python 3.12 or later on PATH), the checker file is damaged, or the run did not finish in time (5 seconds for a file, 120 seconds for the whole run). Stop and report that.
- A finding names the line, the column and the rule, and never prints a value. Do not paste secret values into the chat to explain a finding.
- A file that does not parse gets STRUCT-001 only. Nothing else is judged on it until it parses.

## Fix in this order

`--plan` groups the findings by stage, then by rule. Work down the list.

1. **Stage 1, Input.** The file must parse as Python 3.12 with no newer syntax (STRUCT-001, STRUCT-002), declare its profile (STRUCT-009), and be UTF-8 with LF endings, no byte order mark, spaces and a final newline (LAY-001 to LAY-004).
2. **Stage 2, Format.** The shebang, docstring and suppression comments (HDR), line length, quotes and one statement per line (LAY), comments (CMT) and the file name (NAME-009).
3. **Stage 3, Structure.** The order of the file and its entry point (STRUCT), imports (IMP), names (NAME), annotations (TYPE), docstrings (DOC), classes (CLS) and data shapes (DATA).
4. **Stage 4, Constructs.** Functions (FUNC), control flow (FLOW), idioms (IDIOM), numbers and strings (NUM), regular expressions (RE), exceptions (ERR), logging (LOG), dynamism (DYN), input and output (IO), security (SEC), scope (SCOPE), waste (PERF) and tests (TEST).

Fix one group, run the check again, and only then move on. A fix can clear or create findings further down, so do not batch edits across stages. Each finding states the fix. Follow it rather than inventing another.

## Common fixes

| Finding | Fix |
| --- | --- |
| STRUCT-009 | Add `# python-kind: script`, `library` or `test` on line 1 (line 2 after a shebang). |
| LAY-005 | Break the line inside brackets. Do not use a backslash. |
| NAME-001, NAME-002 | Functions and variables in `snake_case`, classes in `PascalCase`. |
| IMP-004, IMP-005 | Group the imports (standard library, then others) and sort each group. |
| TYPE-001, TYPE-002 | Annotate each parameter and the return of a public function. |
| DOC-001 to DOC-008 | Add a Google-style docstring, with `Args:` and `Returns:`. |
| NUM-001, NUM-002 | Give the number or repeated string an `UPPER_CASE` constant at module level. |
| ERR-001, ERR-003 | Catch the exception you expect, not a bare `except:`, and do not leave a handler that only passes. |
| ERR-004 | `raise NewError(...) from error`. |
| IO-001 | `path.read_text(encoding="utf-8")` and `open(path, encoding="utf-8")`. |
| IO-002 | `subprocess.run([program, argument], check=True, timeout=SECONDS)`. No shell. |
| SEC-001 to SEC-011 | Read secrets from the environment, use `yaml.safe_load`, and do not turn off certificate checks. |
| SCOPE-001, SCOPE-003 | Remove the unused name, or define the missing one. |
| FUNC-001, FUNC-002 | Split the function. Each part gets its own docstring. |

## Rules for fixing

- Change the file. There are no waivers, so never add a comment such as `noqa` or `type: ignore` to silence a rule: the checker reports it as a fault of its own (HDR-005).
- Do not edit the checker, its data or the checksum file.
- Keep what the code does. If a fix would change that (a secret now read from the environment, a function split in two), say so and ask before changing it.
- To read a rule, look in `skills/python-standard/references/standard.md`, or run the wrapper on a file that breaks it and read the reason and fix.
- If the same finding is still there after two attempts, stop and report the rule, the line and what you tried.

## Finish

Stop when the exit code is 0. Say "conforms to the Python standard, version 2" using the version in the output header. That is a statement about the standard only, not about whether the code works.
