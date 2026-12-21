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

## Let the fixer do the mechanical part

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/bin/fix.py" file.md [other.md ...]
```

Run this first. It checks the files, fixes what has one right answer, checks again, and prints what it changed and what is left, grouped as `--plan` groups it. It takes `--root DIR` like the checker, changes only `.md` files inside the root that are valid UTF-8, and gives the exit code of its final check.

| Rule | What the fixer does |
| --- | --- |
| FILE-001, FILE-002 | Removes the byte order mark and writes LF line endings. |
| FILE-004 | Removes trailing spaces and tabs, and ends the file with one newline. A line that ends in two or more spaces before another line may be a hard line break, so it is left for you: write a backslash if a break is meant, otherwise remove the spaces. |
| FILE-005 | Deletes the extra blank lines of a run, so one is left. |
| DIALECT-001 | Writes a one-line setext heading as an ATX heading. A heading of several lines is left for you. |
| BODY-001 | Names an unnamed fence `text`. Change `text` to the real language when you know it. |
| BODY-002 | Writes `-` for `*` and `+` bullets. |
| BODY-004 | Writes a bare URL as `<https://...>` and a bare email address as `<name@example.com>`. |
| BODY-005 | Writes a blank line above and below a table. A table inside a list item or a block quote is left for you. |
| BODY-006 | Writes a table row with one space around each cell (compact) or none (tight), when the table is closest to one of those styles. An aligned table is left for you. |

The fixer never decides: it does not change headings, HTML, tabs, indented or tilde code, reference links, images or anything else that depends on what the text means. Those findings stay in its list. Fix them by hand, as below, one group at a time.

## Fix in this order

`--plan` groups the findings by stage, then by rule. Work down the list.

1. **Stage 1, Input.** The file must be UTF-8 with no byte order mark (FILE-001), have LF line endings (FILE-002), have no trailing white space and one final newline (FILE-004), and have no two blank lines in a row outside fenced code (FILE-005).
2. **Stage 2, Format.** No tab outside a fenced code block (FILE-003). ATX headings (DIALECT-001), backtick fences (DIALECT-002), and inline links (DIALECT-004).
3. **Stage 3, Structure.** One title first and no other level-1 heading (HEAD-001, HEAD-002), no skipped level (HEAD-003), no repeated sibling heading (HEAD-004), a language on each fence (BODY-001) and `-` for bullets (BODY-002).
4. **Stage 4, Content.** No raw HTML (DIALECT-003), alternative text on each image (BODY-003) no bare URL or email address (BODY-004) a blank line around every table (BODY-005), one column style for every row of a table (BODY-006) and as many cells in each row as in the header (BODY-007).

Fix one group, run the check again, and only then move on. A fix can clear or create findings further down, so do not batch edits across stages. Each finding states the fix. Follow it rather than inventing another.

## Common fixes

| Finding | Fix |
| --- | --- |
| FILE-004 | Remove the trailing spaces. Write a hard line break as a backslash. End the file with one newline. |
| FILE-005 | Delete the extra blank lines so that one remains. |
| DIALECT-001 | Replace the underline with `#` characters before the heading text. |
| DIALECT-002 | Fence the code with three backticks and name its language. |
| DIALECT-003 | Write the HTML as Markdown, and delete comments. Keep `<!-- toc -->`, `<!-- tocstop -->`, `<!-- rules:begin NAME -->` and `<!-- rules:end NAME -->` on lines of their own: they are allowed. |
| HEAD-001 | Start the file with `# ` and a title. |
| HEAD-003 | Use the next level down. |
| BODY-001 | Name the language after the opening fence, or `text`. |
| BODY-004 | Write `<https://example.com>` or `<name@example.com>`, or a link with descriptive text. |
| BODY-005 | Put one blank line before the header row of a table and one after its last row. |
| BODY-006 | Write every row of the table, the delimiter row included, with one space around each cell, or none, or pad each cell so that the pipes line up. |
| BODY-007 | Give the row the same number of cells as the header row, and write a pipe inside a cell as `\|`. |

## Rules for fixing

- Change the file. There are no waivers, so never add a comment to silence a rule: a comment is itself HTML, and fails DIALECT-003.
- Do not edit the checker, its data or the checksum file.
- Keep what the text says. If a fix would change that (an HTML block removed, a reference link written inline), say so and ask before changing it.
- To read a rule, look in `skills/markdown-standard/references/standard.md`, or run the wrapper on a file that breaks it and read the reason and fix.
- If the same finding is still there after two attempts, stop and report the rule, the line and what you tried.

## Finish

Stop when the exit code is 0. Say "conforms to the Markdown standard, version N", with N the standard version in the output header. That is a statement about the standard only, not about whether the text is right.
