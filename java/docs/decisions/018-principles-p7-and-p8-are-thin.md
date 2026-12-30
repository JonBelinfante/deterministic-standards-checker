# Java decision 018. Principles P7 and P8 have few rules

Status: **decided by Jon on 30 December 2026**, in the audit of the checker against its design and the constitution. No rule changes.

## Decision

Principle P7 (Separate configuration from code) is cited by one rule of the Java standard, JAV-SEC-001. Principle P8 (Observable) is cited by nine: JAV-ERR-001, ERR-002, ERR-003, ERR-005, ERR-007, API-007, CMT-003, CMT-004 and TEST-001. Both counts are as the standard stands after the principle links were corrected on 30 December 2026. The constitution does not ask for a number of rules per principle, so this is not a breach. It is recorded so that a later reader does not take it for an oversight.

## Why

- **P7.** The principle is about values that differ between environments, and about secrets. Java source style says little about either that a parse tree can show. The one rule that fits is a literal key or fixed value in a cipher or password call (JAV-SEC-001). Where a value sits (a file, a variable of the environment) is not a property of the source of one file, and the checker makes no cross-file checks (PRD section 6).
- **P8.** The principle asks that failures leave a trail. What a parse tree can show is a failure that is hidden: an empty catch, a swallowed exception, a comment or an annotation that silences a tool, or a test that never fails. The Java standard has rules for those. A run log is a matter of how a program is run, not of how its source is written.

## What it costs

A Java file can break P7 or P8 in ways the standard does not judge: a hard-coded address or host name, a log that records a secret, a method that fails with no message. These need a reading of the program's behaviour or of other files.

## What would change it

A new rule for either principle is welcome. It needs the standard-drafter, a proxy test on real files, Jon's approval, new samples and a changelog entry. Thin cover is not by itself a reason to add a rule.
