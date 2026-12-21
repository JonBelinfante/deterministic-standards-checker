# Markdown decision 019. A table follows one column style, and every row has the cells of its header

Status: **decided by Jon Belinfante, 21 December 2026.** The standard is version 9, with 20 rules. Jon asked for a rule that fails a table whose pipes do not line up (markdownlint MD060, written as MD058 in his link, which is the rule BODY-005 already covers), and chose both the consistent column style and the cell count (MD056). He chose the strict reading: the delimiter row follows the style of the table, as in MD060.

## The decision

1. **New rule BODY-006: every row of a table, the delimiter row included, follows one column style.** The styles are the three of MD060. Compact: one space between each pipe and the text of a cell, and one space in an empty cell. Tight: no space between a pipe and the text, and nothing in an empty cell. Aligned: the pipes stand in the same column on every row, each cell is padded with at least one space, and a wide character counts for two columns. A pipe at the start or the end of a row is optional.
2. **New rule BODY-007: every row after the delimiter row has as many cells as the header row.** Cells are split at the pipes that no backslash escapes, a pipe inside a code span included, as GitHub splits them.

## The style of a table

The table style is `any`, the MD060 default: a table passes if one style fits all its rows. A table that fits none is judged by the style that has the fewest rows out of style, and each of those rows is a finding at its first character. A tie goes to compact, then tight, then aligned. The choice depends only on the text, so the verdict is the same on every run.

## Consequences of the strict reading

The delimiter row of the compact style is `| --- | --- |`, so the form `|---|---|` fails unless the table is tight all through. Every Markdown table in the repository, 479 of them, was written with the first form and fails the rule. The five standards generators (`RULER` in each `tools/standard_docs.py`) now write `| --- |`, the documents were written again from the data, and the other tables were changed by the fixer. A table whose cells are all one character long is also aligned with `|---|`, because three hyphens are as wide as the cell with its spaces.

## Widths

A wide character is one of the East Asian wide or fullwidth ranges, an emoji or a symbol that GitHub draws in two columns, from a table in `syntax/table_styles.py`. The rule does not ask the interpreter for Unicode data, so the answer does not change with the Python version (assumption A5). A combining mark counts for no column. A tab in a cell is not padding: FILE-003 judges tabs, and BODY-006 counts it as a character.

## What it does not do

It does not check that the delimiter row has hyphens only or that its colons are valid: a header and a delimiter row with unequal cells are not a table, so neither rule judges them. It does not judge the alignment colons, which are part of the cell. The fixer writes a compact or a tight table row and leaves the aligned style to a person, because aligning one row changes every row.

## What changed

The rules BODY-006 and BODY-007 (`body.py`, `syntax/table_styles.py`, `syntax/tables.py`), the texts in the standard, `rules.json` and `rules-approved.json`, golden samples and clauses, corpus files, tests, the plugin fixer (`table_style.py`) and skills, the changelog, the definition of done, the READMEs, the five standards generators and every Markdown table in the repository.
