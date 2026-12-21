# Markdown decision 013. No rule about tables

Status: **decided by Jon Belinfante, 18 December 2026.** It reverses decision B1 of the [standard's decisions](../design/markdown-standard-decisions.md), which banned GFM tables (DIALECT-005).

## The decision

Tables are allowed. Rule DIALECT-005 is deleted, with its golden samples, its clauses and its two corpus files. The standard is version 3, with 16 rules.

## Why

Jon: tables are essential. Most real documentation uses them, this repository's included, and the ban made those files fail. The fix the rule gave (a list with one item for each row) loses the grid of a table with three or more columns.

## What the checker does with a table

It does not parse one. CommonMark has no tables, so the parser reads a table as a paragraph of pipes. The other rules still judge what they find there: a bare URL in a cell (BODY-004), an image with no alternative text (BODY-003), a trailing space (FILE-004), a tab (FILE-003). This keeps the parser the same as cmark 0.31.2, the oracle (decision 007), and needs no GFM table code.

## The cost

The checker never knows that a table is a table. A future rule about tables, for example one that asks for a header row, needs a GFM table parser and a second oracle first. **Decision 018 (21 December 2026) added one rule about tables, BODY-005, which finds a table inside a paragraph from its lines; the parser itself is unchanged.** The same file shows a table on GitHub and a paragraph of pipes under a CommonMark renderer; the standard no longer judges that difference.

## What changed

The rule, its tests and the `DELIMITER_*` constants of `standard.py`; the golden folder of DIALECT-005 and its clauses; the corpus files `failures/dialect_005_table.md` and `near-miss/pipes_without_delimiter_row.md`; the rule data, the standard, the plugin skills and the changelog. Version 2 had not been released. The freeze records of the DIALECT family in `.agent/freeze/` are local and were not changed.
