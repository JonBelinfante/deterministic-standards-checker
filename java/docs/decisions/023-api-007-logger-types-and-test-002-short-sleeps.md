# Java decision 023. API-007 by the name of the type, and TEST-002 for a short sleep

Status: **Approved by Jon on 30 December 2026**, with the amendments for standard version 2 (`java/docs/design/java-0.2.0-amendments.md`, decisions 10 and 11). Both changes only remove findings, and both are proxies that Jon accepted knowingly.

## Decision

**API-007.** A call inside a top-level type whose last word is `Logger` is not judged (`ConsoleLogger`). A word ends at an upper-case letter, a digit or an underscore, as CLS-004 reads it. With one type per file (STRUCT-007), this is the type of the file.

**TEST-002.** A call of `Thread.sleep` in a file of kind test is not judged when it has one argument that is a decimal integer literal from 0 to 100: digits only, with no underscore, no suffix and no leading zero other than the literal `0` itself. `Thread.sleep(50)` passes. `Thread.sleep(100L)` and `Thread.sleep(50, 0)` are judged. The figure 100 milliseconds is a new fixed threshold, in the thresholds table, not tunable.

## Why

- API-007: a type whose job is to write log lines has to write them somewhere. The trial of 0.1.0 on 493 real files had one finding. One file cannot show what a type is for, so the name is the only evidence there is.
- TEST-002: a pause of 100 milliseconds or less adds little to the run. The trial had two findings.

## Alternatives not taken

- API-007 by any top-level type name that ends in the string `Logger` (the prototype). Rejected: a word is cleaner than a string suffix, and CLS-004 already defines a word. No narrower form can be decided from one file's syntax tree. Dropping the exemption leaves the finding.
- TEST-002 only inside a `while` or `do` polling loop. Rejected: it would not clear the two findings unless they were in loops, which is not known, and it exempts the pattern that the fix argues against.
- TEST-002 reading `0100` as 100, as the prototype did. Rejected: Java reads it as octal 64. A leading zero is judged.

## What it costs

- **API-007 is a proxy.** A type called `PaymentLogger` that logs nothing passes, and a console helper called `Console` cannot conform. The rule is listed as a proxy candidate.
- **TEST-002 trades away part of the version 1 reason.** The version 1 reason said that a sleep is "unreliable when it is short". A short sleep that stands in for waiting for an event is still unreliable, and now passes: the exemption trades that for the cost of the findings. The reason is reworded to say that a sleep is unreliable when it stands in for waiting for an event. Jon approved the rewording. The proposal's last sentence of the reason, "This is a house rule: no registered source speaks of waiting in tests", is not in the text, because the rewrite of the reasons on 30 December 2026 took such notes out.
- TEST-002 cannot be shown on the proxy set, which has few test files.
