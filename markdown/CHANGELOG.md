# Changelog: the Markdown checker

## 0.1.0 (18 December 2026)

- The standard is version 2 (Jon, 18 December 2026): version 1 as amended (BODY-003, DIALECT-005, heading text), with no further change. A verdict now says "conforms to the Markdown standard, version 2". The header of `rules.json` and `rules-approved.json` changed with it.
- The command line writes UTF-8 to standard output and standard error whatever the locale or `PYTHONIOENCODING`, so a file name that is not ASCII comes out as the same bytes everywhere (PRD section 10, AC1). A character UTF-8 cannot write comes out as a backslash escape.
- `make plugin-compare` (AC16): the plugin and the checker file give the same bytes and exit code on every folder of samples. `make py-release` runs it.
- The skeleton of the checker, with no rules.
- The four heading rules, MKD-HEAD-001 to MKD-HEAD-004, with their golden samples.
- The four body rules, MKD-BODY-001 to MKD-BODY-004, with their golden samples.
- The four file rules, MKD-FILE-001 to MKD-FILE-004, with their golden samples.
- Golden samples of MKD-DIALECT-005 changed with the amended text (decision D5): `code_span_pipe_count_differs` now passes with `--|--` and `code_span_pipe_table` now fails with `--|--|--`, because a `|` inside a code span separates cells. New samples cover an escaped pipe in a code span, a pipe after two backslashes, other emphasis pipes, and a paragraph that holds at most one finding.
- The five dialect rules, MKD-DIALECT-001 to MKD-DIALECT-005, with their golden samples.
- The single file `dist/markdowncheck.pyz` and its SHA-256 checksum, built reproducibly (`make py-build`) and checked by `make release-check`.
- The Claude plugin `markdown-standard`, with two skills and an optional hook, built by `make plugin-build`.
- The test workflow, the build workflow for a tag and the build and bump tools. No version has been published.
