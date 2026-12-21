# Markdown decision 017. No two blank lines in a row (FILE-005)

Status: **decided by Jon Belinfante, 21 December 2026.** The standard is version 7, with 17 rules, and the checker is 0.2.0.

## The decision

A new rule, MKD-FILE-005: no two blank lines follow one another, except inside the content of a fenced code block. Blank lines at the end of the file are FILE-004's, and the lines of YAML front matter are not judged.

## Why

Jon, shown a file with two blank lines between paragraphs that the checker passed: the extra blank line changes nothing a renderer shows, but it adds noise to the text and to every diff. Decision A9 left blank lines alone because they "change nothing a reader cannot see". That reasoning stands for blank lines around blocks, which stay unjudged. A run of blank lines is a different fault: it is whitespace noise of the same kind as FILE-004's trailing blank lines.

## What the checker does

A line is blank when it holds only spaces and tabs, with or without a CR before the LF. A run is two or more blank lines in a row. FILE-005 reports each run once, at column 1 of its second blank line. It does not look at:

- the content of a fenced code block, where blank lines are part of the code;
- the lines of YAML front matter (decision 015);
- the blank lines at the end of the file, which FILE-004 reports once, so one fault is not reported twice.

A file that is not UTF-8 is not judged by FILE-005, as for FILE-003 and FILE-004 (decision 005).

## The cost

The rule judges layout, which A9 left out. It is limited to one thing a person can see in the file without a renderer, and it has one fix: delete the extra blank lines. The plugin fixer (`fix.py`) does it.

## What changed

The rule (`files.py`), its text, why and fix in the standard, `rules.json` and `rules-approved.json`, eighteen golden samples and fifteen clauses, two corpus files, the tests, `front_matter.length`, the plugin fixer and skills, the changelog, the definition of done and the README.
