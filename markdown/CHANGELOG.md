# Changelog: the Markdown checker

## Unreleased

Nothing yet.

## 0.4.0 (21 December 2026)

- The standard is version 9 (Jon, 21 December 2026, Markdown decision 019). Jon asked for the markdownlint rule that fails a table whose pipes do not line up (MD060), and chose also the cell count (MD056) and the strict reading of MD060.
- New rule MKD-BODY-006: every row of a table, the delimiter row included, follows one column style: compact (one space around each cell), tight (none) or aligned (the pipes stand in one column; a wide character counts for two columns). A table is judged by the style that has the fewest rows out of style, a tie going to compact, then tight, then aligned, and each row out of that style is a finding at its first character. A delimiter row of `|---|---|` therefore fails a table written with spaces. There are 20 rules.
- New rule MKD-BODY-007: every row after the delimiter row has as many cells as the header row, with cells split at the pipes that no backslash escapes.
- The plugin fixer writes a compact or a tight table row (BODY-006). The skills `markdown-check` and `markdown-standard` say what the two rules ask.
- Thirty-two clauses and forty-six golden samples were added; no existing sample changed. The corpus has two more failing files (`body_006_table_style.md`, `body_007_table_cells.md`); the table of every other corpus and comfort file was written in the compact style, and `body_005_table_no_blank_lines.md` has a heading under the table where it had a line of text, which BODY-007 reads as a row.
- Every Markdown table in the repository was written again: the `RULER` of the five standards generators is now `| --- |`, and the other tables were changed by the fixer. Five tables with an unescaped pipe in a code span (`&&`/`||`, `text|json`, `|| true`, `curl | sh`) now escape it, and a paragraph that touched the table under it was separated by a blank line.

## 0.3.0 (21 December 2026)

- The standard is version 8 (Jon, 21 December 2026, Markdown decision 018). Jon asked for the two markdownlint rules MD034 (no bare URLs) and MD058 (blank lines around tables). The URL half of MD034 was already BODY-004.
- BODY-004 also fails a bare email address in text: a name, an `@` and a domain with a dot, reported at the first character of the name. A word that holds `://` is judged as a URL only. The text, why and fix of BODY-004 changed. Ten golden samples and nine clauses were added; no existing sample changed.
- New rule MKD-BODY-005: a table has a blank line before it and a blank line after it, unless it begins or ends the file, or begins its list item or block quote. A table is found from the lines of a paragraph, as the GFM specification reads it: a header row and a delimiter row with the same number of cells. The parser is not changed. The markers of a generated table of rules may stand directly against a table. A missing blank line is reported once for each side, at the header row and at the last row. There are 18 rules.
- Twenty-seven golden samples and twenty-three clauses for BODY-005, two corpus files, and tests of the table finder on the examples of the specification and of the email finder. `poor/rules_marker_lower_case.md` gained blank lines around its table, so that it breaks DIALECT-003 only. Coverage stays 100 per cent of lines and branches.
- The markers of a table of contents and of a table of rules moved from `dialect.py` to `syntax/markers.py`, so two rules share them. DIALECT-003 behaves as before.
- The plugin fixer writes a bare email address as an autolink, and writes the blank line above or below a table that is not inside a list item or a block quote. The fixers of blank lines are in `bin/blank_lines.py`. The skills `markdown-check` and `markdown-standard` say so.

## 0.2.0 (21 December 2026)

- The standard is version 7 (Jon, 21 December 2026). New rule MKD-FILE-005: no two blank lines follow one another, except inside the content of a fenced code block (Markdown decision 017). A run of blank lines is reported once, at column 1 of its second blank line. Blank lines at the end of the file stay with FILE-004, and the lines of YAML front matter are not judged. There are 17 rules. A verdict now says "conforms to the Markdown standard, version 7". The header of `rules.json` and `rules-approved.json` changed with it.
- Eighteen golden samples and fifteen clauses for FILE-005, two corpus files (a failure and a near-miss), and tests, with 100 per cent line and branch coverage kept.
- The plugin fixer (`fix.py`) deletes the extra blank lines of a run, so one is left. The skills `markdown-check` and `markdown-standard` say so.
- `front_matter.length` counts the lines of front matter, for FILE-005.

