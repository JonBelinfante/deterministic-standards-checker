---
name: markdown-check
description: Run the deterministic Markdown checker on one or more .md files and fix every finding step by step until the file conforms. Use after writing or editing a Markdown file, when asked to check, lint or validate Markdown against the house standard, or when a hook reports findings.
---

# Checking Markdown

The checker is a single file, `bin/markdowncheck.pyz`, run through a wrapper that first verifies the file's SHA-256. It never renders the file or follows a link, and never judges whether the text is good. The same files always give the same output.

## Run it

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/bin/check.py" --plan file.md [other.md ...]
```

- Run from the directory that holds the files, or pass `--root DIR`. Every file must be inside the root, and the names are relative to it.
- You choose the files. For a project, pass each `.md` file; each is judged on its own. The checker never guesses which files to judge and never opens a file that a file names.
- Drop `--plan` to get the full JSON verdict: file, line, column, rule, principle, what was found, why, how to fix.
- Exit code 0: every file conforms. 1: at least one does not. 2: usage or input error (a missing file, or one outside the root). 3: there is no verdict, because the checker did not run (it needs Python 3.12 or later on PATH), the checker file is damaged, or the run did not finish in time. Stop and report that.
- A finding names the line, the column and the rule. Do not paste secret values into the chat to explain a finding.

## Fix in this order

`--plan` groups the findings by stage, then by rule. Work down the list.

1. **Stage 1, Input.** The file must be UTF-8 with no byte order mark (FILE-001), have LF line endings (FILE-002), and have no trailing white space and one final newline (FILE-004).
2. **Stage 2, Format.** No tab outside a fenced code block (FILE-003). ATX headings (DIALECT-001), backtick fences (DIALECT-002), and inline links (DIALECT-004).
3. **Stage 3, Structure.** One title first and no other level-1 heading (HEAD-001, HEAD-002), no skipped level (HEAD-003), no repeated sibling heading (HEAD-004), a language on each fence (BODY-001) and `-` for bullets (BODY-002).
4. **Stage 4, Content.** No raw HTML (DIALECT-003), alternative text on each image (BODY-003) and no bare URL (BODY-004).

Fix one group, run the check again, and only then move on. A fix can clear or create findings further down, so do not batch edits across stages. Each finding states the fix. Follow it rather than inventing another.

## Common fixes

| Finding | Fix |
|---|---|
| FILE-004 | Remove the trailing spaces. Write a hard line break as a backslash. End the file with one newline. |
| DIALECT-001 | Replace the underline with `#` characters before the heading text. |
| DIALECT-002 | Fence the code with three backticks and name its language. |
| DIALECT-003 | Write the HTML as Markdown, and delete comments. Keep `<!-- toc -->`, `<!-- tocstop -->`, `<!-- rules:begin NAME -->` and `<!-- rules:end NAME -->` on lines of their own: they are allowed. |
| HEAD-001 | Start the file with `# ` and a title. |
| HEAD-003 | Use the next level down. |
| BODY-001 | Name the language after the opening fence, or `text`. |
| BODY-004 | Write `<https://example.com>`, or a link with descriptive text. |

## Rules for fixing

- Change the file. There are no waivers, so never add a comment to silence a rule: a comment is itself HTML, and fails DIALECT-003.
- Do not edit the checker, its data or the checksum file.
- Keep what the text says. If a fix would change that (an HTML block removed, a reference link written inline), say so and ask before changing it.
- To read a rule, look in `skills/markdown-standard/references/standard.md`, or run the wrapper on a file that breaks it and read the reason and fix.
- If the same finding is still there after two attempts, stop and report the rule, the line and what you tried.

## Finish

Stop when the exit code is 0. Say "conforms to the Markdown standard, version 2" using the version in the output header. That is a statement about the standard only, not about whether the text is right.
