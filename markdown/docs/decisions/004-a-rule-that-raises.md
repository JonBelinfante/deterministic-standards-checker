# Markdown decision 004. A rule that raises

Status: **proposed with the design, 17 December 2026, for Jon. Not approved.**

## Decision

A rule that raises, or answers with something that is not an `Outcome`, or with findings while saying it is not applicable, ends the run with **exit 3 and no report**. The message on standard error names the rule and never quotes the file.

## Why

This is what Compose, Dockerfile and Python do, and it is the guide's default. PRD section 11 says a failure in one rule never stops another from being checked; a raising rule is a defect of the checker, not a finding, so no verdict is given rather than an incomplete one. Bash's `incomplete` result (Bash decision 028) is the other precedent and is not recommended: it adds a third state to the verdict of a flavour whose rules are few and simple.
