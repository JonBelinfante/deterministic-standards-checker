# Changelog: the Markdown checker

## 0.1.0 (18 December 2026)

- The standard is version 4 (Jon, 19 December 2026). DIALECT-003 has one exception: a line that holds exactly `<!-- toc -->` or `<!-- tocstop -->` at the start of the line is not HTML, because the table-of-contents tool needs the two markers (Markdown decision 014). Corpus files and golden samples show it and its limits.
- The standard was version 3 earlier (Jon, 18 December 2026). Jon removed the ban on tables (Markdown decision 013, which reverses B1): rule MKD-DIALECT-005 is deleted with its golden samples, clauses and corpus files, so there are 16 rules. A table is read as a paragraph, and the other rules judge what they find in it. The amended texts of BODY-003 and the definition of heading text stand. A verdict now says "conforms to the Markdown standard, version 3". The header of `rules.json` and `rules-approved.json` changed with it.
- MKD-DIALECT-001 says "front matter between two `---` lines, read as a setext heading" when a file opens with front matter, so the finding names what the author wrote (Jon, 19 December 2026). The fix now adds: "If the file opens with front matter, delete the block: this standard allows none." The rule text and the positions it reports do not change.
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
- The test workflow, the build workflow for a tag and the build and bump tools. No version has been published.
