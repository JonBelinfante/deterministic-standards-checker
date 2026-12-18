# Changelog: the Markdown checker

## Unreleased

- The skeleton of the checker, with no rules.
- The four heading rules, MKD-HEAD-001 to MKD-HEAD-004, with their golden samples.
- The four body rules, MKD-BODY-001 to MKD-BODY-004, with their golden samples.
- The four file rules, MKD-FILE-001 to MKD-FILE-004, with their golden samples.
- Golden samples of MKD-DIALECT-005 changed with the amended text (decision D5): `code_span_pipe_count_differs` now passes with `--|--` and `code_span_pipe_table` now fails with `--|--|--`, because a `|` inside a code span separates cells. New samples cover an escaped pipe in a code span, a pipe after two backslashes, other emphasis pipes, and a paragraph that holds at most one finding.
- The five dialect rules, MKD-DIALECT-001 to MKD-DIALECT-005, with their golden samples.
