# 031: The text report groups findings by principle

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)

<!-- tocstop -->

Date: 10 December 2026. Approved by Jon Belinfante on 10 December 2026 (layout (a) of the remediation plan, T7). The standard's rules and the verdict do not change.

## Context

A script with hundreds of findings printed them in stage order, which is the order of the checker, not the order of importance. The reader of `mac_cleanup.sh` (about 860 findings) could not see what mattered first.

## Decision

1. In the text form, the findings of each file are grouped under a heading for the first principle each finding names, P1 first: `== FILE: P1 Fail predictably (3 findings) ==`. Inside a group the existing order (stage, line, column, rule ID) is kept.
2. The JSON form, the header line, the verdict, the rule IDs and the exit code are unchanged. There is no severity tier and no warning: a principle is a heading, not a grade.
3. The final lines (the result per file) are unchanged.

## Consequences

- Every text report with findings gains heading lines, so its bytes change. `testdata/verdict/sample.txt` is updated, and tests cover the group order, the counts and the unchanged JSON order.
- Anything that reads the text for `path:line:col  RULE` lines is unaffected. The plugin passes the text through.
- The standard's "Report order" paragraph says so.
