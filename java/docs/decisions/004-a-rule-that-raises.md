# Java decision 004. A rule that raises

Status: **proposed with the design, 22 December 2026, for Jon. Approved by Jon with the design on 22 December 2026.**

## Decision

A rule that raises, or answers with something that is not an `Outcome`, or with findings while saying it is not applicable, ends the run with **exit 3 and no report**. The message on standard error names the rule and never quotes the file. The same holds when the parser raises: it is built never to (decision 005), so an exception from it is a defect and exit 3.

## Why

This is what Compose, Dockerfile, Python and Markdown do, and the guide's default. PRD section 11 says a failure in one rule never stops another from being checked, which is about findings; a raising rule is a defect of the checker, not a finding. Bash's `incomplete` result (Bash decision 028) is the other precedent. It is not recommended: it adds a third state to the verdict, and a Java run that printed 100 rules' findings beside a note of one failed rule would invite a reader to treat the output as a verdict.