## 0.1.0 (18 December 2026)

- The standard is version 6 (Jon, 19 December 2026). DIALECT-003 also accepts the markers `<!-- rules:begin NAME -->` and `<!-- rules:end NAME -->` of a generated table of rules, where NAME is capital letters and hyphens, each alone on a line at the first column (Markdown decision 016); three golden samples and three corpus files show it and its limits. Version 5 allows YAML front matter (below). Version 4 gave DIALECT-003 one exception: a line that holds exactly `<!-- toc -->` or `<!-- tocstop -->` at the start of the line is not HTML, because the table-of-contents tool needs the two markers (Markdown decision 014). Corpus files and golden samples show it and its limits.
- The standard was version 3 earlier (Jon, 18 December 2026). Jon removed the ban on tables (Markdown decision 013, which reverses B1): rule MKD-DIALECT-005 is deleted with its golden samples, clauses and corpus files, so there are 16 rules. A table is read as a paragraph, and the other rules judge what they find in it. The amended texts of BODY-003 and the definition of heading text stand. A verdict now says "conforms to the Markdown standard, version 3". The header of `rules.json` and `rules-approved.json` changed with it.
- YAML front matter is allowed (Jon, 19 December 2026, Markdown decision 015, which reverses the decision of 18 December). When the first line is exactly `---`, the second line has text and is not `---`, and a later line is exactly `---`, the parser reads those lines as blank lines, so only the byte rules FILE-001 to FILE-004 see them. No rule text changed. Golden samples moved or added for DIALECT-001 and HEAD-001, and three corpus files show it.
- A file name outside ASCII is written and sorted the same where the file system encoding is not UTF-8 (the C locale on Linux with UTF-8 mode off): its bytes are read as UTF-8, not left as lone surrogates, which made the run fail with exit 3 (found by the first CI run).
- The command line writes UTF-8 to standard output and standard error whatever the locale or `PYTHONIOENCODING`, so a file name that is not ASCII comes out as the same bytes everywhere (PRD section 10, AC1). A character UTF-8 cannot write comes out as a backslash escape.
- `make plugin-compare` (AC16): the plugin and the checker file give the same bytes and exit code on every folder of samples. `make py-release` runs it.
- Corpus files for tables, which no rule bans any more (Markdown decision 013): a good file of tables, a near-miss, and four poor files with a fault inside a row (a bare URL, an image with no alternative text, a trailing space and a tab). `test_corpus` checks where each finding sits.
- The skeleton of the checker, with no rules.
- The four heading rules, MKD-HEAD-001 to MKD-HEAD-004, with their golden samples.
- The four body rules, MKD-BODY-001 to MKD-BODY-004, with their golden samples.
- The four file rules, MKD-FILE-001 to MKD-FILE-004, with their golden samples.
- The four dialect rules, MKD-DIALECT-001 to MKD-DIALECT-004, with their golden samples.
- The single file `dist/markdowncheck.pyz` and its SHA-256 checksum, built reproducibly (`make py-build`) and checked by `make release-check`.
- The Claude plugin `markdown-standard`, with two skills and an optional hook, built by `make plugin-build`.
- The plugin has a fixer, `bin/fix.py`. It checks the files, fixes the findings that have one right answer (byte order mark, CR LF, trailing white space and the final newline, one-line setext headings, unnamed fences, `*` and `+` bullets, bare URLs), checks again, and lists what is left. A possible hard line break is left for a person. The skill `markdown-check` says when to run it.
- The test workflow, the build workflow for a tag and the build and bump tools. No version has been published.
