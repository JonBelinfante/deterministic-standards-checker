# 007. Exact definitions for 18 rules

Status: accepted by Jon Belinfante, 10 November 2026. A standards decision (what "compliant" means).

## Context

Eighteen rules of the Bash standard could not be built exactly as written, because their text left a word or a case undefined (PRS-001, QUO-001, FLO-002, FLO-005, SUB-002, LAY-002, LAY-007, FMT-006, CLI-001, CLI-004, CLI-008, TIR-004, CFG-005, CFG-006, SUB-003, OBS-006, REQ-002, REQ-003, SEC-005). A review of the 35 structural rules found that these gaps, not the technology, caused half the difficulty.

## Decision

All 18 definitions were accepted as written. They are now part of the rule texts in `bashcheck/data/rules.json` (decision 011), each with a passing and a failing example as golden cases (AC6 in the Product Requirements Document (PRD)).

Points confirmed explicitly:
- QUO-001: `local y=$x` (an assignment form of a declaration builtin) is exempt.
- CLI-001: The rule text now says the small form ends after the `case`, so its `-h | --help` branch is `usage` alone. Text and fix in `bashcheck/data/rules.json` and the standard are amended.

## Consequences

- Rule texts for the other 17 are unchanged. Where a rule is already built (QUO-001, FMT-006, LAY-002, LAY-007, PRS-001), its behaviour is as defined. Any difference found is a defect to fix with a changelog entry (AC18).
- Not yet built (no code to change): the other rules in the list.
- An implementation on any technology builds to these definitions.
