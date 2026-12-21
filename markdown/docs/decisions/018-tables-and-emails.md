# Markdown decision 018. A table has blank lines around it, and a bare email address is a bare URL

Status: **decided by Jon Belinfante, 21 December 2026.** The standard is version 8, with 18 rules, and the checker is 0.3.0. Jon asked for the two markdownlint rules MD034 (no bare URLs) and MD058 (blanks around tables), and chose the options below.

## The decision

1. **BODY-004 also bans a bare email address.** The URL half of MD034 was already BODY-004. The text now says: a name, an `@` and a domain with a dot do not appear in text outside a link, an image, an autolink or a code span. No new rule.
2. **A new rule, BODY-005: a blank line before and after every table.** This reverses the part of decision 013 that said the checker never knows that a table is a table, and that a rule about tables needs a GFM table parser first.

## A bare email address

The name is letters, digits and `.`, `_`, `+` and `-`; the domain is two or more labels of letters, digits and `-`, and the last label is two or more letters. Only ASCII counts, so the answer does not depend on the Unicode tables of the interpreter. An address is reported at the first character of its name. A word that holds `://` is a URL, which the rule already judges, so its `@` is not a second finding. `@name` with no name before it, `name@host` with no dot, and an escaped `@` are not addresses. The fix is `<name@example.com>`, a link, or backticks. The fixer does the first.

## A table

The parser still reads a table as a paragraph, which keeps it equal to cmark 0.31.2, the oracle (decision 007). `syntax/tables.py` finds the table inside a paragraph from its lines, as the GFM specification 0.29, section 4.10, does: a header row and a delimiter row with the same number of cells (cells split at pipes that no backslash escapes, a pipe at each end optional; delimiter cells are hyphens with an optional colon at either end). Every later line of the paragraph is a data row, because the paragraph ended at a blank line or another block, where the specification ends the table. The seven examples of the specification are in `tests/test_syntax_tables.py`.

A table needs a blank line before it, unless it begins the file (after any front matter) or begins its list item or block quote on the same line, and a blank line after it, unless it ends the file. A line of a block quote that holds only its marker is blank. The missing blank line is reported once for each side, at the header row and at the last row. The markers `<!-- rules:begin NAME -->` and `<!-- rules:end NAME -->` of a generated table of rules may stand directly against it, as decision 016 allows them: the standards of all five flavours are written that way by their generators.

## What it does not do

It does not parse the cells, so it does not check that rows have the right number of cells or that the pipes line up. It does not use cmark as an oracle for tables, because cmark 0.31.2 has none. A delimiter row that starts with `- ` is a list item to CommonMark and ends the paragraph, so a table written that way is not found. The fixer writes the blank lines around a table that is not in a list item or a block quote, and leaves the others to a person.

## The cost

The checker now knows one GFM construct. The same file shows a table on GitHub and a paragraph of pipes under a CommonMark renderer, and BODY-005 judges the GitHub reading. A table in a file that GitHub never reads still has to follow it.

## What changed

The rule BODY-004 (`body.py`, `syntax/emails.py`), the rule BODY-005 (`body.py`, `syntax/tables.py`), `syntax/markers.py` (the four markers, moved out of `dialect.py` and shared), the texts in the standard, `rules.json` and `rules-approved.json`, golden samples and clauses, corpus files, tests, the plugin fixer (`fix.py` and `blank_lines.py`) and skills, the changelog, the definition of done and the READMEs.
