# 003. Strict verdict, with coaching on how to fix

<!-- toc -->

- [Context](#context)
- [Decision](#decision)
- [Rules for the advice](#rules-for-the-advice)
- [Consequences](#consequences)
- [Illustration](#illustration)

<!-- tocstop -->

Status: decided by Jon Belinfante, 6 November 2026. A product decision that extends the Product Requirements Document (PRD). The PRD was amended to v1.1 on the same day.

## Context

The checker gives an arbitrary, final answer: pass or fail. A bare failure leaves the writer, human or agent, to guess how to put the code right. The aim is that a failure is also a lesson.

## Decision

- The verdict stays strict. No leniency, no warning tier, no partial pass (PRD F4).
- Where applicable, each finding also carries coaching advice on how to fix it.
- Coaching is part of the rule. The checker holds it beside the rule identifier (ID), principle and reason.

## Rules for the advice

- Same text every time. The checker builds it only from the rule and the finding's own details (names, positions, expected line). It uses no model and no randomness, so determinism is kept.
- It never changes the result.
- It never suggests switching a rule off or working around it.
- For threshold rules it says to restructure, not to raise the limit.
- Fix examples must themselves comply with the standard.
- Where no fix applies, the field is left out.

## Consequences

- The verdict contract (PRD section 11) gains an optional field: **how to fix**.
- PRD amendments, approved and made in v1.1:
  - F10: A rule also carries its fix advice.
  - Section 11: A finding may carry a fix.
  - AC5: The checker can list the fix with the rule.
  - AC9: Findings contain a fix where applicable.
- Every rule in the Bash standard draft now has a **How to fix** entry.
- An agent can use the advice directly in its fix loop, which reduces iterations.

## Illustration

A finding for QUO-001:

- Rule: BSH-QUO-001
- Principle: P2, Explicit over implicit
- Location: `rotate-logs.sh`, line 42, column 14
- Reason: Unquoted values are split on spaces and expanded as file patterns.
- How to fix: Wrap the expansion in double quotes: `"${name}"`.
- Result: fail
