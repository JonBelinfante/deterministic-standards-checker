# 002. Every rule runs on every file; rules with nothing to check are not applicable

Status: accepted by Jon Belinfante, 6 November 2026. Clarifies sections 11 and 17 of the Product Requirements Document (PRD). Written into PRD section 11 (v1.2), approved by Jon Belinfante on 6 November 2026.

## Context

The PRD says each file gets a yes or no, and that results are pass or fail with no "cannot determine". An earlier idea was a gate stage that stopped the run when a file failed to parse. That would leave later rules unevaluated.

## Decision

- Every rule is checked on every file. No failure stops another rule from running.
- A file passes only if no rule has a violation.
- A rule applies only where the file has something for it to check. A rule with nothing to apply to is *not applicable*. It produces no finding and cannot fail the file.
- Rules that require an element to be present apply to every file of the kind they cover. A missing element therefore fails.
- For a file that doesn't parse, PRS-001 fails. Tree-based rules have nothing to apply to. Raw-text rules still run.
- Not applicable is not a waiver. Nothing inside a script can switch a rule off (PRD F5, AC8).

## Consequences

- Findings stay pass or fail. Not-applicable rules produce no finding, so there is no third result.
- The checker orders reports by stage and then by position, so the output is deterministic. Stages never decide whether a rule runs.
- PRD section 11 now says this explicitly (v1.2).
